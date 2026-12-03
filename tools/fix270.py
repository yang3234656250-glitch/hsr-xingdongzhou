"""tv 270（2026-12-03）：差异清单第 144 批（存疑项核对）
镜流【强化版】E1“施放终结技或强化战技时，暴击伤害提高36%，持续1回合”：终结技那条写的 d 2。
引擎 expireAt：不在自己行动中获得的增益（终结技在回合外施放）会自动 +1，d 1 已经覆盖下一次行动；d 2 会多持续一个回合。改成 d 1。

用法：python3 tools/fix270.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 270
F = Fix(sys.argv[1], TV, sys.argv[2])
assert 'src.turns + dur + (src.acting ? 0 : 1)' in F.s
e = [x for x in F.eid(1212, 1)['eff'] if x['t'] == 'ult'][0]
assert e['d'] == 2
e['d'] = 1; e['n'] = '【强化版】E1：施放终结技时暴击伤害 +36%，持续 1 回合（回合外施放时到下一次行动结束）'
log = """<li><b>2026-12-03（差异清单第 144 批）：tv 270（tools/fix270.py）</b>。镜流（强化版）1 魂“施放终结技时暴击伤害 +36%，持续 1 回合”：以前写成 2 回合（回合外获得的增益引擎已经自动多算到下一次行动，2 回合会多持续一回合），改成 1 回合。<b>对已有配置</b>：1 魂镜流开大后第二个回合起暴伤少 36%。</li>"""
record = """2026-12-03（差异清单第 144 批）：tv 270（tools/fix270.py）。镜流 E1 终结技暴伤 d 2 → 1。"""
F.finish('差异清单第 144 批（镜流 1 魂）', log, record)
print('done tv', TV)
