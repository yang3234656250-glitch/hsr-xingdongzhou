"""tv 203（2026-12-03）：差异清单第 77 批
流萤强化战技【火萤Ⅳ型-死星过载】（131009）“对该目标造成（#5 × 击破特攻 + #1%）攻击力的火属性伤害，相邻目标（#6 × 击破特攻 + #2%），最多计算 #7 = 360% 击破特攻”：
以前 DMG s2 只有 #1（200%），击破特攻部分没算，DMGX.adj 的 s2 取成了 #6（0.1）。
① DMGX.adj 1310 s2 改成 #2（= #1 / 2，lv10 100%）；② dmgCalc 里流萤 s2（没手填倍率时）主目标倍率 + 0.2 × 击破特攻、相邻 + 0.1 × 击破特攻，
击破特攻 = 卡片 be + 这次行动快照里的击破特攻增益，最多 360%。

用法：python3 tools/fix203.py index.html <官方 json 目录>
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 203
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
P = S['131009']['params']; assert S['131009']['name'] == '火萤Ⅳ型-死星过载' and all(p[4] == 0.2 and p[5] == 0.1 and p[6] == 3.6 for p in P)
old = '"1310":{"s2":[' + ','.join(['0.1'] * 15) + ']}'
new = '"1310":{"s2":[' + ','.join(json.dumps(round(p[1], 4)) for p in P) + ']}'
assert F.s.count(old) == 1, F.s.count(old)
F.s = F.s.replace(old, new)
F.rep('    { const ml = e.dot || e.brk || !(num(e.v) > 0) ? 0 : D("mlt"); if (ml) e = Object.assign({}, e, { v: num(e.v) + ml / 100 }); }',
      '    { const ml = e.dot || e.brk || !(num(e.v) > 0) ? 0 : D("mlt"); if (ml) e = Object.assign({}, e, { v: num(e.v) + ml / 100 }); }\n'
      '    if (tidOf(u) === "1310" && e.key === "s2" && !e.dot && !e.brk && e.n !== "手动填写") { const be = Math.min(360, Math.max(0, num(u.be) + D("be"))) / 100; e = Object.assign({}, e, { v: num(e.v) + 0.2 * be, adj: num(e.adj) > 0 ? num(e.adj) + 0.1 * be : e.adj }); }   // 流萤死星过载：+0.2 / 0.1 × 击破特攻（最多 360%，tv 203）')
log = """<li><b>2026-12-03（差异清单第 77 批）：tv 203（tools/fix203.py）</b>。流萤强化战技【死星过载】伤害按官方：主目标（0.2 × 击破特攻 + 200%）攻击力、相邻（0.1 × 击破特攻 + 100%）攻击力，最多计算 360% 击破特攻（卡片击破特攻 + 当时的击破特攻增益）。以前主目标只有 200%、相邻只有 10%。<b>对已有配置</b>：只影响伤害显示；击破特攻高的流萤强化战技伤害明显变高。</li>"""
record = """2026-12-03（差异清单第 77 批）：tv 203（tools/fix203.py）。流萤 s2 + 击破特攻系数，DMGX.adj s2 = #2。"""
F.finish('差异清单第 77 批（流萤死星过载）', log, record)
print('done tv', TV)
