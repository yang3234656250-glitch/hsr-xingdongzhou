"""tv 201（2026-12-03）：差异清单第 75 批
大丽花行迹又一场葬礼（1321101）后半句“当大丽花受到队友提供的治疗效果或护盾时，再次触发该效果，持续3回合，单个回合内不可重复触发”：
加一条 dbuf t heal o shield + hfo（只算队友提供的）+ ptn（单个回合内不重复），其他角色击破特攻 +（24% 大丽花击破特攻 + 50%），d 3，和进战那条同 bk zl（刷新）。
写法同白厄身承炎炬万千。

用法：python3 tools/fix201.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 201
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert '当大丽花受到队友提供的治疗效果或护盾时，再次触发该效果，持续#4[i]回合，单个回合内不可重复触发' in T['1321101']['desc'] and T['1321101']['params'][0] == [0.24, 1, 0.5, 3]
c = F.C[1321]; L = c['eff']
OLD = '行迹又一场葬礼：进入战斗时其他角色击破特攻 +（大丽花击破特攻的 24% + 50%），持续 1 回合（按卡片面板击破特攻；受到治疗 / 护盾后再次触发、持续 3 回合那部分没做）'
i = [k for k, e in enumerate(L) if e['n'] == OLD]; assert len(i) == 1; i = i[0]
NEW = '行迹又一场葬礼：进入战斗时其他角色击破特攻 +（大丽花击破特攻的 24% + 50%），持续 1 回合（按卡片面板击破特攻）'
NA = '行迹又一场葬礼：大丽花受到队友提供的治疗或护盾时再次触发，其他角色击破特攻 +（24% 大丽花击破特攻 + 50%），持续 3 回合（单个回合内不重复触发）'
L[i] = dict(L[i], n=NEW)
L.insert(i + 1, {'y': 'dbuf', 't': 'heal', 'o': 'shield', 'tg': 'others', 'm': 'be', 'v': 24, 'ss': 'be', 'hf': 50, 'd': 3, 'bk': 'zl', 'hfo': 1, 'ptn': 1, 'n': NA})
assert L[i].get('srcS') == 'be' or L[i].get('ss') == 'be', L[i]
if 'srcS' in L[i]: L[i + 1]['srcS'] = L[i + 1].pop('ss')
F.touch(1321)
fx = F.FIX['1321']; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'] += [NEW, NA]; fx['keep'] = 1
log = """<li><b>2026-12-03（差异清单第 75 批）：tv 201（tools/fix201.py）</b>。大丽花行迹又一场葬礼补上后半句：大丽花受到队友提供的治疗或护盾时再次触发，其他角色击破特攻 +（24% 大丽花击破特攻 + 50%），持续 3 回合，单个回合内不重复触发（自己给的不算）。<b>对已有配置</b>：只影响伤害显示和击破伤害；队里有奶妈 / 护盾角色时其他人击破特攻加成时间更长。</li>"""
record = """2026-12-03（差异清单第 75 批）：tv 201（tools/fix201.py）。大丽花又一场葬礼 heal/shield hfo ptn d 3。"""
F.finish('差异清单第 75 批（大丽花又一场葬礼）', log, record)
print('done tv', TV)
