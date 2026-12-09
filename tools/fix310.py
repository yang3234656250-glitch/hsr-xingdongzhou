"""tv 310（2026-12-09）：差异清单第 180 批
- 白厄天赋（卡厄斯兰那）“变身时……若此时处于我方目标的回合，则使该目标的所有增益效果延长 1 回合并结束本回合”：
  模拟里 inTurnU = 正在“回合中”开大（开大时机 uid#回合#in）的那个我方角色；召唤带 dom 的忆灵（卡厄斯兰那）登场时，
  对 inTurnU 调 extSelf（增益 +1 回合）并记 domEnd，这个回合不再行动（rec.act = null，行动顺序标“回合被结束”）。
  行动后开大（默认时机）不在任何人的回合里，不受影响。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 310
F = Fix(sys.argv[1], TV, sys.argv[2])
F.C[1408]['notes'] = F.C[1408]['notes'] + ['天赋：在某个我方角色“回合中”开大变身时（开大时机选“××回合中”），该角色的增益延长 1 回合，这个回合结束、不再行动；行动后开大不受影响']
F.rep('    let fuaDepth = 0, curActor = null, fuaT = -1, fuaN = 0;', '    let fuaDepth = 0, curActor = null, fuaT = -1, fuaN = 0, inTurnU = null;   // inTurnU：正在“回合中”开大的我方角色（白厄变身结束本回合，tv 310）')
F.rep('        if (sd.dom) for (const z of U) if (z.kind === "ally" && z !== u && z !== o && !z.paused) { z.paused = true; z.domP = u.id; }',
      '        if (!was && sd.dom && inTurnU && inTurnU.kind === "ally" && !inTurnU.sm && !inTurnU.domEnd) { const n0 = extSelf(inTurnU); inTurnU.domEnd = true; addLog(`${u.name} 变身：正处于 ${inTurnU.name} 的回合，${inTurnU.name} 的增益延长 1 回合（${n0} 个）并结束本回合`, false, color, inTurnU.id); }   // 白厄天赋（tv 310）\n'
      '        if (sd.dom) for (const z of U) if (z.kind === "ally" && z !== u && z !== o && !z.paused) { z.paused = true; z.domP = u.id; }')
F.rep('      if (!FG) ultChecks(actor.id, actor.turns, "in");\n',
      '      if (!FG) { inTurnU = actor; try { ultChecks(actor.id, actor.turns, "in"); } finally { inTurnU = null; } }\n')
F.rep('      if (FG) rec.face = FG.n;\n',
      '      if (actor.domEnd) { actor.domEnd = false; rec.act = null; rec.domEnd = true; }   // 白厄变身结束了这个回合（tv 310）\n      if (FG) rec.face = FG.n;\n')
log = """<li><b>2026-12-09（差异清单第 180 批）：tv 310（tools/fix310.py）</b>。白厄天赋：在某个我方角色“回合中”开大变身（开大时机选“××回合中”）时，该角色的增益延长 1 回合，这个回合结束、不再行动（原文“若此时处于我方目标的回合，则使该目标的所有增益效果延长1回合并结束本回合”）。行动后开大（默认）不受影响。<b>对已有配置</b>：只有把白厄开大放在别人“回合中”的方案会变。</li>"""
record = "2026-12-09（差异清单第 180 批）：tv 310（tools/fix310.py）。白厄变身结束当前回合（inTurnU / domEnd）。"
F.finish('差异清单第 180 批（白厄变身结束本回合）', log, record)
print('done', TV)
