"""tv 311（2026-12-09）：差异清单第 181 批
- 白厄变身（卡厄斯兰那【时墟铁墓】）期间离场的队友身上排着的额外回合：以前照样在境界里执行；现在跳过离场（domP）的，等他们回场后再执行（排队顺序不变）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 311
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('      if (pendingX.length) {\n        const q = pendingX.shift(), u = byId[q.uid];\n',
      '      const xI = pendingX.findIndex(q => !(byId[q.uid] && byId[q.uid].domP));   // 离场（白厄境界里）的队友的额外回合等回场后再执行（tv 311）\n'
      '      if (xI >= 0) {\n        const q = pendingX.splice(xI, 1)[0], u = byId[q.uid];\n')
log = """<li><b>2026-12-09（差异清单第 181 批）：tv 311（tools/fix311.py）</b>。白厄变身期间离场的队友，身上排着的额外回合等他们回场后再执行（以前在境界里照样执行）。<b>对已有配置</b>：只影响白厄变身时有队友排着额外回合的方案。</li>"""
record = "2026-12-09（差异清单第 181 批）：tv 311（tools/fix311.py）。domP 的额外回合延后到回场。"
F.finish('差异清单第 181 批（白厄境界里的额外回合）', log, record)
print('done', TV)
