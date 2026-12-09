"""tv 328（2026-12-09）：差异清单第 196 批
- 绯英书中折花后半“……及本次终结技通过天赋造成的欢愉伤害倍率提高原倍率的 75%（第 2 档 150%）”：
  ultMarks.jhb 的那次终结技，XR 里天赋的终结技欢愉伤害两条（k ult / ult2）倍率 ×(1 + jhb)（riderDmg）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 328
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('''        if (r.vE) v = num(r.vE[Math.max(0, Math.min(r.vE.length - 1, dmgLv(o, "e") - 10))]);   // 按欢愉技等级（3 / 5 魂 +1）
''', '''        if (r.vE) v = num(r.vE[Math.max(0, Math.min(r.vE.length - 1, dmgLv(o, "e") - 10))]);   // 按欢愉技等级（3 / 5 魂 +1）
        if (rec && num(rec.jhb) > 0 && (r.k === "ult" || r.k === "ult2") && tidOf(o) === "1505") v *= 1 + num(rec.jhb);   // 绯英书中折花：本次终结技天赋欢愉伤害倍率也提高（tv 328）
''')
log = """<li><b>2026-12-09（差异清单第 196 批）：tv 328（tools/fix328.py）</b>。绯英书中折花后半：累计 480 点绝活共赏后的那次终结技，天赋造成的欢愉伤害（全体 24%、弹射 28%）倍率也提高原倍率的 75%（第 2 档 150%）。</li>"""
record = "2026-12-09（差异清单第 196 批）：tv 328（tools/fix328.py）。绯英书中折花天赋欢愉伤害 ×(1+jhb)。"
F.finish('差异清单第 196 批（绯英书中折花后半）', log, record)
print('done', TV)
