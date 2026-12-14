"""敌人第 25 批（2026-12-13 晚，每日敌人任务，没改 tv：只改 MON 数据和伤害显示，没有新存档字段，不用迁移）。
用法：python3 -I tools/enemy25.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig）
（2026-12-14 每日校对按项目文档「敌人任务-2026-12-13-敌人第25批-未推送补丁」转录进仓库；仓库里的 index.html 已经包含这批改动，不要再跑。）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条；
   全部 MonsterConfig 的名字和全部 SummonIDList 里的名字，MON 没有的仍只有 灵魂、命运的大手 /（紧握）（等用户定）：没有新敌人。
B. 敌人召唤补一批（第 24 批的 smn 只收“原文名字 = MON 模板名”的）：原文写的是简称、官方召唤列表 SummonIDList 里
   只有一个 MON 模板名包含这个简称的，按官方召唤列表认定召唤的是它（12 个技能、10 个模板）：
     布洛妮娅（幻象）增援协同、杰帕德（幻象）（与布洛妮娅）围攻打援「召唤【银鬃炮手】」→ 银鬃炮手（幻象）（召唤列表只有它）；
     芒寒色正的银骑士 枪之召唤 / 盾之召唤 / 授勋云集「召唤4个【枪尖】/【盾】/【授勋】的雕塑」、银枝（完整）骑士团「召唤4个【枪尖】」→「枪尖」/「盾」/「授勋」；
     惊梦剧团的甜猿泰山 /（投影）/（错误）、群演一号 / 二号 苏乐达派对、「身陷樊笼的往昔」（错误）呼号如野狗「召唤2只【气泡锂犬】」→ 惊梦剧团的气泡锂犬。
   没收的（记进清单）：「身陷樊笼的往昔」（完整）（官方召唤列表是空的）、「灰背鲸」爆裂指令（原文【自动机兵•蜘蛛】，召唤列表却是「遥控支援系统•轻骑兵」）、
   「药王秘传」炼形者（错误）交感（原文没写个数）、泰坦眷属 / 黑潮造物 / 繁花之抄（幻象）（MON 里没有这个名字，召唤列表里也没有包含它的）。
C. 多目标伤害按每个敌人自己的抗性 / 弱点（清单「二」敌人抗性 ③）：dmgCalc 的 gOf 以前对主目标以外的敌人也用主目标的抗性 res
   （主目标弱点 → 0，否则官方抗性 / 伤害设置抗性），现在每个敌人按自己的当前弱点（eAll.w）和官方抗性（rsAt），判法和主目标那条完全一样；
   勾了伤害设置「命中弱点」仍全部按 0，银狼LV.999 6 魂那条不变。只影响伤害数字（开了“我方伤害扣敌人生命值”时扣血跟着变）。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 25 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
assert len(MON['m']) == 505 and len(MON['sk']) == 1438, (len(MON['m']), len(MON['sk']))
M = Mon(D); L = M.L

# ---- A：没有新一期深渊、没有新敌人 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f
names = {m['n'] for m in MON['m']}
miss = {M.name(x) for x in M.MC} | {M.name(x) for mc in M.MC.values() for x in (mc.get('SummonIDList') or []) if x in M.MC}
assert miss - names == {'', '灵魂', '命运的大手', '命运的大手（紧握）'}, miss - names

# ---- B：召唤（简称按官方召唤列表认定） ----
byname = collections.defaultdict(list)
for mid in M.MC: byname[M.name(mid)].append(mid)
cfgs = lambda m: byname.get(m['n']) or byname.get(re.sub(r'（[^（）]*）$', '', m['n'])) or []
SUMRE = re.compile(r'召唤(?![的物])')
src = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'enemy24.py'), encoding='utf-8').read()
exec(src[src.index('def parse(d):'):src.index('nT = nS = 0')])   # 和第 24 批完全相同的原文解析

got = {}
for m in MON['m']:
    C = cfgs(m)
    SL = {M.name(x) for mid in C for x in (M.MC[mid].get('SummonIDList') or []) if x in M.MC}
    for i in m.get('k', []):
        if str(i) in (m.get('smn') or {}): continue
        e = MON['sk'][i]
        Ds = {M.desc(M.MS[sid]) for mid in C for sid in M.MC[mid].get('SkillList', []) if sid in M.MS and M.T(M.MS[sid].get('SkillName')) == e['n']}
        Ds = {d for d in Ds if SUMRE.search(d)}
        if not Ds: continue
        R = [parse(d) for d in Ds]
        if any(r is None for r in R) or len({json.dumps(r) for r in R}) != 1: continue
        out = []
        for n, c in R[0]:
            if n in names and n in SL: out.append([n, c]); continue
            al = [k for k in SL if k in names and k != n and n in k]
            if len(al) != 1 or n.startswith('药王'): out = None; break
            out.append([al[0], c])
        if out: m.setdefault('smn', {})[str(i)] = out; got[(m['n'], i)] = out
exp = {('布洛妮娅（幻象）', 371): [['银鬃炮手（幻象）', 1]], ('杰帕德（幻象）（与布洛妮娅）', 1403): [['银鬃炮手（幻象）', 1]],
       ('芒寒色正的银骑士', 513): [['「枪尖」', 4]], ('芒寒色正的银骑士', 514): [['「盾」', 4]], ('芒寒色正的银骑士', 515): [['「授勋」', 4]],
       ('银枝（完整）', 548): [['「枪尖」', 4]], ('「身陷樊笼的往昔」（错误）', 599): [['惊梦剧团的气泡锂犬', 2]]}
for n in ('惊梦剧团的甜猿泰山', '惊梦剧团的甜猿泰山（投影）', '惊梦剧团的甜猿泰山（错误）', '群演一号', '群演二号'): exp[(n, 731)] = [['惊梦剧团的气泡锂犬', 2]]
assert got == exp, got
assert sum(1 for m in MON['m'] if m.get('smn')) == 70 and sum(len(m['smn']) for m in MON['m'] if m.get('smn')) == 91
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)


# ---- C：多目标伤害按每个敌人自己的抗性 / 弱点 ----
rep('        const rI = swE >= 6 && EA.w0 ? res6(EA.w0[id] != null ? (ELo && EA.w0[id].includes(ELo) ? 0 : num(cfg.res)) : (cfg.weak ? 0 : num(cfg.res))) : res;   // 银狼LV.999 E6：每个敌人按自己本来的弱点\n',
    '        const wI = EA.w ? EA.w[id] : null;   // 这个敌人当前的弱点（敌人第 25 批：以前其他敌人也按主目标的抗性）\n'
    '        const rI = swE >= 6 ? (!EA.w0 ? res : res6(EA.w0[id] != null ? (ELo && EA.w0[id].includes(ELo) ? 0 : num(cfg.res)) : (cfg.weak ? 0 : num(cfg.res))))   // 银狼LV.999 E6：每个敌人按自己本来的弱点（没有 w0 时同主目标，和以前一样）\n'
    '          : cfg.weak ? 0 : (wI != null && !!ELo && wI.includes(ELo)) ? (rsAt(EA, id, ELo, true) ?? 0) : (rsAt(EA, id, ELo, false) ?? num(cfg.res));   // 每个敌人按自己的弱点和官方抗性，判法同主目标的 res\n')

# 更新日志
li = open(LOGF, encoding='utf-8').read().strip()
rep('          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n',
    '          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n' + li + '\n')

out = s.replace('\n', '\r\n') if crlf else s
open(P, 'w', encoding='utf-8', newline='').write(out)
print('ok', len(got))
