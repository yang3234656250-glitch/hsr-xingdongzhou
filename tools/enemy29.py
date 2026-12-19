"""敌人第 29 批（2026-12-18 晚，每日敌人任务，没改 tv：新字段都是“没有就是旧行为”，没有存档字段，不用迁移）。
（当时推不上仓库，2026-12-19 每日校对按项目文档「敌人任务-2026-12-18-敌人第29批-未推送补丁」转录；index.html 的改动按 claude.ai 页面第 485 版合回，没有重跑本脚本。）
用法：python3 -I tools/enemy29.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig MonsterStatusConfig）

A. 末日兽（历战余响「毁灭者的末路」，StageConfig 1052010～1052016 只有 Monster0 = 8015010）召唤的 3 个部位，和 MON 里已有的同名模板
   （模拟宇宙 / 主线那套：速度 90、韧性 300 / 420、有假死 / 守备、技能不同）不是同一形态，按官方 MonsterConfig 8015010 的 SummonIDList 新加：
   灾虐的右手（末日兽）8012140、黎明的左手（末日兽）8012142、反物质引擎（末日兽）8013141（字段照 monlib.build；
   ph = 官方 PhaseList（填了分阶段生命值才生效，同敌人第 11 批）；rs = 官方抗性里和“弱点 0 / 其他 20%”不同的，同敌人第 23 批）。
   另一个末日兽配置 8015011 召唤的 8012143 / 8012145 / 8013144（速度 135、韧性 60、攻击 / 生命 ×0.8）没有关卡用到，没加。
B1. 自爆：原文“引爆自身”的 3 招（自爆模块 959：自动机兵•蜘蛛等 5 个模板；引爆扩散 1104 / 1470：次蛰虫、次蛰虫（遮天蔽日的噬星蠹））
    新字段 MON.sk[].lb = "self"：施放后这个敌人离场（同 lb 的离开战斗：不算被我方消灭，没有击杀回能、不触发“消灭敌人时”和仇隙）。
    以前放完还留在场上、按出招表接着轮。被召唤的（smw）照样能再被召唤。
B2. 末日兽【古兽余威】（官方状态 280150102【余威】“【灾虐的右手】【黎明的左手】【反物质引擎】被全部击溃前无法被指定为攻击目标”）：
    新字段 MON.sk[].utg = 模板名数组：场上还有这些敌人时，这个敌人不进我方的目标列表（ENo：主目标 / 相邻 / 其余），
    只在场上真的放了部位卡时生效（只放末日兽 = 和以前一样）；没开“我方伤害扣敌人生命值”时部位不会被击溃，末日兽一直不是目标。
"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, WK, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 29 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
assert len(MON['m']) == 516 and len(SK) == 1481, (len(MON['m']), len(SK))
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


# ---- A：末日兽的 3 个部位 ----
boss = M.MC[8015010]; assert M.name(8015010) == '末日兽' and boss['SummonIDList'] == [8012140, 8013141, 8012142]
stg = [st['StageID'] for st in L('StageConfig') if any(8015010 in w.values() for w in st.get('MonsterList', []))]
assert stg == list(range(1052010, 1052017)), stg
assert tpl('末日兽')['p'] == [1311] and SK[1311]['n'] == '古兽余威'
NEW = [(8012140, '灾虐的右手', [], {'w': '火冰', 's': 120, 'tn': 120, 'r': 'M', 'h': 465, 'rs': {'虚': 40}}),
       (8012142, '黎明的左手', [], {'w': '火风', 's': 120, 'tn': 120, 'r': 'M', 'h': 465, 'rs': {'量': 40}}),
       (8013141, '反物质引擎', [('灾虐前兆', '末日临空')], {'w': '物火', 's': 100, 'tn': 180, 'r': 'E', 'h': 874.2, 'rs': {'量': 40, '虚': 40}})]
for mid, base, qfix, want in NEW:
    nm = f'{base}（末日兽）'
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    olds = [m for m in MON['m'][:NM0] if m['n'] == base]; assert len(olds) == 1
    mc = M.MC[mid]; offn = {clean(T(M.MS[x]['SkillName'])) for x in mc['SkillList']}
    assert offn != names(olds[0]), nm
    n0 = len(SK); o = M.build(MON, mid, nm, qfix=qfix)
    for i in o['k'] + o.get('p', []):   # 已有同名同原文技能的附加字段照抄（全部一致才抄）
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False)
              for j, k in enumerate(SK) if j < n0 and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    # 官方 PhaseList（和 k 一一对应）
    sid = {clean(T(M.MS[x]['SkillName'])): x for x in mc['SkillList']}
    pls = [list(M.MS[sid[SK[i]['n']]].get('PhaseList') or []) for i in o['k']]
    if any(pls): o['ph'] = {str(max(max(p) for p in pls if p)): pls}
    # 抗性（同敌人第 23 批 dev）
    w = set(mc['StanceWeakList']); rs = {}
    for x in mc['DamageTypeResistance']:
        e = x['DamageType']; v = num(round(x['Value'].get('Value', 0) * 100, 4))
        if v != (0 if e in w else 20): rs[WK[e]] = v
    if rs: o['rs'] = {k: rs[k] for k in '物火冰雷风量虚' if k in rs}
    assert {k: o.get(k) for k in want} == want, (nm, o)
    MON['m'].append(o)
    print('A', mid, {k: v for k, v in o.items() if k not in ('k', 'p')},
          'k', [(SK[i]['n'], SK[i]['t'], SK[i]['sp'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])])
assert tpl('灾虐的右手（末日兽）')['ph'] == {'2': [[1], [1, 2], [2]]}
assert tpl('反物质引擎（末日兽）')['ph'] == {'2': [[1], [1], [2], [1, 2], [2], [2]]}
assert [SK[i]['n'] for i in tpl('反物质引擎（末日兽）')['q']] == ['虚明裂变', '灾厄侵袭', '引擎升变', '顺逆湮灭', '灾虐前兆', '末日临空']
assert [SK[i]['n'] for i in tpl('反物质引擎（末日兽）')['p']] == ['引擎狭缝']


def sk(i, nm, who, sub):
    assert SK[i]['n'] == nm and sorted(owners(i)) == sorted(who) and sub in SK[i]['d'], (i, SK[i], owners(i)); return SK[i]


# ---- B1：引爆自身 = 施放后离场 ----
hits = [i for i, k in enumerate(SK) if '引爆自身' in k['d']]
assert hits == [959, 1104, 1470], hits
sk(959, '自爆模块', ['「新人克星」尤尔', '「新人克星」希罗', '「遥控支援系统•轻骑兵」', '偷窃零件的机器人', '自动机兵•蜘蛛'], '引爆自身，对指定我方单体及其相邻目标造成火属性伤害')
sk(1104, '引爆扩散', ['次蛰虫'], '引爆自身，对指定我方单体及相邻目标造成风属性伤害')
sk(1470, '引爆扩散', ['次蛰虫（遮天蔽日的噬星蠹）'], '引爆自身，对指定我方单体及相邻目标造成风属性伤害')
for i in hits:
    assert 'lb' not in SK[i]; SK[i]['lb'] = 'self'

# ---- B2：末日兽【余威】 ----
assert STA[280150102] == ('余威', '【灾虐的右手】【黎明的左手】【反物质引擎】被全部击溃前无法被指定为攻击目标。'), STA[280150102]
assert STA[280150121] == STA[280150102]
sk(1311, '古兽余威', ['末日兽'], '当【反物质引擎】、【灾虐的右手】、【黎明的左手】未被全部击溃时，无法攻击末日兽。')
SK[1311]['utg'] = ['反物质引擎', '灾虐的右手', '黎明的左手', '反物质引擎（末日兽）', '灾虐的右手（末日兽）', '黎明的左手（末日兽）']
for n in SK[1311]['utg']: tpl(n)

assert len(MON['m']) == 519
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)


# 引擎 B2：ENo 去掉“场上还有 utg 里的敌人”的
rep('      const A = U.filter(z => z.kind === "enemy" && !z.gone); if (A.length <= 1) { A.na = 0; return A; }\n',
    '      const A = (A0 => A0.some(utgOn) ? (A1 => A1.length ? A1 : A0)(A0.filter(z => !utgOn(z))) : A0)(U.filter(z => z.kind === "enemy" && !z.gone)); if (A.length <= 1) { A.na = 0; return A; }   // utgOn：末日兽【余威】（敌人第 29 批）\n')
rep('    const ENo = () => {   // 在场敌人：',
    '    // MON.sk.utg（天赋）：场上还有这些模板的敌人时，自己无法被指定为攻击目标，不进 ENo（末日兽【古兽余威】/ 官方状态【余威】，敌人第 29 批）\n'
    '    const UTG = new Map(MON.m.map(m => [m.n, ((m.p || []).map(i => MON.sk[i]).find(k => k && k.utg) || {}).utg]).filter(x => x[1]));\n'
    '    const utgOn = z => !!z.mon && (L => !!L && U.some(y => y !== z && y.kind === "enemy" && !y.gone && L.includes(y.mon)))(UTG.get(z.mon));\n'
    '    const ENo = () => {   // 在场敌人：')
# 引擎 B1：施放 lb "self" 的招后离场
rep('          if (!FG && sk.fs != null && MON.sk[sk.fs] && !actor.broken) {',
    '          if (!FG && sk.lb === "self" && !actor.gone) { actor.gone = true; marks.push({ t, uid: actor.id, label: "自爆离场", color: "var(--enemy)", from: "" }); addLog(`${actor.name}【${sk.n}】：引爆自身后离场（不算被我方消灭）`, false, "var(--enemy)"); syncAw(); }   // MON.sk.lb "self"（敌人第 29 批）\n'
    '          if (!FG && sk.fs != null && MON.sk[sk.fs] && !actor.broken) {')

li = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 29 批')
