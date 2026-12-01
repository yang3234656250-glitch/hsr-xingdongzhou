"""敌人第 12 批（2026-11-30 晚，每日敌人任务，没改 tv：只加 MON 的新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy12.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>

新敌人 0 个：官方 ChallengeGroupConfig / ChallengeStoryGroupConfig / ChallengeBossGroupConfig / ChallengePeakGroupConfig
最新仍是 1037 / 2028 / 3023 / 11（都已在 STG）；MonsterConfig 仍是 2781 条，MON 没有的名字仍只有
灵魂、小队生命刺客、命运的大手 /（紧握），其余同名不同配置等用户定取名 / 做法。

C1. 兵戈扰攘的常胜军【斩断归乡之路】（官方 401401313，PhaseList [1]）和【死亡赐予光荣】（401401314，PhaseList [2]）
    原文都写“我方的战技点可以突破上限。”（两个阶段都有，所以不看阶段）；技能参数 / ExtraEffect【荣耀】都没写新的上限。
    新字段 MON.sk[].spx = 1（写在天赋上）。引擎：simulate 里 spxEn = 模板天赋带 spx 的敌人卡；spLim() = 其中有在场（!gone）的 → Infinity，否则 spMax。
    我方恢复战技点的地方（普攻 / ebSP 强普 +1、效果 sp、花火 rec 补回、敌人 bp / kbp）上限用 spLim()；
    “战技点上限 ≥N”（spGe）、开局战技点（spStart 不超过 spMax）、spmax 效果仍按原来的上限 spMax（上限本身没变，只是能超出）。
    溢出（spOvc / spOvf，远坂凛 / 花火记下溢出）：spLim 为 Infinity 时不会溢出。没放常胜军的配置 spLim() === spMax，和以前完全一样。

（2026-11-30 晚推不上仓库，2026-12-01 每日校对按项目文档「敌人任务-2026-11-30-敌人第12批-未推送补丁.md」转录合回。）
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 12 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D); T = M.T

SPX = {285: ('斩断归乡之路', 401401313), 286: ('死亡赐予光荣', 401401314)}
for i, (n, sid) in SPX.items():
    k = SK[i]; o = M.MS[sid]; od = M.desc(o)
    assert T(o['SkillName']) == n and od.endswith('我方的战技点可以突破上限。'), sid
    assert k['n'] == n and k['t'] == '天赋' and od.startswith(k['d'].rstrip('…')) and 'spx' not in k, (i, k)   # MON 的描述截到 110 字
    k['spx'] = 1
assert sorted({T(x['SkillName']) for x in M.MS.values() if '战技点可以突破上限' in M.desc(x)}) == sorted(n for n, _ in SPX.values()), '官方还有别的技能写了突破上限'
ow = [m['n'] for m in MON['m'] if set(SPX) & set(m.get('p', []))]
assert ow == ['兵戈扰攘的常胜军'], ow
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)


rep('    let spMax = Math.max(1, num(S.spMax, 5));\n',
    '    let spMax = Math.max(1, num(S.spMax, 5));\n'
    '    const spxEn = U.filter(z => z.kind === "enemy" && (m => !!m && (m.p || []).some(i => MON.sk[i] && MON.sk[i].spx))(z.mon ? MON.m.find(x => x.n === z.mon) : null));   // 天赋“我方的战技点可以突破上限”（兵戈扰攘的常胜军，敌人第 12 批）\n'
    '    const spLim = () => spxEn.length && spxEn.some(z => !z.gone) ? Infinity : spMax;   // 恢复战技点时的上限；spGe / 开局 / spmax 仍按 spMax\n')
rep('Math.min(Math.round(num(src.spRec)), Math.max(0, spMax - sp))', 'Math.min(Math.round(num(src.spRec)), Math.max(0, spLim() - sp))')
rep('eff.mode !== "to" && v > 0 && s0 + v > spMax) src.spRec = Math.min(Math.round(num(eff.spOvc)), Math.round(num(src.spRec) + s0 + v - spMax));',
    'eff.mode !== "to" && v > 0 && s0 + v > spLim()) src.spRec = Math.min(Math.round(num(eff.spOvc)), Math.round(num(src.spRec) + s0 + v - spMax));')
rep(': Math.min(spMax, Math.max(0, sp + v));', ': Math.min(spLim(), Math.max(0, sp + v));')
rep('eff.mode !== "rec" && v > 0 ? Math.round(s0 + v - spMax) : 0;', 'eff.mode !== "rec" && v > 0 && spLim() === spMax ? Math.round(s0 + v - spMax) : 0;')
rep('const s0 = sp; sp = Math.min(spMax, sp + 1);', 'const s0 = sp; sp = Math.min(spLim(), sp + 1);')
rep('sp = Math.min(spMax, Math.max(0, sp + num(k.kbp)));', 'sp = Math.min(spLim(), Math.max(0, sp + num(k.kbp)));')
rep('sp = Math.min(spMax, Math.max(0, sp + num(sk.bp)));', 'sp = Math.min(spLim(), Math.max(0, sp + num(sk.bp)));')
assert s.count('Math.min(spMax,') == 1   # 只剩开局战技点
# 进战日志
a = '      { const EN = U.filter(z => z.kind === "enemy" && !z.gone); if (EN.length) for (const en of EN) fireAll("eIn", en); else if (!U.some(z => z.kind === "enemy")) fireAll("eIn", null); }'
rep(a + '   // 敌方目标进入战斗时', a.replace('      { const EN', '      for (const z of spxEn) if (!z.gone) { const m = MON.m.find(x => x.n === z.mon), k = MON.sk[(m.p || []).find(i => MON.sk[i] && MON.sk[i].spx)]; addLog(`${z.name}【${k.n}】：我方的战技点可以突破上限（${spMax} 点），恢复时不再截掉`, false, "var(--enemy)"); break; }   // 敌人第 12 批\n      { const EN') + '   // 敌方目标进入战斗时')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok spx', [SK[i]['n'] for i in SPX])
