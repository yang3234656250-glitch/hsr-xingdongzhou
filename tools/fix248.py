"""tv 248（2026-12-03）：差异清单第 122 批
海洋为何而歌（23047）【魂迷】“每有1个装备者施加的负面效果，受到的持续伤害提高 5%～10%，该效果最多叠加 6 层”：以前没做。
光锥加一条敌方全体受到的持续伤害提高（sc d），条件 ec {dk: own（目标身上有装备者挂的持续伤害 = 按处于【魂迷】）, dbn 6（按目标身上负面效果个数，最多 6）}。
近似：负面效果个数按目标身上所有来源的负面效果算（negOf），不只装备者施加的。

用法：python3 tools/fix248.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 248
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23047']
assert '受到的持续伤害提高#4[f1]%，该效果最多叠加#5[i]层' in R['desc']
vs = [round(R['params'][i][3] * 100, 2) for i in range(5)]; mx = R['params'][0][4]
L = {l['id']: l for l in F.DB['lcs']}
l = L[23047]
l['eff'].append({'y': 'dbuf', 't': 'start', 'tg': 'enemies', 'm': 'vuln', 'sc': 'd', 'v': vs, 'd': 0, 'bk': 'hm', 'ec': {'dk': ['own'], 'dbn': mx},
                 'n': '光锥【魂迷】：每有 1 个负面效果受到的持续伤害提高，最多 6 层（按目标身上有装备者挂的持续伤害时处于【魂迷】；负面效果个数按所有来源算）'})
l['notes'] = [n for n in l['notes'] if '受到的持续伤害提高' not in n]
log = """<li><b>2026-12-03（差异清单第 122 批）：tv 248（tools/fix248.py）</b>。光锥海洋为何而歌【魂迷】：目标每有 1 个负面效果，受到的持续伤害 +5%～10%，最多 6 层（目标身上有装备者的持续伤害时算处于【魂迷】；负面效果个数按所有来源算，略偏高）。<b>对已有配置</b>：装备这把光锥的持续伤害变高。</li>"""
record = """2026-12-03（差异清单第 122 批）：tv 248（tools/fix248.py）。海洋为何而歌魂迷持续伤害易伤。"""
F.finish('差异清单第 122 批（海洋为何而歌魂迷）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23047) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV, vs, mx)
