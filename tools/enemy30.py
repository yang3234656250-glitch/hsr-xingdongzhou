"""敌人第 30 批（2026-12-19 晚，每日敌人任务，没改 tv：新字段都是“没有就是旧行为”，没有存档字段，不用迁移）。
用法：python3 -I tools/enemy30.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig MonsterStatusConfig）

A. 被召唤的同名不同形态 6 个（字段照 monlib.build，同第 27～29 批；新名字带召唤者，“•”前面那段）：
   丰饶玄莲（乘间抵隙的煽动者）8012204、破灭玄莲（乘间抵隙的煽动者）8012214
     = 乘间抵隙的煽动者 801502201～04（StageConfig 420141 等 12 关）的召唤列表 [8012204, 8012214]；
       MON 里原来的同名模板是不死神实•幻胧召唤的 8012200 / 8012210（技能、弱点、韧性都不同）。
   天谴斗士 / 天谴哲人 / 天谴猎手 / 天谴歌队（巨剑守护）4012011 / 4012022 / 4012032 / 4012042
     = 巨剑守护•陷坚挫锐的先锋将 4013014 / 401301401 / 4013015（LocalLegend 4260010 等 15 关）的召唤列表；
       原来的同名模板是天谴先锋召唤的 401201x（速度 100、韧性 90、多一个天赋【城邦守护者】）。
     天谴猎手（巨剑守护）的【送出哀泣的飞矢】“优先对我方全体目标逐个攻击1次”按群攻选目标（ht，同已有的同名招）。
     先锋将【快从坟墓中苏生】原文只写“召唤【泰坦眷属】”，没写召唤几个、哪几种，不写 smn（敌人卡勾“等召唤才登场”不会自动登场）。
   ph：PhaseList 全是第 1 阶段的不写；rs：同第 23 批（和“弱点 0 / 其他 20%”不同的才写）。
B1. 乘间抵隙的煽动者【双生】召唤的改成新的两种（smn 第 3 项 = 也认的旧模板名，已放的「丰饶玄莲」「破灭玄莲」卡照旧能被召唤）。
B2. 忆域迷因「狂怒褪去之壳」（勾魂摄魄的支配者）【哀哭如风悲鸣】“进入蓄力状态……每次行动施放【痛恶如刺剔骨】，自身被弱点击破后解除蓄力状态”
    = fs（同第 28 批【共舞的渴望】：之后每次行动固定放这招，被弱点击破时解除）；官方状态【无明火】230130101“弱点被击破时解除”。
B3. 被囚禁的秘所思【亵渎的咒诅】/ 被操弄的逻各斯【痴愚的求索】“锁定1个我方目标……【反造物主】下次行动施放【莫要困毙洞中】/【莫要臣服暴政】”：
    新字段 MON.sk[].olk = {m: [首领模板名], n: 首领的招名}：施放后在场上这些首领的 z.olk（数组）末尾记 {s 施放者, k 招下标, id 锁定的角色}，
    首领下一次行动固定放最早的那个（不推进出招表，同 krS / fcS）并打锁定的角色（借用 lkT）；秘所思 / 逻各斯在首领行动前都点名了时，
    按先后排到之后的行动各放一次（原文没写同时两个时怎么办，存疑，记在差异清单等用户确认）；
    官方状态【将带来解脱】240350103 /【将掀起反叛】240350104“受到致命攻击后可解除该状态”→ 施放者受到致命攻击（被消灭或陷入【重创】）时清掉。
"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, WK, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 30 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
assert len(MON['m']) == 519 and len(SK) == 1494, (len(MON['m']), len(SK))
M = Mon(D); T = M.T; L = M.L
clean = lambda x: re.sub(r'<[^>]+>', '', x or '')
STA = {x['StatusID']: (clean(T(x['StatusName'])), clean(T(x['StatusDesc']))) for x in L('MonsterStatusConfig')}

# ---- A0：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f
EXTRA = ('n', 't', 'sp', 'd')
NM0, NS0 = len(MON['m']), len(SK)


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return {SK[i]['n'] for i in m.get('k', []) + m.get('p', []) if SK[i]['n']}


def owners(i): return [m['n'] for m in MON['m'] if i in m.get('k', []) + m.get('p', [])]


def stages(mid): return [st['StageID'] for st in L('StageConfig') if any(mid in w.values() for w in st.get('MonsterList', []))]


# ---- A：召唤列表 ----
for b in (801502201, 801502202, 801502203, 801502204):
    assert M.name(b) == '乘间抵隙的煽动者' and M.MC[b]['SummonIDList'] == [8012204, 8012214] and stages(b), b
for b in (4013014, 401301401, 4013015):
    assert M.name(b) == '巨剑守护•陷坚挫锐的先锋将' and M.MC[b]['SummonIDList'] == [4012011, 4012022, 4012032, 4012042] and stages(b), b
assert names(tpl('乘间抵隙的煽动者')) == {clean(T(M.MS[x]['SkillName'])) for x in M.MC[801502201]['SkillList'] if T(M.MS[x].get('SkillName'))}

NEW = [(8012204, '丰饶玄莲', '乘间抵隙的煽动者', {'w': '火雷风虚', 's': 120, 'tn': 300, 'r': 'M', 'h': 465, 'rs': {'物': 40, '冰': 40, '量': 40}}),
       (8012214, '破灭玄莲', '乘间抵隙的煽动者', {'w': '火雷风虚', 's': 120, 'tn': 240, 'r': 'M', 'h': 697.5, 'rs': {'物': 40, '冰': 40, '量': 40}}),
       (4012011, '天谴斗士', '巨剑守护', {'w': '雷量虚', 's': 110, 'tn': 300, 'r': 'M', 'h': 558}),
       (4012022, '天谴哲人', '巨剑守护', {'w': '火冰虚', 's': 120, 'tn': 300, 'r': 'M', 'h': 558}),
       (4012032, '天谴猎手', '巨剑守护', {'w': '冰雷量', 's': 110, 'tn': 300, 'r': 'M', 'h': 465}),
       (4012042, '天谴歌队', '巨剑守护', {'w': '物雷虚', 's': 120, 'tn': 300, 'r': 'M', 'h': 558})]
# 送出哀泣的飞矢“发动数次攻击，优先对我方全体目标逐个攻击1次”= 每人至少挨 1 次，按群攻选目标（同已有的 1052 / 击三千里之火 ht 群攻）
HT = {4012032: {'送出哀泣的飞矢': '群攻'}}
for mid, base, by, want in NEW:
    nm = f'{base}（{by}）'
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    olds = [m for m in MON['m'][:NM0] if re.sub(r'（[^（）]*）$', '', m['n']) == base]; assert olds, nm
    mc = M.MC[mid]; offn = {clean(T(M.MS[x]['SkillName'])) for x in mc['SkillList'] if T(M.MS[x].get('SkillName'))}
    assert all(offn != names(o) for o in olds), nm
    n0 = len(SK); o = M.build(MON, mid, nm, ht=HT.get(mid))
    for i in o['k'] + o.get('p', []):   # 已有同名同原文技能的附加字段照抄（全部一致才抄）
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False)
              for j, k in enumerate(SK) if j < n0 and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    sid = {clean(T(M.MS[x]['SkillName'])): x for x in mc['SkillList'] if T(M.MS[x].get('SkillName'))}
    pls = [list(M.MS[sid[SK[i]['n']]].get('PhaseList') or []) for i in o['k']]
    mx = max([max(p) for p in pls if p] or [0])
    if mx > 1: o['ph'] = {str(mx): pls}
    w = set(mc['StanceWeakList']); rs = {}
    for x in mc['DamageTypeResistance']:
        e = x['DamageType']; v = num(round(x['Value'].get('Value', 0) * 100, 4))
        if v != (0 if e in w else 20): rs[WK[e]] = v
    if rs: o['rs'] = {k: rs[k] for k in '物火冰雷风量虚' if k in rs}
    assert {k: o.get(k) for k in want} == want and ('rs' in o) == ('rs' in want), (nm, o)
    MON['m'].append(o)
    print('A', mid, {k: v for k, v in o.items() if k not in ('k', 'p')},
          'k', [(SK[i]['n'], SK[i]['t'], SK[i]['sp'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])])


def sk(i, nm, who, sub):
    assert SK[i]['n'] == nm and sorted(owners(i)) == sorted(who) and sub in SK[i]['d'], (i, SK[i], owners(i)); return SK[i]


# ---- B1：双生召唤新形态 ----
inc = tpl('乘间抵隙的煽动者'); assert inc['smn'] == {'69': [['丰饶玄莲', 1], ['破灭玄莲', 1]]}
sk(69, '双生', ['乘间抵隙的煽动者'], '召唤【丰饶玄莲】和【破灭玄莲】')
inc['smn'] = {'69': [['丰饶玄莲（乘间抵隙的煽动者）', 1, ['丰饶玄莲']], ['破灭玄莲（乘间抵隙的煽动者）', 1, ['破灭玄莲']]]}

# ---- B2：哀哭如风悲鸣 = fs ----
assert STA[230130101] == ('无明火', '每层使【痛恶如刺剔骨】额外造成1次伤害，最多叠加5层。弱点被击破时解除。'), STA[230130101]
k = sk(1465, '哀哭如风悲鸣', ['忆域迷因「狂怒褪去之壳」（勾魂摄魄的支配者）'], '每次行动施放【痛恶如刺剔骨】，自身被弱点击破后解除蓄力状态')
assert 'fs' not in k and SK[1467]['n'] == '痛恶如刺剔骨' and 1467 in tpl('忆域迷因「狂怒褪去之壳」（勾魂摄魄的支配者）')['k']
k['fs'] = 1467

# ---- B3：别的敌人锁定、反造物主施放 ----
assert STA[240350103] == ('将带来解脱', '【反造物主】下次行动施放【莫要困毙洞中】，受到致命攻击后可解除该状态。'), STA[240350103]
assert STA[240350104] == ('将掀起反叛', '【反造物主】下次行动施放【莫要臣服暴政】，受到致命攻击后可解除该状态。'), STA[240350104]
boss = tpl('反造物主，流溢之恨')
for i, nm, who, n2 in ((1168, '亵渎的咒诅', '被囚禁的秘所思', '莫要困毙洞中'), (1176, '痴愚的求索', '被操弄的逻各斯', '莫要臣服暴政')):
    k = sk(i, nm, [who], f'锁定1个我方目标，进入【将')
    assert f'【反造物主】下次行动施放【{n2}】' in k['d'] and k['t'] == '蓄力' and 'olk' not in k and 'lk' not in k
    assert [j for j in boss['k'] if SK[j]['n'] == n2] and SK[[j for j in boss['k'] if SK[j]['n'] == n2][0]]['t'] == '单攻'
    assert '对锁定目标' in SK[[j for j in boss['k'] if SK[j]['n'] == n2][0]]['d']
    k['olk'] = {'m': ['反造物主，流溢之恨'], 'n': n2}
# 承露天人版的反造物主没有这两招，不加
assert not {'莫要困毙洞中', '莫要臣服暴政'} & names(tpl('反造物主，流溢之恨（承露天人）'))

assert [SK[i].get('ht') for i in tpl('天谴猎手（巨剑守护）')['k']] == ['群攻'] and '优先对我方全体目标逐个攻击1次' in SK[tpl('天谴猎手（巨剑守护）')['k'][0]]['d']
assert len(MON['m']) == 525
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)


# 引擎 B3：首领下次行动固定放被点名的招
rep('          const fxA = krA != null ? krA : !FG && actor.dblF != null',
    '          const olA = !FG && actor.olk && actor.olk.length ? (Q => { let o; while ((o = Q.shift())) { const s0 = byId[o.s]; if (!MON.sk[o.k] || !s0 || s0.gone || s0.zcS) continue; actor.lkT = { id: o.id, n: MON.sk[o.k].n }; addLog(`${actor.name}：${s0.name} 点名这次行动施放【${MON.sk[o.k].n}】${Q.length ? `（还有 ${Q.length} 个点名排在之后的行动）` : ""}`, false, "var(--enemy)"); return o.k; } return null; })(actor.olk) : null; if (olA != null && krA == null) actor.sqo = num(actor.sqo) - 1;   // MON.sk.olk：【将带来解脱】/【将掀起反叛】（敌人第 30 批）\n'
    '          const fxA = krA != null ? krA : olA != null ? olA : !FG && actor.dblF != null')
rep('          if (sk.fl) for (const z of U) { if (z.kind !== "enemy" || z.gone || !z.flT',
    '          if (!FG && sk.olk && main && aw !== "all") for (const z of U) { if (z.kind !== "enemy" || z.gone || z === actor || !sk.olk.m.includes(String(z.mon || ""))) continue; const kk = ((monOf(z) || {}).k || []).find(i => MON.sk[i] && MON.sk[i].n === sk.olk.n); if (kk == null) continue; (z.olk = z.olk || []).push({ s: actor.id, k: kk, id: main.id }); addLog(`${actor.name}【${sk.n}】：锁定 ${main.name}，${z.name} 下次行动施放【${sk.olk.n}】（${actor.name} 受到致命攻击时解除）`, false, "var(--enemy)"); }   // MON.sk.olk（敌人第 30 批）\n'
    '          if (sk.fl) for (const z of U) { if (z.kind !== "enemy" || z.gone || !z.flT')
rep('    const killEnemy = (en, killer) => {\n',
    '    const killEnemy = (en, killer) => {\n'
    '      for (const z of U) if (z.olk && z.olk.some(o => o.s === en.id)) { z.olk = z.olk.filter(o => o.s !== en.id); addLog(`${en.name} 受到致命攻击：解除对 ${z.name} 的点名`, false, "var(--enemy)"); }   // MON.sk.olk：“受到致命攻击后可解除该状态”（敌人第 30 批）\n')

li = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 30 批')
