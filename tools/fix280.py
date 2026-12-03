"""tv 280（2026-12-03）：差异清单第 154 批
椒丘 E4（121804）“结界存在时，敌方目标的攻击力降低15%”：以前模板里没有。
tv 269 起有状态【椒丘结界】：E4 加一条开大时敌方全体攻击力 −15%（eatk），bk st:椒丘结界（结界结束时一起去掉）。

用法：python3 tools/fix280.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 280
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '结界存在时，敌方目标的攻击力降低15%' in R['121804']['desc']
E4 = F.eid(1218, 4)
E4['eff'].append({'y': 'dbuf', 't': 'ult', 'tg': 'enemies', 'm': 'eatk', 'v': 15, 'd': 0, 'bk': 'st:椒丘结界', 'n': 'E4：结界存在时敌方目标的攻击力降低 15%（跟着【椒丘结界】）'})
log = """<li><b>2026-12-03（差异清单第 154 批）：tv 280（tools/fix280.py）</b>。椒丘 4 魂“结界存在时，敌方目标的攻击力降低 15%”：开大展开结界时敌方全体攻击力 −15%，结界结束时去掉。<b>对已有配置</b>：开了敌人伤害时，4 魂椒丘结界期间我方掉血少 15%。</li>"""
record = """2026-12-03（差异清单第 154 批）：tv 280（tools/fix280.py）。椒丘 E4。"""
F.finish('差异清单第 154 批（椒丘 4 魂）', log, record)
print('done tv', TV)
