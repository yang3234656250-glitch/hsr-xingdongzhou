"""敌人第 28 批（2026-12-16 晚，每日敌人任务，没改 tv：新字段都是“没有就是旧行为”，没有存档字段，不用迁移）。
用法：python3 -I tools/enemy28.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig
  MonsterStatusConfig ExtraEffectConfig）
这次第一次用 MonsterStatusConfig（敌人相关状态的官方说明）和 ExtraEffectConfig（技能附注），能看出不少“没写持续多久”的状态什么时候开始 / 解除。

A. 被召唤的同名不同形态 5 个（字段照 monlib.build，同第 27 批；新名字带召唤者）：
   次蛰虫 802202101、蚀蛰虫 802203101（遮天蔽日的噬星蠹）；黑潮斗将 4033023、黑日狮鹫 4033031（哀歌塞壬•无情无餍的深海妖）；
   「所有或一无所有」803203301（孤注一掷的掷骰者，【投注】那种）。
   噬星蠹【辐裂蛰毒】的召唤 smn 改成新的「蚀蛰虫（遮天蔽日的噬星蠹）」，第 3 项 = 也认的旧模板名（已放的「蚀蛰虫」卡照旧能被召唤）。
B1. tp（韧性保护到下一次行动）补 3 招：值日准备中…（帕姆王 331 / 列车长 1229）、步入良夜（何物朝向死亡（完整）407）。
B2. tpi：进入【次级燃烧】前韧性无法被削减（萨姆 / 萨姆（完整））。
B3. psn / pcn：场上有 N 个【X】时韧性无法被削减（开了“我方伤害扣敌人生命值”才算，不然召唤物永远打不掉）：
    【剑阵】燕归来 233 / 239、【海洪胎动】洪潮浪的分娩 922（f：期间一直施放【雨自初生便落坠】）、【骑士之怒】枪之召唤 513（盾之召唤 / 授勋云集换姿态）、【拱卫】266。
B4. fo：永夜颁示召唤的【黑日弓手】不会主动行动，黑日狮鹫施放攻击后各施放一次攻击；被冻结 / 弱点击破时改为解除。
B5. fs：聆听海的礼赠【共舞的渴望】：之后每次行动都施放【波涛与你相拥】，被弱点击破时解除。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 28 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
assert len(MON['m']) == 511 and len(SK) == 1469, (len(MON['m']), len(SK))
M = Mon(D); T = M.T; L = M.L
clean = lambda x: re.sub(r'<[^>]+>', '', x or '')
STA = {x['StatusID']: (clean(T(x['StatusName'])), clean(T(x['StatusDesc']))) for x in L('MonsterStatusConfig')}
EXT = {x['ExtraEffectID']: clean(T(x['ExtraEffectDesc'])) for x in L('ExtraEffectConfig')}

# ---- A0：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f

USED = set()
for st in L('StageConfig'):
    for w in st.get('MonsterList', []): USED |= {v for v in w.values() if isinstance(v, int)}
EXTRA = ('n', 't', 'sp', 'd')
NM0 = len(MON['m'])


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return {SK[i]['n'] for i in m.get('k', []) + m.get('p', []) if SK[i]['n']}


def offn(mid): return {clean(T(M.MS[x].get('SkillName'))) for x in M.MC[mid]['SkillList'] if M.MS.get(x) and T(M.MS[x].get('SkillName'))}


def owners(i): return [m['n'] for m in MON['m'] if i in m.get('k', []) + m.get('p', [])]


# ---- A：新敌人（MonsterID, 官方名字, 召唤者, 蓄力点名招, 同一形态的其他配置）----
NEW = [(802202101, '次蛰虫', '遮天蔽日的噬星蠹', [('预备兵器', '引爆扩散')], (802202102, 802202103, 802202104)),
       (802203101, '蚀蛰虫', '遮天蔽日的噬星蠹', [], (802203102, 802203103, 802203104)),
       (4033023, '黑潮斗将', '哀歌塞壬•无情无餍的深海妖', [], ()),
       (4033031, '黑日狮鹫', '哀歌塞壬•无情无餍的深海妖', [], ()),
       (803203301, '「所有或一无所有」', '孤注一掷的掷骰者', [], (803203302, 803203303, 803203304))]
for mid, base, boss, qfix, same_cfg in NEW:
    nm = f'{base}（{boss.split("•")[0]}）'
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    by = {M.name(b) for b in USED if b in M.MC and mid in (M.MC[b].get('SummonIDList') or [])}
    assert by == {boss}, (mid, by)
    olds = [names(m) for m in MON['m'][:NM0] if re.sub(r'（[^（）]*）$', '', m['n']) == base]
    assert olds and offn(mid) not in olds, nm
    for o2 in same_cfg:   # 同一形态的几个难度配置数值一致
        assert M.stats(o2) == M.stats(mid) and M.rawspd(M.MC[o2]) == M.rawspd(M.MC[mid]) and offn(o2) == offn(mid) \
            and M.MC[o2]['StanceWeakList'] == M.MC[mid]['StanceWeakList'], o2
    wk = set(M.MC[mid]['StanceWeakList']); rs = {r['DamageType']: r['Value']['Value'] for r in M.MC[mid]['DamageTypeResistance']}
    assert len(wk) + len(rs) == 7 and not wk & set(rs) and {round(v, 4) for v in rs.values()} == {0.2}, rs   # 弱点 0、其余全 20% = 默认，不用写 rs
    n0 = len(SK); o = M.build(MON, mid, nm, qfix=qfix)
    for i in o['k'] + o.get('p', []):   # 已有同名同原文技能的附加字段照抄（全部一致才抄）
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False)
              for j, k in enumerate(SK) if j < n0 and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    MON['m'].append(o)
    print('A', mid, {k: v for k, v in o.items() if k not in ('k', 'p')},
          'k', [(SK[i]['n'], SK[i]['t'], SK[i]['sp'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])])
g = lambda nm: {k: tpl(nm).get(k) for k in ('s', 'tn', 'w', 'r')}
assert g('次蛰虫（遮天蔽日的噬星蠹）') == {'s': 100, 'tn': 180, 'w': '物火虚', 'r': 'M'}
assert g('蚀蛰虫（遮天蔽日的噬星蠹）') == {'s': 110, 'tn': 180, 'w': '物冰虚', 'r': 'M'}
assert g('黑潮斗将（哀歌塞壬）') == {'s': 160, 'tn': 300, 'w': '物雷风', 'r': 'E'}
assert g('黑日狮鹫（哀歌塞壬）') == {'s': 140, 'tn': 300, 'w': '物火量', 'r': 'E'}
assert g('「所有或一无所有」（孤注一掷的掷骰者）') == {'s': 100, 'tn': 90, 'w': '物冰雷风', 'r': tpl('「所有或一无所有」')['r']}
assert [SK[i]['n'] for i in tpl('次蛰虫（遮天蔽日的噬星蠹）')['q']] == ['预备兵器', '引爆扩散']
bug = tpl('遮天蔽日的噬星蠹'); assert bug['smn'] == {'1': [['蚀蛰虫', 1]]} and '召唤1只【蚀蛰虫】' in SK[1]['d']
assert all(M.name(y) in ('次蛰虫', '蚀蛰虫') and y not in (8022020, 8022030) for b in USED if b in M.MC and M.name(b) == '遮天蔽日的噬星蠹' for y in M.MC[b]['SummonIDList'])
bug['smn'] = {'1': [['蚀蛰虫（遮天蔽日的噬星蠹）', 1, ['蚀蛰虫']]]}


def sk(i, nm, who, sub):
    assert SK[i]['n'] == nm and sorted(owners(i)) == sorted(who) and sub in SK[i]['d'], (i, SK[i], owners(i)); return SK[i]


# ---- B1：【弱点无效】= 韧性无法被削减，到下一次行动 ----
assert STA[250140205] == ('弱点无效', '【合金机铠•帕姆王】处于【摩拳擦掌】状态时，自身的韧性无法被削减。')
assert STA[250140207] == ('弱点无效', '【含辛茹苦的列车长】处于【摩拳擦掌】状态时，自身的韧性无法被削减。')
assert STA[250140204] == ('摩拳擦掌', '下次行动施放【饱和式大扫除！】。')
assert STA[230140222] == ('弱点无效', '【夜幕将临】状态结束前，韧性无法被削减。')
sk(331, '值日准备中…', ['合金机铠•帕姆王'], '获得【弱点无效】效果，下次行动时施放【饱和式大扫除！】')['tp'] = 1
sk(1229, '值日准备中…', ['含辛茹苦的列车长'], '获得【弱点无效】效果，下次行动时施放【饱和式大扫除！】')['tp'] = 1
sk(407, '步入良夜', ['忆域迷因「何物朝向死亡」（完整）'], '进入【夜幕将临】状态并获得【弱点无效】效果')['tp'] = 1

# ---- B2：萨姆 ----
assert STA[230240202] == ('弱点无效', '进入【次级燃烧】前，萨姆的韧性无法被削减。')
sk(185, 'DHGDR-次级燃烧', ['「星核猎手」萨姆', '「星核猎手」萨姆（完整）'], '进入【次级燃烧】并解除【弱点无效】效果')['tpi'] = 1

# ---- B3：场上有召唤物时韧性无法被削减 ----
assert STA[220040205] == ('剑阵', '彦卿的韧性无法被削减。消灭所有的【飞剑】可以解除该效果并对彦卿造成伤害。')
assert all(STA[i][1].startswith('彦卿的韧性无法被削减且速度提高') and '消灭所有的【飞剑】可以解除该效果' in STA[i][1] for i in (220040204, 220040211))
for i in (233, 239):
    assert SK[i]['n'] == '燕归来' and SK[i]['d'].startswith('召唤4把【飞剑】，获得【剑阵】效果') and all('幻象' not in n for n in owners(i)), owners(i)
    SK[i]['psn'] = {'m': ['飞剑'], 'n': 1, 's': '剑阵'}
tpl('飞剑'); tpl('泡影稚子'); tpl('「枪尖」')
assert STA[240530201][0] == '海洪胎动' and '【飓风大母】的韧性无法被削减' in STA[240530201][1] and '消灭所有【泡影稚子】可以解除此状态' in STA[240530201][1]
sk(922, '洪潮浪的分娩', ['飓风大母'], '若此时场上存在【泡影稚子】，【飓风大母】将一直施放【雨自初生便落坠】，直到所有【泡影稚子】被消灭')
sk(921, '雨自初生便落坠', ['飓风大母'], '')
SK[922]['psn'] = {'m': ['泡影稚子'], 'n': 1, 's': '海洪胎动', 'f': 921}
assert '【骑士之怒】：召唤【枪尖】的雕塑' in EXT[70000303] and '有4个雕塑在场时自身进入韧性保护状态' in EXT[70000303] and '【黄金奉还】：召唤【盾】' in EXT[70000303] and '【瑰丽之勋】：召唤【授勋】' in EXT[70000303]
sk(513, '枪之召唤', ['芒寒色正的银骑士'], '召唤4个【枪尖】')['psn'] = {'m': ['「枪尖」'], 'n': 4, 's': '骑士之怒'}
sk(514, '盾之召唤', ['芒寒色正的银骑士'], '召唤4个【盾】')['psn'] = {'n': 0, 's': '黄金奉还'}
sk(515, '授勋云集', ['芒寒色正的银骑士'], '召唤4个【授勋】')['psn'] = {'n': 0, 's': '瑰丽之勋'}
assert '【肃风之杪】、【缃叶之杪】、【繁花之杪】、【嘉实之杪】，统称为【建木枝梢】' in EXT[220240161]
BR = [f'{x}之杪（幻象）' for x in ('肃风', '缃叶', '繁花', '嘉实')]
for n in BR: tpl(n)
sk(266, '拱卫', ['丰饶玄鹿（幻象）'], '当场上存在4个建木枝梢时，丰饶玄鹿的韧性无法被削减，消灭任意建木枝梢可解除该效果')['pcn'] = {'m': BR, 'n': 4, 's': '拱卫'}

# ---- B4：黑日弓手 ----
assert STA[240330301][0] == '混沌秩序' and STA[240330301][1] == '【黑日弓手】不会主动行动，仅会在召唤自身的【黑日狮鹫】攻击后施放攻击，此时如果自身处于控制类负面状态或弱点击破状态，则改为解除自身的控制类负面状态与弱点击破状态。', STA[240330301]
sk(930, '永夜颁示', ['黑日狮鹫'], '【黑日弓手】不会主动行动，自身施放攻击后，所召唤的【黑日弓手】会施放一次攻击')
assert tpl('黑日狮鹫')['smn'] == {'930': [['黑日弓手', 1]]} and tpl('黑日弓手')['k'] == [1216] and SK[1216]['n'] == '恶潮飞矢' and SK[1216]['t'] == '群攻'
SK[930]['fo'] = 1216

# ---- B5：共舞的渴望 ----
assert STA[240530105] == ('共舞的渴望', '每次行动时施放【波涛与你相拥】，被弱点击破时解除。')
sk(672, '聆听海的礼赠', ['哀歌塞壬•无情无餍的深海妖'], '每次行动时施放【波涛与你相拥】'); sk(673, '波涛与你相拥', ['哀歌塞壬•无情无餍的深海妖'], '')
SK[672]['fs'] = 673

assert len(MON['m']) == 516
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)


# 引擎 1：enTp = 韧性现在能不能被削减
rep(' num(en.tough)) : m && m.tn ? m.tn : 0; } return en.__tm; };\n',
    ' num(en.tough)) : m && m.tn ? m.tn : 0; } return en.__tm; };\n'
    '    // 韧性保护（敌人第 18 / 28 批）：tpr = 到下一次行动前（sk.tp）；tpI = 施放 sk.tpi 那招之前（萨姆进入【次级燃烧】前）；\n'
    '    // psn / pcn = 场上有 ≥ n 个 m 里的敌人时（剑阵、海洪胎动、骑士之怒 / 拱卫），只在开了“我方伤害扣敌人生命值”时算（不然召唤物打不掉、永远破不了韧）\n'
    '    const psOn = (en, p) => eHpOn && !!p && num(p.n) > 0 && U.filter(z => z.kind === "enemy" && z !== en && !z.gone && (num(z.ehx) > 0 || eHpMaxOf(z) > 0) && (p.m || []).includes(z.mon)).length >= num(p.n);\n'
    '    const enTp = en => !!(en.tpr || en.tpI || psOn(en, en.psn)) || (eHpOn && !!en.mon && (m => !!m && (m.p || []).some(i => MON.sk[i] && psOn(en, MON.sk[i].pcn)))(monOf(en)));\n')
rep('          if (tg.tpr) { addLog(', '          if (enTp(tg)) { addLog(')
rep('        if (en.tpr && !was) return;   // 韧性保护', '        if (!was && enTp(en)) return;   // 韧性保护')
rep('if (!(mx > 0) || en.broken || en.tpr) continue;', 'if (!(mx > 0) || en.broken || enTp(en)) continue;')
# 引擎 2：开局状态 + 召唤的另外认的模板名（smn 第 3 项）
rep('(o => !!o && Object.values(o).some(L => L.some(a => a[0] === z.mon)))(smnOf(y)));   // MON.m.smn',
    '(o => !!o && Object.values(o).some(L => L.some(a => a[0] === z.mon || (a[2] || []).includes(z.mon))))(smnOf(y)));   // MON.m.smn')
rep('.filter(([k, L]) => L.some(a => a[0] === u.mon))', '.filter(([k, L]) => L.some(a => a[0] === u.mon || (a[2] || []).includes(u.mon)))')
rep('smnBy(z)) { z.gone = true; z.smwW = true; }   // 敌人卡 smw',
    'smnBy(z)) { z.gone = true; z.smwW = true; }\n'
    '    if (brkOn) for (const z of U) if (z.kind === "enemy" && z.mon && toughMax(z) > 0 && Array.isArray(z.seq)) { const k = MON.sk[z.seq.find(i => MON.sk[i] && MON.sk[i].tpi)]; if (k) { z.tpI = true; addLog(`${z.name}：施放【${k.n}】前韧性无法被削减（【弱点无效】）`, false, "var(--enemy)"); } }   // MON.sk.tpi（萨姆，敌人第 28 批）\n'
    '    // 敌人卡 smw')
rep('!U.some(z => z.smwW && L.some(a => a[0] === z.mon))) return;', '!U.some(z => z.smwW && L.some(a => a[0] === z.mon || (a[2] || []).includes(z.mon)))) return;')
rep('for (const [nm, n] of L) { let k = 0; for (const z of U) { if (k >= n) break; if (z.kind === "enemy" && z.smwW && z.gone && z.mon === nm) { smnIn(z); got.push(z); k++; } } }',
    'for (const [nm, n, alt] of L) { let k = 0; for (const z of U) { if (k >= n) break; if (z.kind === "enemy" && z.smwW && z.gone && (z.mon === nm || (alt || []).includes(z.mon))) { smnIn(z); if (sk.fo != null && MON.sk[sk.fo]) { z.foK = sk.fo; z.smBy = actor.id; } got.push(z); k++; } } }')
rep('（${got.map(z => z.name).join("、")} 登场，从头跑条）`', '（${got.map(z => z.name).join("、")} 登场，${sk.fo != null ? "不会主动行动，" + actor.name + " 施放攻击后跟着攻击一次" : "从头跑条"}）`')
rep('en.tcur = toughMax(en); en.sqo = -num(en.turns); syncAw();', 'en.tcur = toughMax(en); en.sqo = -num(en.turns); en.psn = null; en.fcS = null; en.foK = null; en.smBy = null; syncAw();')
rep('    const smnDo = (actor, skI, sk) => {   // MON.m.smn',
    '    const foDo = (actor, pool, main) => {   // MON.sk.fo：召唤自身的敌人施放攻击后跟着攻击一次；被控制（冻结）/ 弱点击破时改为解除（黑日弓手【混沌秩序】，敌人第 28 批）\n'
    '      for (const z of U) { if (z.kind !== "enemy" || z.gone || z.foK == null || z.smBy !== actor.id) continue; const k = MON.sk[z.foK];\n'
    '        if (z.broken || z.frozen) { const w = [z.frozen ? "冻结" : "", z.broken ? "弱点击破状态" : ""].filter(Boolean).join("和"); if (z.broken) { z.broken = false; z.yh = 0; z.cmzUsed = false; z.cmz = null; z.tcur = toughMax(z); marks.push({ t, uid: z.id, label: "韧性恢复", color: z.color, from: actor.name }); } z.frozen = false; syncAw(); addLog(`${z.name}：解除自身的${w}，这次不攻击`, false, "var(--enemy)"); continue; }\n'
    '        if (!z.atkWho) continue;\n'
    '        const tT = k.ht || k.t, tgs = HITALL.includes(tT) || k.ha ? pool : main ? [main] : [], x = eHitOn ? ((monOf(z) || {}).x || {})[z.foK] : null, eA = x ? eAtkOf(z) : 0;\n'
    '        marks.push({ t, uid: z.id, label: k.n, color: "var(--enemy)", from: actor.name }); addLog(`${z.name} 跟着 ${actor.name} 施放【${k.n}】`, false, "var(--enemy)");\n'
    '        batchFx(() => { for (const tg of tgs) apply({ id: z.id + "-hit", type: "hit", target: tg.id, value: num(k.sp), dmg: x && eA > 0 ? eA * num(x[0]) * allyDefM(tg, z) * eDmgM(z, tg) : 0 }, z, z.color); });\n'
    '        enemyDebuff(z, tgs, (z.skx || {})[z.foK], "sk" + z.foK); }\n'
    '    };\n'
    '    const smnDo = (actor, skI, sk) => {   // MON.m.smn')
rep('(u.sm && u.sm.noTurn) || u.noAct) continue;   // 不在场的召唤物', '(u.sm && u.sm.noTurn) || u.noAct || u.foK != null) continue;   // 不在场的召唤物')
# 引擎 3：出招
rep('&& MON.sk[actor.dblF] ? actor.dblF : null; if (fxA != null && krA == null) actor.sqo = num(actor.sqo) - 1;',
    '&& MON.sk[actor.dblF] ? actor.dblF : !FG && actor.fcS != null ? actor.fcS : !FG && actor.psn && MON.sk[actor.psn.f] && psOn(actor, actor.psn) ? actor.psn.f : null; if (fxA != null && krA == null) actor.sqo = num(actor.sqo) - 1;')
rep('          if (!FG) smnDo(actor, skIdx, sk);   // 召唤（敌人第 24 批）\n',
    '          if (!FG) smnDo(actor, skIdx, sk);   // 召唤（敌人第 24 批）\n'
    '          if (!FG && tgs.length && !actor.gone) foDo(actor, pool, main);\n'
    '          if (!FG && sk.tpi && actor.tpI) { actor.tpI = null; marks.push({ t, uid: actor.id, label: "韧性保护结束", color: "var(--enemy)", from: "" }); addLog(`${actor.name}【${sk.n}】：解除【弱点无效】，韧性可以被削减了`, false, "var(--enemy)"); }   // MON.sk.tpi（敌人第 28 批）\n'
    '          { const pk = !FG && (altOk ? MON.sk[skI0] : sk).psn;   // MON.sk.psn：场上有召唤物时韧性无法被削减（【剑阵】【海洪胎动】【骑士之怒】；n 0 = 换成别的姿态；敌人第 28 批）\n'
    '            if (pk) { actor.psn = num(pk.n) > 0 ? pk : null; if (actor.psn && psOn(actor, pk) && toughMax(actor) > 0) addLog(`${actor.name}【${pk.s}】：场上有${num(pk.n) > 1 ? " ≥" + num(pk.n) + " 个" : ""}【${pk.m.join("、")}】时韧性无法被削减${pk.f != null && MON.sk[pk.f] ? `，并一直施放【${MON.sk[pk.f].n}】` : ""}`, false, "var(--enemy)"); } }\n'
    '          if (!FG && sk.fs != null && MON.sk[sk.fs] && !actor.broken) { actor.fcS = sk.fs; addLog(`${actor.name}【${sk.n}】：之后每次行动都施放【${MON.sk[sk.fs].n}】，被弱点击破时解除`, false, "var(--enemy)"); }   // MON.sk.fs：【共舞的渴望】（敌人第 28 批）\n')
rep('      en.tcur = 0; en.broken = true; en.flT = null;', '      en.tcur = 0; en.broken = true; en.fcS = null; en.flT = null;')

li = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 28 批')
