"""tv 219（2026-12-03）：差异清单第 93 批
丹恒•腾荒 E6（141406）“场上存在【同袍】时，使敌方全体受到的伤害提高20%”：以前 t start 进战就有。改成施放战技（指定【同袍】）时挂上、一直持续（d 0）。
（峥嵘后半 40% 和 E6 的 330% 附加伤害 XR 里已经有 zr / e6；E2 强化龙灵护盾 200% 还没做。）

用法：python3 tools/fix219.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 219
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1414]; e6 = [x for x in c['eid'] if x['r'] == 6][0]['eff']; v = [x for x in e6 if x.get('bk') == 'e6'][0]
assert v['t'] == 'start' and v['tg'] == 'enemies'
v['t'] = 'skill'; v['n'] = 'E6：场上存在【同袍】时敌方全体受到的伤害 +20%（施放战技指定同袍后）'
F.touch(1414)
log = """<li><b>2026-12-03（差异清单第 93 批）：tv 219（tools/fix219.py）</b>。丹恒•腾荒 6 魂“场上存在【同袍】时敌方全体受到的伤害 +20%”改成施放战技指定【同袍】之后才有（以前进战就有）。<b>对已有配置</b>：只影响伤害显示，第一次战技之前没有这 20%。</li>"""
record = """2026-12-03（差异清单第 93 批）：tv 219（tools/fix219.py）。丹恒•腾荒 E6 易伤 t skill。"""
F.finish('差异清单第 93 批（丹恒•腾荒 6 魂易伤）', log, record)
print('done tv', TV)
