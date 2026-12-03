"""tv 275（2026-12-03）：差异清单第 149 批
烦恼着，幸福着（23016）“装备者施放追加攻击后，使目标陷入【温驯】状态，最多 2 层。我方目标击中【温驯】状态下的敌方目标时，每层暴伤提高”：以前是我方全体暴伤，打没有【温驯】的敌人也吃到。
加：追加攻击后给击中的敌人挂状态【温驯】（不会自己消失）；暴伤增益加 ec est 温驯（层数仍按装备者施放过的追加攻击次数，最多 2 层，不分敌人）。

用法：python3 tools/fix275.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 275
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23016']
assert '使目标陷入【温驯】状态' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
E = L[23016]['eff']
e = [x for x in E if x.get('bk') == 'lc2'][0]
e['ec'] = {'est': '温驯'}; e['n'] = '光锥【温驯】：我方击中【温驯】状态的敌人时暴击伤害提高，每层（最多 2 层，按装备者施放追加攻击的次数）'
E.insert(E.index(e), {'y': 'state', 't': 'fua', 'tg': 'ehit', 'sn': '温驯', 'v': 1, 'd': 0, 'n': '光锥【温驯】：装备者施放追加攻击后，被击中的敌人陷入【温驯】'})
log = """<li><b>2026-12-03（差异清单第 149 批）：tv 275（tools/fix275.py）</b>。光锥烦恼着，幸福着【温驯】：追加攻击击中的敌人陷入【温驯】，只有打【温驯】状态的敌人时暴伤才提高（以前打谁都有）。<b>对已有配置</b>：多个敌人时打没被追加攻击打过的敌人暴伤变低；第一次追加攻击之前本来就没有加成，不变。</li>"""
record = """2026-12-03（差异清单第 149 批）：tv 275（tools/fix275.py）。烦恼着，幸福着【温驯】。"""
F.finish('差异清单第 149 批（烦恼着，幸福着）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23016) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
