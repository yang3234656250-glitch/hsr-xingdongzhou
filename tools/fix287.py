"""tv 287（2026-12-06）：差异清单第 160 批
风堇行迹暴风停歇“风堇的速度大于200时，风堇和小伊卡的生命上限提高20%”：以前只在战斗开始 / 小伊卡登场那一刻按速度判断一次。
两条加 bk bf（同组刷新，不重复叠），另加两条 t turn（风堇每个回合开始时按当时的速度再判断）。近似：速度掉回 200 以下时不撤掉。

用法：python3 tools/fix287.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 287
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1409]; L = c['eff']; F.touch(1409); fx = F.FIX['1409']
A = [e for e in L if e['y'] == 'hpup' and e.get('ms') == 200.1]
assert len(A) == 2
new = []
for e in A:
    OLD = e['n']; e['bk'] = 'bf'
    fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = OLD; fx['add'].append(OLD); fx['keep'] = 1
    x = dict(e, t='turn', n=OLD.replace('速度大于 200 时', '每个回合开始时按当时的速度再判断（大于 200）'))
    x.pop('sk', None); new.append(x)
L[L.index(A[1]) + 1:L.index(A[1]) + 1] = new
fx['add'] += [x['n'] for x in new]
log = """<li><b>2026-12-06（差异清单第 160 批）：tv 287（tools/fix287.py）</b>。风堇行迹暴风停歇“速度大于 200 时风堇和小伊卡的生命上限 +20%”：除了战斗开始 / 小伊卡登场时，风堇每个回合开始时也按当时的速度判断（同组刷新，不重复叠）；以前战斗中速度变化后不跟着变。近似：速度掉回 200 以下时不撤掉。<b>对已有配置</b>：开局速度不到 200、战斗中加速到 200 以上的风堇和小伊卡生命上限变高。</li>"""
record = """2026-12-06（差异清单第 160 批）：tv 287（tools/fix287.py）。风堇暴风停歇生命上限每回合判断。"""
F.finish('差异清单第 160 批（风堇暴风停歇）', log, record)
print('done tv', TV)
