"""tv 246（2026-12-03）：差异清单第 120 批
昔涟献予「大地」之诗（1141525）对丹恒•腾荒施放时“……提供的护盾量为原护盾量的150%”：以前没做。
丹恒•腾荒卡上：t tgd evtp 1415 给自己状态【大地之诗护盾】；【龙灵】行动时有这个状态就再给半份天赋 / 峥嵘护盾（同组叠加 = 原护盾量 150%），然后移除状态。
和 E2 的 200% 同时生效时按各自多出的部分相加（官方没写怎么合并）。

用法：python3 tools/fix246.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 246
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '提供的护盾量为原护盾量的#5[i]%' in S['1141525']['desc'] and S['1141525']['params'][0][4] == 1.5
c = F.C[1414]; L = c['eff']
base = [e for e in L if e['y'] == 'shield' and e['t'] == 'ally' and e['tg'] == 'allies' and 'nc' not in e][0]
low = [e for e in L if e['y'] == 'shield' and e['t'] == 'ally' and e['tg'] == 'lowsh' and 'nc' not in e][0]
SN = '大地之诗护盾'
N0 = '昔涟献予「大地」之诗：对丹恒•腾荒施放时，【龙灵】下一次行动提供的护盾量为原护盾量的 150%（记下状态）'
N1 = '昔涟献予「大地」之诗：【龙灵】这次行动的天赋护盾再给半份（= 150%）'
N2 = '昔涟献予「大地」之诗：峥嵘的额外护盾再给半份（= 150%）'
N3 = '昔涟献予「大地」之诗：【龙灵】行动后移除护盾 150% 状态'
hb = dict(base, v=base['v'] / 2, hf=base['hf'] / 2, lv=[base['lv'][0], base['lv'][1] / 2],
          lx={'flat': [x / 2 for x in base['lx']['flat']]}, ns=SN, n=N1)
hl = dict(low, v=low['v'] / 2, hf=low['hf'] / 2, ns=SN, n=N2)
L += [{'y': 'state', 't': 'tgd', 'evtp': 1415, 'tg': 'self', 'sn': SN, 'v': 1, 'd': 0, 'n': N0},
      hb, hl,
      {'y': 'state', 't': 'ally', 'aw': 'sm', 'tg': 'self', 'sn': SN, 'v': 0, 'd': 0, 'ns': SN, 'n': N3}]
F.touch(1414); F.FIX['1414']['add'] += [N0, N1, N2, N3]
log = """<li><b>2026-12-03（差异清单第 120 批）：tv 246（tools/fix246.py）</b>。昔涟献予「大地」之诗对丹恒•腾荒施放时“龙灵下一次行动提供的护盾量为原护盾量的 150%”：昔涟开大目标是丹恒•腾荒时，龙灵下一次行动的天赋 / 峥嵘护盾多给半份（同组叠加，仍受上限；和 2 魂的 200% 同时生效时多出的部分相加，官方没写怎么合并）。<b>对已有配置</b>：昔涟开大目标是丹恒•腾荒的配置护盾更厚。</li>"""
record = """2026-12-03（差异清单第 120 批）：tv 246（tools/fix246.py）。昔涟大地之诗护盾 150%。"""
F.finish('差异清单第 120 批（昔涟大地之诗护盾）', log, record)
print('done tv', TV)
