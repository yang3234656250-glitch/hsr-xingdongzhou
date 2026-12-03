"""tv 271（2026-12-03）：差异清单第 145 批
偏偏希望无价（23028）“当装备者在战斗中暴击伤害大于120%时，每超过20%，追加攻击造成的伤害提高12%～20%，该效果可叠加4层”：以前按 4 层写一条默认关。
改成按装备者战斗中的暴伤自动算层数：ss cd + sbt（卡片暴伤 + 战斗中不限类型的暴伤增益）+ dy（出手时重算）+ stp 20 分档；
数值 = floor(暴伤 / 20) × 20 × 每层 / 20 − 120 × 每层 / 20，上限 4 层，默认开。

用法：python3 tools/fix271.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 271
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23028']
P = R['params']; assert all(p[1] == 1.2 and p[2] == 0.2 and p[4] == 4 for p in P)
per = [round(p[3] * 100, 4) for p in P]
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23028]['eff'] if x.get('bk') == 'lc3'][0]
e.pop('off', None)
e.update({'v': [round(x * 5, 4) for x in per], 'ss': 'cd', 'sbt': 1, 'dy': 1, 'stp': 20, 'hf': [round(-120 * x / 20, 4) for x in per], 'cap': [round(4 * x, 4) for x in per],
          'n': '光锥：战斗中暴伤超过 120% 时每 20% 追加攻击伤害提高，最多 4 层（按出手时卡片暴伤 + 战斗中的暴伤增益自动算）'})
log = """<li><b>2026-12-03（差异清单第 145 批）：tv 271（tools/fix271.py）</b>。光锥偏偏希望无价“暴伤大于 120% 时每超过 20%，追加攻击伤害提高 12%～20%，最多 4 层”：按出手时的暴伤（卡片 + 战斗中的暴伤增益）自动算层数，默认开（以前按 4 层写、默认关）。<b>对已有配置</b>：装备这把光锥的追加攻击伤害变化（暴伤不到 200% 时比满层低）。</li>"""
record = """2026-12-03（差异清单第 145 批）：tv 271（tools/fix271.py）。偏偏希望无价按暴伤分档。"""
F.finish('差异清单第 145 批（偏偏希望无价）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23028) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV, per)
