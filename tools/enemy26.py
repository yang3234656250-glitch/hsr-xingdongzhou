"""敌人第 26 批（2026-12-14 晚，每日敌人任务，没改 tv：只改 MON 数据和模拟里敌人出招，新字段“没有就是旧行为”，没有存档字段，不用迁移）。
用法：python3 -I tools/enemy26.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条；
   全部怪物名和全部 SummonIDList 的名字，MON 没有的仍只有 灵魂、命运的大手 /（紧握）（等用户定）：没有新敌人。
B1. 芒寒色正的银骑士【枪之召唤】（官方 5 个配置原文一致）“召唤4个【枪尖】的雕塑。如果场上已经存在4个【枪尖】的雕塑，则会施放【枪之横扫】。”
   新字段 MON.sk[].alt = [改放的技能下标, 模板名, 个数]：轮到这招时场上（不论是不是“等召唤才登场”的卡）在场的这种敌人卡 ≥ 个数，
   就改放那一招（按那一招的标签打人、回能、倍率；出招表照常往下）。场上不到 4 个时和以前一样（召唤）。
B2. 银枝（完整）【骑士团】（官方 23 个“银枝”配置里这招原文一致）“召唤4个【枪尖】。如果场上已经有雕塑，回复其全部生命值。”
   新字段 MON.sk[].hsm = [雕塑的模板名…]（「枪尖」「盾」「授勋」，见同一个敌人的【枪与盾】“随机召唤【枪尖】、【盾】、【授勋】的雕塑”）：
   施放时场上在场的这些敌人卡生命值回满（只有开了“我方伤害扣敌人生命值”、敌人有生命值时才有变化），再照常召唤。
（推不上仓库，2026-12-14 白天按项目文档转录合回。）
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 26 批' not in s, '已经跑过'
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


def offdesc(nm, skn):
    """这个名字的全部官方配置里，这个技能名的原文集合"""
    out = set()
    for mid in M.MC:
        if M.name(mid) != nm: continue
        for sid in M.MC[mid].get('SkillList', []):
            sk = M.MS.get(sid)
            if sk and M.T(sk.get('SkillName')) == skn: out.add(M.desc(sk))
    return out


def mon(n): return next(m for m in MON['m'] if m['n'] == n)


def ski(m, n):
    L_ = [i for i in m['k'] if MON['sk'][i]['n'] == n]; assert len(L_) == 1, (m['n'], n, L_); return L_[0]


# ---- B1：枪之召唤 → 场上已有 4 个【枪尖】时改放【枪之横扫】 ----
D1 = '召唤4个【枪尖】的雕塑。如果场上已经存在4个【枪尖】的雕塑，则会施放【枪之横扫】。'
assert offdesc('芒寒色正的银骑士', '枪之召唤') == {D1}
assert offdesc('芒寒色正的银骑士', '枪之横扫') == {'释放【枪尖】的雕塑中的力量，对我方全体造成物理属性伤害。'}
yq = mon('芒寒色正的银骑士'); a, b = ski(yq, '枪之召唤'), ski(yq, '枪之横扫')
assert MON['sk'][a]['d'] == D1 and yq['smn'][str(a)] == [['「枪尖」', 4]] and '「枪尖」' in names
assert [m['n'] for m in MON['m'] if a in m.get('k', []) + m.get('p', [])] == ['芒寒色正的银骑士']   # 这个技能条目只有它用
MON['sk'][a]['alt'] = [b, '「枪尖」', 4]

# ---- B2：骑士团 → 场上已有的雕塑回满生命值 ----
D2 = '召唤4个【枪尖】。如果场上已经有雕塑，回复其全部生命值。'
assert offdesc('银枝', '骑士团') == {D2}
yz = mon('银枝（完整）'); c = ski(yz, '骑士团')
assert MON['sk'][c]['d'] == D2 and [m['n'] for m in MON['m'] if c in m.get('k', []) + m.get('p', [])] == ['银枝（完整）']
assert MON['sk'][ski(yz, '枪与盾')]['d'] == '随机召唤【枪尖】、【盾】、【授勋】的雕塑。'
for n in ('「枪尖」', '「盾」', '「授勋」'): assert n in names
MON['sk'][c]['hsm'] = ['「枪尖」', '「盾」', '「授勋」']

s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)


# 出招：alt
rep('          const skI = ovK != null && MON.sk[+ovK] ? +ovK : skN, sk = MON.sk[skI];\n',
    '          const skI0 = ovK != null && MON.sk[+ovK] ? +ovK : skN, alt = !FG && MON.sk[skI0] && MON.sk[skI0].alt, altOk = !!alt && !!MON.sk[alt[0]] && U.filter(z => z.kind === "enemy" && !z.gone && z.mon === alt[1]).length >= num(alt[2]);   // MON.sk.alt：场上已有 N 个【X】时改放另一招（芒寒色正的银骑士 枪之召唤 → 枪之横扫；敌人第 26 批）\n'
    '          const skI = altOk ? alt[0] : skI0, sk = MON.sk[skI];\n'
    '          if (altOk) addLog(`${actor.name}【${MON.sk[skI0].n}】：场上已经存在 ${num(alt[2])} 个【${alt[1]}】，改为施放【${sk.n}】`, false, "var(--enemy)");\n')
# 召唤：hsm（回满已在场的雕塑）
rep('    const smnDo = (actor, skI, sk) => {   // MON.m.smn：施放召唤类技能，让勾了 smw 的同名敌人卡登场（每种最多 N 张，按卡片顺序）\n',
    '    const smnDo = (actor, skI, sk) => {   // MON.m.smn：施放召唤类技能，让勾了 smw 的同名敌人卡登场（每种最多 N 张，按卡片顺序）\n'
    '      if (Array.isArray(sk.hsm) && eHpOn) { const hz = U.filter(z => z.kind === "enemy" && z !== actor && !z.gone && sk.hsm.includes(z.mon) && num(z.ehx) > 0 && num(z.ehc) < num(z.ehx)); for (const z of hz) z.ehc = z.ehx; if (hz.length) addLog(`${actor.name}【${sk.n}】：场上已有的雕塑回复全部生命值（${hz.map(z => z.name + " " + Math.round(z.ehx)).join("、")}）`, false, "var(--enemy)"); }   // MON.sk.hsm：骑士团“如果场上已经有雕塑，回复其全部生命值”（敌人第 26 批）\n')

# 更新日志
li = open(LOGF, encoding='utf-8').read().strip()
rep('          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n',
    '          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n' + li + '\n')

out = s.replace('\n', '\r\n') if crlf else s
open(P, 'w', encoding='utf-8', newline='').write(out)
print('ok', a, b, c)
