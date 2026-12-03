"""tv 279（2026-12-03）：差异清单第 153 批
灼尽炼狱的新骸（23059）“装备者施放战技攻击后，使目标陷入【炼狱】状态，持续2回合，【炼狱】状态下目标受到的暴击伤害提高，受到来自装备者的暴击伤害额外提高”：
以前是战技后我方全体暴伤 +X% 2 回合（不分打的是不是这个目标，按装备者的回合计）。
改：战技攻击后给被击中的敌人挂状态【炼狱】（2 回合，按敌人自己的回合）；我方全体 / 装备者的暴伤增益改成常驻、带 ec est 炼狱（只对身上有【炼狱】的敌人生效）。

用法：python3 tools/fix279.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 279
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23059']
assert '使目标陷入【炼狱】状态，持续#3[i]回合' in R['desc'] and R['params'][0][2] == 2
L = {l['id']: l for l in F.DB['lcs']}
E = L[23059]['eff']
a = [x for x in E if x.get('bk') == 'lc'][0]; b = [x for x in E if x.get('bk') == 'lc2'][0]
for x, n in ((a, '光锥【炼狱】：处于【炼狱】的敌人受到的暴击伤害提高（我方全体）'), (b, '光锥【炼狱】：处于【炼狱】的敌人受到装备者的暴击伤害额外提高')):
    x.update({'t': 'start', 'd': 0, 'ec': {'est': '炼狱'}, 'n': n})
E.insert(E.index(a), {'y': 'state', 't': 'ally', 'aw': 'self', 'aa': ['skill'], 'tg': 'ehit', 'sn': '炼狱', 'v': 1, 'd': 2, 'n': '光锥【炼狱】：施放战技攻击后，被击中的敌人陷入【炼狱】，持续 2 回合'})
log = """<li><b>2026-12-03（差异清单第 153 批）：tv 279（tools/fix279.py）</b>。光锥灼尽炼狱的新骸【炼狱】：施放战技攻击后被击中的敌人陷入【炼狱】（2 回合，按敌人的回合），打处于【炼狱】的敌人时暴伤才提高（以前是战技后我方全体暴伤 2 回合，不分敌人）。<b>对已有配置</b>：多个敌人时打没挂【炼狱】的敌人暴伤变低；持续时间改按敌人回合算。</li>"""
record = """2026-12-03（差异清单第 153 批）：tv 279（tools/fix279.py）。灼尽炼狱的新骸【炼狱】。"""
F.finish('差异清单第 153 批（灼尽炼狱的新骸）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23059) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
