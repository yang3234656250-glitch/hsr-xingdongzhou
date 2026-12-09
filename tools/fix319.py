"""tv 319（2026-12-09）：差异清单第 189 批
- 黄泉天赋“任意单位施放技能期间使敌方目标陷入负面效果，黄泉获得 1 点【残梦】”：以前是“队友行动 / 开大后”的通用近似（默认关）+ 千冶•刃三条特判；
  tv 299 有了触发 dbfAdd（我方对敌人施加负面效果后），现在统一用一条 t dbfAdd aw all（每个施加者每次技能结算 1 次），四条旧条目去掉。
  【集真赤】层数和终结技按层数的倍率仍按“一直有”（伤害）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 319
F = Fix(sys.argv[1], TV, sys.argv[2])
C = F.C[1308]; new = []; drop = 0; added = False
for e in C['eff']:
    if e['y'] == 'energy' and (e.get('au') or e.get('at') == 1507 or e.get('ns') == '无量忿怒'):
        drop += 1
        if not added:
            new.append({"y": "energy", "t": "dbfAdd", "aw": "all", "tg": "self", "v": 1, "m": "fixed", "n": "天赋：任意单位施放技能期间使敌方目标陷入负面效果时 +1 残梦（每个施加者每次技能结算 1 次）"}); added = True
        continue
    new.append(dict(e))
assert drop == 4, drop
F.rebuild(1308, new)
log = """<li><b>2026-12-09（差异清单第 189 批）：tv 319（tools/fix319.py）</b>。黄泉天赋“任意单位施放技能期间使敌人陷入负面效果时 +1 残梦”改成按实际施加负面效果判断（防御降低、易伤、持续伤害、给敌人挂状态、减速、弱点击破等，tv 299 的“施加负面效果后”触发），以前是“队友行动后”的通用近似（默认关）和千冶•刃的三条特判。<b>对已有配置</b>：黄泉队伍的开大次数会变（取决于队友施加负面效果的频率）。</li>"""
record = "2026-12-09（差异清单第 189 批）：tv 319（tools/fix319.py）。黄泉残梦按 dbfAdd。"
F.finish('差异清单第 189 批（黄泉残梦按施加负面）', log, record)
print('done', TV)
