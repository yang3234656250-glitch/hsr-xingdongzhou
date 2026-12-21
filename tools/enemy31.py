"""敌人第 31 批（2026-12-20 晚，每日敌人任务，没改 tv：新字段都是“没有就是旧行为”，没有存档字段，不用迁移）。
用法：python3 -I tools/enemy31.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig MonsterStatusConfig）

A. 被召唤的同名不同形态 5 个（字段照 monlib.build，同第 27～30 批；名字后缀 = 召唤者名字“•”前那段）：
   「贼灵」巴特鲁斯（狮震八方）4012052、流星铁鹰（狮震八方）4022011、月夜天马（狮震八方）4023021
     = 狮震八方•皎阳似火的飞翼兽 4023011（LocalLegend 4260020 等 7 关）/ 402301101 / 4023012 的召唤列表；
       402301101 召唤的是流星铁鹰 402201101（同模板 4022011，只有生命 418.5 不同），按 4022011 写。
     巴特鲁斯官方 3 个【复诵谜面的双关语】里 401205202 / 401205203 名字相同、描述和参数都是空的，不收（只收 401205201）。
   戮力双雄•铸铠御戈的白卫士（黑斗士）4013017 = 戮力双雄•歃血联战的黑斗士 4033022（LocalLegend 4260120 等 7 关）的召唤列表；
     召唤者名字“•”前那段（戮力双雄）和它自己的一样，后缀改用（黑斗士）。
   颁赐者，千军首，天谴之矛（兵戈扰攘的常胜军）401402101 = 兵戈扰攘的常胜军 401401301（Challenge 关卡 420381 / 420481）的召唤列表；
     401402102～104（401401302～304 召唤）数值、技能完全相同。召唤者名字里没有“•”，后缀用全名。
   ph：PhaseList 全是第 1 阶段的不写；rs：同第 23 批（和“弱点 0 / 其他 20%”不同的才写）。
B1. 颁赐者（兵戈扰攘的常胜军）【或被征服，或死】“召唤4个【被征服者】”：smn（官方召唤列表 401206101 = MON「被征服者」，数值逐项核对）。
B2. 同上【畏怖溃军皆成铠仗】“吸收剩余的【被征服者】”：新字段 MON.sk[].abs = [模板名]：施放后场上这些敌人卡离场（不算被消灭），
    并记成“等召唤才登场”（smwW），之后的【或被征服，或死】能把它们重新召唤上来。
B3. 「贼灵」巴特鲁斯（狮震八方）【复诵谜面的双关语】“提出谜题……下次行动时，【巴特鲁斯】离开战斗”：
    新字段 MON.sk[].lb = "nx"：施放后记下，它的下一次行动（被冻结跳过的回合不算）开始时离开战斗（leaveEn，不算被消灭），这次不出招。
"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, WK, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 31 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
assert len(MON['m']) == 525 and len(SK) == 1506, (len(MON['m']), len(SK))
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
STG_ = L('StageConfig')


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return {SK[i]['n'] for i in m.get('k', []) + m.get('p', []) if SK[i]['n']}


def offnames(mid): return {clean(T(M.MS[x]['SkillName'])) for x in M.MC[mid]['SkillList'] if x in M.MS and T(M.MS[x].get('SkillName'))}


def stages(mid): return [st['StageID'] for st in STG_ if any(mid in w.values() for w in st.get('MonsterList', []))]


# ---- A：召唤列表 ----
assert M.name(4023011) == '狮震八方•皎阳似火的飞翼兽' and M.MC[4023011]['SummonIDList'] == [4022011, 4023021, 4012052] and len(stages(4023011)) == 7
assert M.MC[402301101]['SummonIDList'] == [402201101, 4023021, 4012052] and M.MC[4023012]['SummonIDList'] == [4022011]
assert M.MC[402201101]['MonsterTemplateID'] == 4022011 and M.MC[402201101]['SkillList'] == M.MC[4022011]['SkillList']
assert M.name(4033022) == '戮力双雄•歃血联战的黑斗士' and M.MC[4033022]['SummonIDList'] == [4032052, 4032042, 4013017] and len(stages(4033022)) == 7
assert M.name(401401301) == '兵戈扰攘的常胜军' and M.MC[401401301]['SummonIDList'] == [401402101] and stages(401401301) == [420381, 420481]
for b, c in ((401401302, 401402102), (401401303, 401402103), (401401304, 401402104)):
    assert M.MC[b]['SummonIDList'] == [c] and M.stats(c) == M.stats(401402101) and M.MC[c]['SkillList'] == M.MC[401402101]['SkillList']
# 常胜军这几个配置就是 MON 里的「兵戈扰攘的常胜军」（技能名集合一致）
assert names(tpl('兵戈扰攘的常胜军')) == offnames(401401301)

# 巴特鲁斯：空描述的同名重复招不收
BAT = M.MC[4012052]['SkillList']
assert BAT == [401205201, 401205202, 401205203, 401205204, 401205205]
for x in (401205202, 401205203):
    assert clean(T(M.MS[x]['SkillName'])) == '复诵谜面的双关语' and not M.desc(M.MS[x]) and not (M.MS[x].get('ParamList') or []), x
M.MC[4012052] = dict(M.MC[4012052], SkillList=[401205201, 401205204, 401205205])

NEW = [(4012052, '「贼灵」巴特鲁斯', '狮震八方', {'w': '', 's': 110, 'tn': 0, 'r': 'M', 'h': 232.5}),
       (4022011, '流星铁鹰', '狮震八方', {'w': '量虚', 's': 120, 'tn': 90, 'r': 'M', 'h': 186}),
       (4023021, '月夜天马', '狮震八方', {'w': '火量虚', 's': 100, 'tn': 600, 'r': 'E', 'h': 837}),
       (4013017, '戮力双雄•铸铠御戈的白卫士', '黑斗士', {'w': '冰雷风', 's': 110, 'tn': 480, 'r': 'E', 'h': 465, 'd': 0.5, 'a': 15}),
       (401402101, '颁赐者，千军首，天谴之矛', '兵戈扰攘的常胜军', {'w': '', 's': 60, 'tn': 0, 'r': 'L', 'h': 5580, 'd': 0.5})]
for mid, base, by, want in NEW:
    nm = f'{base}（{by}）'
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    olds = [m for m in MON['m'][:NM0] if re.sub(r'（[^（）]*）$', '', m['n']) == base]; assert olds, nm
    mc = M.MC[mid]; offn = offnames(mid)
    assert all(offn != names(o) for o in olds), nm
    n0 = len(SK); o = M.build(MON, mid, nm)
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
    assert {k: o.get(k) for k in want} == want and 'rs' not in o, (nm, o)
    MON['m'].append(o)
    print('A', mid, {k: v for k, v in o.items() if k not in ('k', 'p')},
          'k', [(SK[i]['n'], SK[i]['t'], SK[i]['sp'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])])


def sk_of(m, nm):
    r = [i for i in m['k'] if SK[i]['n'] == nm]; assert len(r) == 1, (m['n'], nm); return SK[r[0]], r[0]


# 月夜天马（狮震八方）：两倍上弦月（蓄力）后面紧跟六倍满月
yt = tpl('月夜天马（狮震八方）'); qn = [SK[i]['n'] for i in yt['q']]
assert qn == ['创造月光', '三倍下弦月', '两倍上弦月', '六倍满月'], qn
assert '与【狮震八方】共同施放，对我方全体目标造成伤害' in sk_of(yt, '三倍下弦月')[0]['d'] and 'sw' not in sk_of(yt, '三倍下弦月')[0]
assert '【月夜天马】受到的伤害均由【狮震八方】承受' in SK[yt['p'][0]]['d']
# 白卫士（黑斗士）：没有蓄力 / 分摊那两招
bw = tpl('戮力双雄•铸铠御戈的白卫士（黑斗士）'); assert [SK[i]['n'] for i in bw['q']] == ['从黎明杀往天帷', '快从坟墓中苏生'] and 'ph' not in bw

# ---- B1：颁赐者（兵戈扰攘的常胜军）召唤 4 个被征服者 ----
bc = tpl('颁赐者，千军首，天谴之矛（兵戈扰攘的常胜军）')
assert bc['ph'] == {'2': [[1, 2], [2], [2]]}, bc.get('ph')
k1, i1 = sk_of(bc, '或被征服，或死'); assert k1['d'] == '召唤4个【被征服者】。' and k1['t'] == '妨害'
bz = tpl('被征服者'); assert M.MC[401402101]['SummonIDList'] == [401206101] and M.name(401206101) == '被征服者'
mz = M.build({'m': [], 'sk': []}, 401206101)
assert {f: bz.get(f) for f in ('s', 'w', 'tn', 'a', 'h', 'r')} == {f: mz.get(f) for f in ('s', 'w', 'tn', 'a', 'h', 'r')}, (bz, mz)
assert names(bz) == offnames(401206101)
bc['smn'] = {str(i1): [['被征服者', 4]]}

# ---- B2：畏怖溃军皆成铠仗 吸收剩余的被征服者 ----
k2, _ = sk_of(bc, '畏怖溃军皆成铠仗'); assert k2['d'].startswith('吸收剩余的【被征服者】') and 'abs' not in k2
k2['abs'] = ['被征服者']

# ---- B3：巴特鲁斯（狮震八方）下次行动时离开战斗 ----
bt = tpl('「贼灵」巴特鲁斯（狮震八方）'); k3, i3 = sk_of(bt, '复诵谜面的双关语')
assert bt['k'] == [i3] and bt['q'] == [i3] and k3['t'] == '其他' and k3['sp'] == 0
assert k3['d'] == '【巴特鲁斯】提出谜题，进入【出谜】状态。我方可施放【战技】、【终结技】回应谜题。下次行动时，【巴特鲁斯】离开战斗。'
k3['lb'] = 'nx'
assert [SK[i]['n'] for i in bt['p']] == ['阐释循环往复', '答解晦涩艰深']

assert len(MON['m']) == 530
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)


# 引擎 B3：下次行动开始时离开战斗（攻击段之前），这次不出招
rep('      // 敌人攻击：按卡片设置打谁（全体 / 轮流 / 指定），被打的角色受击回能并触发“受到攻击时”\n'
    '      if (actor.kind === "enemy" && actor.atkWho && !rec.frz) {\n',
    '      const lbNx = actor.kind === "enemy" && !FG && !rec.frz && !actor.gone && actor.lbNx != null && MON.sk[actor.lbNx] ? MON.sk[actor.lbNx] : null; if (lbNx) { actor.lbNx = null; leaveEn(actor, lbNx); }   // MON.sk.lb "nx"：施放后下次行动时离开战斗（「贼灵」巴特鲁斯（狮震八方）；被冻结跳过的回合不算；敌人第 31 批）\n'
    '      // 敌人攻击：按卡片设置打谁（全体 / 轮流 / 指定），被打的角色受击回能并触发“受到攻击时”\n'
    '      if (actor.kind === "enemy" && actor.atkWho && !rec.frz && !lbNx) {\n')
rep('          if (!FG && sk.lb === "self" && !actor.gone) {',
    '          if (!FG && sk.lb === "nx" && !actor.gone) { actor.lbNx = skI; addLog(`${actor.name}【${sk.n}】：下次行动时离开战斗`, false, "var(--enemy)"); }   // MON.sk.lb "nx"（敌人第 31 批）\n'
    '          if (!FG && Array.isArray(sk.abs)) { const ab = U.filter(z => z.kind === "enemy" && z !== actor && !z.gone && sk.abs.includes(String(z.mon || ""))); for (const z of ab) { z.gone = true; z.smwW = true; marks.push({ t, uid: z.id, label: "被吸收", color: "var(--enemy)", from: actor.name }); } addLog(`${actor.name}【${sk.n}】：${ab.length ? "吸收 " + ab.map(z => z.name).join("、") + "（离场，不算被消灭；之后可以再被召唤）" : "场上没有【" + sk.abs.join("、") + "】可以吸收"}`, false, "var(--enemy)"); if (ab.length) syncAw(); }   // MON.sk.abs：吸收剩余的【被征服者】（敌人第 31 批）\n'
    '          if (!FG && sk.lb === "self" && !actor.gone) {')
# 被召唤 / 重新登场时清掉“下次行动离开”
rep('en.psn = null; en.fcS = null; en.foK = null; en.smBy = null; syncAw();',
    'en.psn = null; en.fcS = null; en.foK = null; en.smBy = null; en.lbNx = null; syncAw();')
rep('      en.buffs = []; en.dots = []; en.wk = []; en.st = {}; en.frozen = false; en.cmz = null; en.cmzUsed = false; en.yh = 0; en.broken = false; en.tcur = toughMax(en); syncAw();\n',
    '      en.buffs = []; en.dots = []; en.wk = []; en.st = {}; en.frozen = false; en.cmz = null; en.cmzUsed = false; en.yh = 0; en.broken = false; en.tcur = toughMax(en); en.lbNx = null; syncAw();\n')

li = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 31 批')
