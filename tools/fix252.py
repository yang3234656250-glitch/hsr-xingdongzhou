"""tv 252（2026-12-03）：差异清单第 126 批
但战斗还未结束（23003）“当装备者施放战技后，使下一个行动的我方其他目标造成的伤害提高 30%～50%，持续 1 回合”：以前给所有队友。
新目标 nxt = 除自己外、行动序列上最先行动的我方单位（距离 / 速度最小；不算倒计时、离场、不上行动序列的忆灵；排着的额外回合不算）。

用法：python3 tools/fix252.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 252
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23003']
assert '使下一个行动的我方其他目标造成的伤害提高' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23003]['eff'] if x['y'] == 'dbuf'][0]
e['tg'] = 'nxt'; e['n'] = '光锥：施放战技后下一个行动的我方其他目标伤害提高，持续 1 回合（按施放时行动序列上最先行动的队友）'
F.rep('      if (target === "ehit") return hitEns();',
      '      if (target === "nxt") { let b = null, bt = Infinity; for (const u of U) { if (u === src || u.kind !== "ally" || u.gone || isCd(u) || isOut(u) || (u.sm && u.sm.noTurn) || !(spdOf(u) > 0)) continue; const tt = num(u.dist) / spdOf(u); if (tt < bt - 1e-9) { bt = tt; b = u; } } return b ? [b] : []; }   // 下一个行动的我方其他目标（但战斗还未结束，tv 252）\n      if (target === "ehit") return hitEns();')
log = """<li><b>2026-12-03（差异清单第 126 批）：tv 252（tools/fix252.py）</b>。光锥但战斗还未结束“施放战技后，下一个行动的我方其他目标伤害提高”：只给施放时行动序列上最先行动的那位队友（以前给所有队友）。新目标“下一个行动的我方其他目标”。<b>对已有配置</b>：装备这把光锥的队伍伤害变低（更接近游戏）。</li>"""
record = """2026-12-03（差异清单第 126 批）：tv 252（tools/fix252.py）。目标 nxt；但战斗还未结束。"""
F.finish('差异清单第 126 批（但战斗还未结束）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23003) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
