"""tv 318（2026-12-09）：差异清单第 188 批
- 大黑塔普通战技 / 强化战技“对命中过的目标及其相邻目标再造成伤害，重复 2 次”在 4～5 个敌人时扩到再外一圈：第 4、5 个敌人各受 1 次 #1（强化战技再加对全体的 #3），
  = 每人 2 × 相邻倍率 − 主目标倍率（普通战技 35%、强化战技 40% + 20%，按技能等级）。dmgCalc 1401 的 s / s2 加外圈；削韧没加（外圈的削韧官方没有单独的值）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 318
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('    if (tidOf(u) === "1401" && rec) {   // 大黑塔：强化战技按【解读】层数、终结技按【谜底】提高倍率\n',
      '    if (tidOf(u) === "1401" && (e.key === "s" || e.key === "s2")) { const nO = Math.max(0, Math.min(2, N - 3)); if (nO) mult += Math.max(0, 2 * num(e.adj) - num(e.v)) * nO; }   // 大黑塔战技“重复 2 次”外圈：第 4、5 个敌人（tv 318）\n'
      '    if (tidOf(u) === "1401" && rec) {   // 大黑塔：强化战技按【解读】层数、终结技按【谜底】提高倍率\n')
log = """<li><b>2026-12-09（差异清单第 188 批）：tv 318（tools/fix318.py）</b>。大黑塔普通战技 / 强化战技在 4～5 个敌人时，外圈第 4、5 个敌人也受到伤害（普通战技 1 次 #1，强化战技 #1 + 对全体的 #3）。削韧没加。只影响伤害，只在放了 4 个以上敌人时变。</li>"""
record = "2026-12-09（差异清单第 188 批）：tv 318（tools/fix318.py）。大黑塔战技外圈伤害。"
F.finish('差异清单第 188 批（大黑塔外圈）', log, record)
print('done', TV)
