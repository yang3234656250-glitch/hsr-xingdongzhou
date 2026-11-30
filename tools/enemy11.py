"""敌人第 11 批（2026-11-29 晚，每日敌人任务，没改 tv：只加 MON 的新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy11.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>

新敌人 0 个：官方 ChallengeGroupConfig / ChallengeStoryGroupConfig / ChallengeBossGroupConfig / ChallengePeakGroupConfig
最新仍是 1037 / 2028 / 3023 / 11（都已在 STG）；MonsterConfig 仍是 2781 条，按名字扫 MON 没有的仍只有
灵魂（3012033）、小队生命刺客（403202801）、命运的大手 /（紧握）（两组弱点看不出用哪组），其余同名不同配置等用户定取名 / 做法。

C1. 敌人的阶段（差异清单「二」“敌人的阶段 PhaseList 没模拟”的第一部分：出招表按阶段）：
    官方 MonsterSkillConfig 每个技能有 PhaseList（这个技能在第几阶段可用；空 = 不限）。
    新字段 MON.m[].ph = {"阶段数 N": [与 k 一一对应的 PhaseList]}：按名字 + 主动 / 被动技能名列表（和 MON 条目完全相同）找出官方 MonsterConfig 配置，
      按每个配置的最大阶段数 N 分组；同一 N 的配置 PhaseList 不完全一致的不写（存疑），所有技能都不限阶段的不写。
    引擎：开了“我方伤害扣敌人生命值”、敌人卡填了分阶段生命值（phs，N 条血；有【贪饕】血条的不算最后一条）、模板有 ph[N] 时，
      出招表只放当前阶段可用的招（官方 PhaseList 含当前阶段号，或空）；过滤后空了就用原来的整张表。转阶段（endBar，非贪饕）时新阶段从它的第一招开始（en.sqo = −turns）。
      4.7 归寂（phm 手写形态 / 掷骰子）的不动；没填 phs、没开扣血、模板没有 ph 的都和以前完全一样。
    天赋按阶段（纷争意志“每回合可以行动 4 次”只在第二阶段）、每回合行动 4 次都没做（等用户定“后 3 次算不算回合开始”）。
C2. 妨害招“使我方全体陷入××状态”按原文打全体（同 tv 149 的 sk.ha）：静享天赐安眠（MON.sk 566，官方 300304005 等，被打回能 15）、
    为你摆设筵席（601，300305002 等，10）、玄气噬身（629，202303005 等，15）：原文“大概率使我方全体陷入【异梦】/【荒宴醉】或【欢宴罪】/【噬命】状态”，
    以前标签“妨害”只打轮到的 1 人，现在 4 人都受击回能（状态本身是概率控制，没做）。
    被打回能为 0 的（愤怒指令、禁令、末日诅咒、殊死御侮皆临荣光）不算攻击还是算攻击原文看不出，没改（记进清单存疑）。
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 11 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D); T = M.T

# ---- C2 ----
HA = {566: ('静享天赐安眠', '大概率使我方全体陷入【异梦】状态。', 15), 601: ('为你摆设筵席', '大概率使我方全体陷入【荒宴醉】或【欢宴罪】状态。', 10),
      629: ('玄气噬身', '大概率使我方全体陷入【噬命】状态。', 15)}
for i, (n, d, sp) in HA.items():
    k = SK[i]; assert k['n'] == n and k['d'] == d and k['t'] == '妨害' and k['sp'] == sp and 'ha' not in k and 'ht' not in k, (i, k)
    assert any(T(x.get('SkillName')) == n and M.desc(x) == d and M.V(x, 'SPHitBase', 0) == sp for x in M.MS.values()), n
    k['ha'] = 1

# ---- C1 ----
def sig(mid):
    act, pas = [], []
    for sid in M.MC[mid].get('SkillList', []):
        sk = M.MS.get(sid)
        if not sk or not T(sk.get('SkillName')): continue
        typ, tag = T(sk.get('SkillTypeDesc')), T(sk.get('SkillTag'))
        (pas if (typ == '天赋' or tag == '天赋') else act).append((T(sk['SkillName']), sorted(sk.get('PhaseList') or [])))
    return act, pas
byname = {}
for mid in M.MC: byname.setdefault(M.name(mid), []).append(mid)
nph, skipped = 0, []
for m in MON['m']:
    assert 'ph' not in m
    kn = [SK[i]['n'] for i in m.get('k', [])]; pn = [SK[i]['n'] for i in m.get('p', [])]
    G = {}
    for mid in byname.get(m['n'], []):
        a, p = sig(mid)
        if [x[0] for x in a] != kn or [x[0] for x in p] != pn: continue
        mx = max([y for x in a + p for y in x[1]] or [1])
        if mx < 2: continue
        G.setdefault(mx, set()).add(json.dumps([x[1] for x in a]))
    ph = {}
    for mx, V in sorted(G.items()):
        if len(V) != 1: skipped.append((m['n'], mx, len(V))); continue
        L = json.loads(next(iter(V)))
        L = [[] if (not x or set(range(1, mx + 1)) <= set(x)) else [y for y in x if y <= mx] for x in L]   # 覆盖全部阶段的写成 []（不限）
        if any(L): ph[str(mx)] = L
    if ph: m['ph'] = ph; nph += 1
print('ph', nph, '个模板；同阶段数配置不一致没写：', skipped)
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# 公共函数：放在 STG 前面（顶层，渲染和模拟都用）
rep('\n  const STG = [', '\n'
    '  const monPhV = (u, nbars) => {   // MON.m[].ph：官方 PhaseList，分阶段生命值填了 N 条血时出招表只放当前阶段的招（敌人第 11 批 tools/enemy11.py）\n'
    '    const m = u && u.mon ? MON.m.find(x => x.n === u.mon) : null;\n'
    '    if (!m || !m.ph || (u.phm != null && String(u.phm) !== "") || (u.dice && /^万色返空主，归寂/.test(String(u.mon || "")))) return null;   // 4.7 归寂的手写形态不动\n'
    '    const nb = nbars - ((u.vor ?? !!u.dice) ? 1 : 0), P = m.ph[nb]; if (!P) return null;   // 【贪饕】血条不算一个阶段\n'
    '    const mp = {}; (m.k || []).forEach((k, n) => { if (P[n] && P[n].length) mp[k] = P[n]; }); return { nb, mp };\n'
    '  };\n'
    '  const STG = [', 1)
# 选招
rep('        const seq = Array.isArray(actor.seq) ? actor.seq.filter(k => MON.sk[k]) : [];\n',
    '        const seq0 = Array.isArray(actor.seq) ? actor.seq.filter(k => MON.sk[k]) : [], phV = !FG && eHpOn && Array.isArray(actor.phs) ? monPhV(actor, actor.phs.length) : null;\n'
    '        const seq = phV ? (q => q.length ? q : seq0)(seq0.filter(k => { const pl = phV.mp[k]; return !pl || pl.includes(Math.min(num(actor.ph), phV.nb - 1) + 1); })) : seq0;   // 按阶段（敌人第 11 批）\n')
# 转阶段：新阶段从第一招开始
rep('      if (!vr) techAgain(en);\n',
    '      if (!vr) techAgain(en);\n'
    '      const phV = !vr && Array.isArray(en.phs) ? monPhV(en, en.phs.length) : null; if (phV) en.sqo = -en.turns;   // 按阶段的出招表：新阶段从第一招开始（敌人第 11 批）\n')
a = '；上一阶段溢出的 ${Math.round(over)} 点伤害不继承；敌人身上的减益全部清除，共 ${nd} 项）`, false, "var(--enemy)");\n'
rep(a, a + '      if (phV) addLog(`${en.name} 第 ${en.ph + 1} 阶段：出招表换成这一阶段能用的招（官方 PhaseList），从第一招开始`, false, "var(--enemy)");   // 敌人第 11 批\n')
# 卡片：出招表的招标出阶段
a = '<div class="ult-list"><span class="hint">出招顺序（循环）：</span>${(u.seq || []).map((k, n) => MON.sk[k] ? `<span class="ult-chip" title="${esc(MON.sk[k].d)}">${n + 1}. ${esc(MON.sk[k].n)}<button'
rep(a, '${(V => V ? `<div class="hint">分阶段生命值 ${V.nb} 条：出招表按官方 PhaseList 只放当前阶段能用的招，转阶段后从新阶段的第一招开始（下面标了“第几阶段”的招）</div>` : "")(S.dg && S.dg.eHp ? monPhV(u, String(u.phs || "").split(/[,，\\s\\/]+/).map(Number).filter(x => x > 0).length) : null)}\n'
    '          ' + a.replace('${esc(MON.sk[k].n)}<button', '${esc(MON.sk[k].n)}${(V => V && V.mp[k] ? `<span class="hint">（第 ${V.mp[k].join("、")} 阶段）</span>` : "")(S.dg && S.dg.eHp ? monPhV(u, String(u.phs || "").split(/[,，\\s\\/]+/).map(Number).filter(x => x > 0).length) : null)}<button'))

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok ha', [SK[i]['n'] for i in HA])
