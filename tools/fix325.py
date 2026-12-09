"""tv 325（2026-12-09）：差异清单补漏
- 官方阿哈说明“战斗开始时及阿哈时刻结束时，使「欢愉」命途角色获得【好活当赏】状态”：伤害层 bangGrants 早就按进战 +20 算，
  但模拟里绯英天赋“获得【好活当赏】时同步获得等值能量”和行迹瞰众乐只在阿哈时刻结束时同步，进战那 20 点漏了 → 进战时 bangSync(20)：绯英 +20 能量，排在她前面的欢愉队友各再 +10（2 魂 15）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 325
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('      for (const z of U) bgAdd(z, 20);   // 进战 +20 好活当赏（tv 323）\n',
      '      for (const z of U) bgAdd(z, 20);   // 进战 +20 好活当赏（tv 323）\n      bangSync(20);   // 进战的 20 点好活当赏：绯英天赋 / 瞰众乐同步能量（tv 325）\n')
log = """<li><b>2026-12-09（差异清单补漏）：tv 325（tools/fix325.py）</b>。官方“战斗开始时及阿哈时刻结束时，「欢愉」命途角色获得【好活当赏】”：进战的 20 点好活当赏伤害里一直算着，但绯英的能量漏了——现在进战时绯英天赋同步 +20 能量，行迹瞰众乐再按排在她前面的欢愉队友各 +10（2 魂 15）。<b>对已有配置</b>：有绯英的队伍开大会提前。</li>"""
record = "2026-12-09（差异清单补漏）：tv 325（tools/fix325.py）。进战 bangSync(20)。"
F.finish('差异清单补漏（绯英进战好活当赏能量）', log, record)
print('done', TV)
