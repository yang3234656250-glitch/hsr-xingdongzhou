"""tv 253（2026-12-03）：差异清单第 127 批
不息的演算（24004）“若击中大于等于3名敌方目标，使自身速度提高8%～16%，持续1回合”：以前是 t turn 默认关（假设每回合都击中 3 名）。
改成 t atk aw self + 新条件 hmn 3（e.hitMin：这次攻击击中的敌人数 hitEns() ≥ N），默认开。
芳华待灼（21046）“进入战斗时，若有两名及以上我方角色拥有任意相同命途，使这些角色的暴击伤害提高”：以前给全队、默认关。
新目标 spath = 和队里另一名角色命途相同的角色（不算召唤物 / 忆灵），默认开。

用法：python3 tools/fix253.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 253
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
assert '若击中大于等于#3[i]名敌方目标，使自身速度提高#4[i]%，持续#5[i]回合' in R['24004']['desc'] and R['24004']['params'][0][2] == 3
assert '若有两名及以上我方角色拥有任意相同命途，使这些角色的暴击伤害提高' in R['21046']['desc']
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[24004]['eff'] if x['y'] == 'spd'][0]
for k in ('o', 'off'): e.pop(k, None)
e.update({'t': 'atk', 'aw': 'self', 'hmn': 3, 'n': '无界之思：攻击击中 3 名以上敌人时速度提高，持续 1 回合（按这次攻击击中的敌人数）'})
L[24004]['notes'] = []
e = L[21046]['eff'][0]
e.pop('off', None); e['tg'] = 'spath'; e['n'] = '光锥：有两名以上同命途角色时这些角色暴击伤害提高（按队伍自动判断）'
F.rep('if (x.slowMin) e.slowMin = 1;', 'if (x.slowMin) e.slowMin = 1;\n      if (x.hmn) e.hitMin = x.hmn;   // 这次攻击击中的敌人数 ≥N（不息的演算，tv 253）')
F.rep('      if (eff.eDef && !hitEns()', '      if (eff.hitMin && hitEns().length < num(eff.hitMin)) return false;   // tv 253\n      if (eff.eDef && !hitEns()')
F.rep('      if (target === "nxt") {', '      if (target === "spath") { const L0 = U.filter(u => u.kind === "ally" && !u.sm && !u.gone), pa = u => (tplOf(u) || {}).path; return L0.filter(u => pa(u) && L0.some(z => z !== u && pa(z) === pa(u))); }   // 和另一名角色命途相同的角色（芳华待灼，tv 253）\n      if (target === "nxt") {')
log = """<li><b>2026-12-03（差异清单第 127 批）：tv 253（tools/fix253.py）</b>。光锥不息的演算：攻击击中 3 名以上敌人时速度提高 1 回合（按这次攻击实际击中数，默认开；以前按每回合都满足、默认关）。芳华待灼：只给和队里另一名角色命途相同的角色暴伤（按队伍自动判断，默认开；以前给全队、默认关）。<b>对已有配置</b>：装备这两把光锥的会变（不息的演算影响行动轴）。</li>"""
record = """2026-12-03（差异清单第 127 批）：tv 253（tools/fix253.py）。条件 hmn、目标 spath；不息的演算、芳华待灼。"""
F.finish('差异清单第 127 批（不息的演算、芳华待灼）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [24004, 21046].includes(+u.lc)) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
