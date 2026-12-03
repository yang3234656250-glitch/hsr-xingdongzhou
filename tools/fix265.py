"""tv 265（2026-12-03）：差异清单第 139 批
素裳 E2（120602）“触发【剑势】后，素裳受到的伤害降低20%，持续1回合”：以前没做。
剑势是概率触发（33%，按规则默认关）；主目标处于弱点击破状态时必定触发 → 加一条 E2：施放战技后若主目标弱点击破（ebr）受到的伤害 −20%，持续 1 回合，默认开；
另一条不看击破（按每次都触发剑势）默认关。

用法：python3 tools/fix265.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 265
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['120602']['desc'] == '触发【剑势】后，素裳受到的伤害降低20%，持续1回合。'
E2 = F.eid(1206, 2)
E2['eff'] += [{'y': 'dbuf', 't': 'ally', 'aw': 'self', 'aa': 'skill', 'ebr': 1, 'tg': 'self', 'm': 'dr', 'v': 20, 'd': 1, 'bk': 'e2', 'n': 'E2：对弱点击破的目标施放战技（必定触发【剑势】）后受到的伤害 −20%，持续 1 回合'},
              {'y': 'dbuf', 't': 'ally', 'aw': 'self', 'aa': 'skill', 'tg': 'self', 'm': 'dr', 'v': 20, 'd': 1, 'bk': 'e2', 'off': 1, 'n': 'E2：施放战技触发【剑势】后受到的伤害 −20%，持续 1 回合（剑势 33% 概率，按每次都触发；想这样算再启用）'}]
log = """<li><b>2026-12-03（差异清单第 139 批）：tv 265（tools/fix265.py）</b>。素裳 2 魂“触发【剑势】后受到的伤害降低 20%，持续 1 回合”：对弱点击破的目标施放战技（剑势必定触发）后默认生效；按概率每次都触发的那条默认关。<b>对已有配置</b>：2 魂素裳开了敌人伤害时掉血略少。</li>"""
record = """2026-12-03（差异清单第 139 批）：tv 265（tools/fix265.py）。素裳 E2。"""
F.finish('差异清单第 139 批（素裳 2 魂）', log, record)
print('done tv', TV)
