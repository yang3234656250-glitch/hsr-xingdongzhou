"""tv 245（2026-12-03）：差异清单第 119 批
丹恒•腾荒 E2（141402）“强化【龙灵】行动时……本次提供的护盾量为原护盾量的200%”：以前没翻倍。
E2 加两条和天赋 / 峥嵘护盾一样的护盾（同组 dh，可叠加到上限），nc 1（有强化次数时）+ pri 1（排在消耗强化次数的追加攻击之前），等于这次护盾量 ×2。

用法：python3 tools/fix245.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 245
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '本次提供的护盾量为原护盾量的200%' in R['141402']['desc']
c = F.C[1414]
base = [e for e in c['eff'] if e['y'] == 'shield' and e['t'] == 'ally' and e['tg'] == 'allies'][0]
low = [e for e in c['eff'] if e['y'] == 'shield' and e['t'] == 'ally' and e['tg'] == 'lowsh'][0]
e2 = [x for x in c['eid'] if x['r'] == 2][0]
e2['eff'] += [dict(base, nc=1, pri=1, n='E2：强化【龙灵】行动时，天赋护盾量 ×2（再给一次同样的护盾，同组叠加）'),
              dict(low, nc=1, pri=1, n='E2：强化【龙灵】行动时，峥嵘的额外护盾量 ×2')]
F.touch(1414)
log = """<li><b>2026-12-03（差异清单第 119 批）：tv 245（tools/fix245.py）</b>。丹恒•腾荒 2 魂“强化【龙灵】行动时，本次提供的护盾量为原护盾量的 200%”：强化龙灵行动时天赋和峥嵘的护盾再各给一次（同组叠加，仍受战技护盾量 300% 上限）。<b>对已有配置</b>：2 魂以上丹恒•腾荒的护盾更厚（开了敌人伤害时影响掉血）。</li>"""
record = """2026-12-03（差异清单第 119 批）：tv 245（tools/fix245.py）。丹恒•腾荒 E2 护盾 ×2。"""
F.finish('差异清单第 119 批（丹恒•腾荒 2 魂护盾）', log, record)
print('done tv', TV)
