"""tv 274（2026-12-03）：差异清单第 148 批
行于流逝的岸（23024）“当装备者击中敌方目标时，使敌方陷入【泡影】状态，持续1回合……对陷入【泡影】状态的目标造成的伤害提高，终结技造成的伤害额外提高”：以前按一直有。
改：装备者攻击后给击中的敌人挂状态【泡影】（1 回合，敌人回合结束 −1）；两条增伤加 ec est 泡影（看受到伤害的敌人身上有没有）。
挂上【泡影】的那一次攻击本身按出手时的状态算（原文没写清，存疑）。

用法：python3 tools/fix274.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 274
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23024']
assert '当装备者击中敌方目标时，使敌方陷入【泡影】状态，持续1回合' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
E = L[23024]['eff']
for e in E:
    e['ec'] = {'est': '泡影'}
E[0]['n'] = '光锥【泡影】：对处于【泡影】状态的敌人伤害提高'
E[1]['n'] = '光锥【泡影】：对处于【泡影】状态的敌人终结技伤害额外提高'
E.insert(0, {'y': 'state', 't': 'atk', 'aw': 'self', 'tg': 'ehit', 'sn': '泡影', 'v': 1, 'd': 1, 'n': '光锥【泡影】：装备者攻击击中的敌人陷入【泡影】，持续 1 回合'})
log = """<li><b>2026-12-03（差异清单第 148 批）：tv 274（tools/fix274.py）</b>。光锥行于流逝的岸：装备者攻击后击中的敌人陷入【泡影】（1 回合），对处于【泡影】的敌人才有增伤（以前按一直有）。挂上【泡影】的那一次攻击本身不吃（按出手时状态，原文没写清）。<b>对已有配置</b>：开局第一次攻击、以及多个敌人时打没挂【泡影】的敌人伤害变低。</li>"""
record = """2026-12-03（差异清单第 148 批）：tv 274（tools/fix274.py）。行于流逝的岸【泡影】。"""
F.finish('差异清单第 148 批（行于流逝的岸）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23024) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
