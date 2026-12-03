"""tv 258（2026-12-03）：差异清单第 132 批
万敌行迹水与泥土“【血仇】状态下万敌受到致命攻击时不会退出【血仇】状态。该效果单场战斗中可以触发3次”：以前模板里没有。
fatal 时（血仇中、lim 3）先记状态【水与泥土】；天赋回复分两条：有【水与泥土】按当前生命上限的 50%（不退出，不用 ×2/3），没有的照旧；
退出【血仇】那条带 ns !水与泥土；最后（fps）移除【水与泥土】。清空充能照旧（原文只说不退出血仇）。

用法：python3 tools/fix258.py index.html <官方 json 目录>
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 258
F = Fix(sys.argv[1], TV, sys.argv[2])
cid = [c['id'] for c in F.DB['chars'] if c['name'] == '万敌'][0]
c = F.C[cid]; L = c['eff']; SN = '水与泥土'
assert any(t[0] == '水与泥土' and '单场战斗中可以触发3次' in t[1] for t in json.loads(F._m('TRACE').group(1))[str(cid)]['m'])
F.touch(cid); fx = F.FIX[str(cid)]
h = [e for e in L if e['y'] == 'heal' and e['t'] == 'fatal'][0]
ex = [e for e in L if e['y'] == 'state' and e['t'] == 'fatal' and e.get('sn') == '血仇'][0]
OLDH = h['n']; h['ns'] = '血仇'  # 原来的保持
N0 = '行迹水与泥土：【血仇】中受到致命攻击时不退出【血仇】（单场 3 次）'
NH = '行迹水与泥土：不退出【血仇】时回复自身 50% 生命上限（按【血仇】的生命上限）'
NZ = '行迹水与泥土：本次结算完'
OLDE = ex['n']; ex['ns'] = '!' + SN; NE = '天赋：救下自己后退出【血仇】（水与泥土生效时不退出）'; ex['n'] = NE
fx['drop'].append(OLDE); fx['trig'][OLDE] = 'fatal'; fx['map'][OLDE] = NE; fx['add'].append(NE)
OLDH2 = h['n']; NH0 = '天赋：【血仇】期间受到致命攻击不倒下，清空充能、退出【血仇】，回复自身 50% 生命上限（按退出【血仇】后的生命上限：×2/3；水与泥土生效时见下一条）'
h['ns'] = '!' + SN; h['n'] = NH0
fx['drop'].append(OLDH2); fx['trig'][OLDH2] = 'fatal'; fx['map'][OLDH2] = NH0; fx['add'].append(NH0)
i = L.index(h)
hh = dict(h); hh.pop('hpm', None); hh['ns'] = SN; hh['n'] = NH
L[i:i] = [{'y': 'state', 't': 'fatal', 'aw': 'self', 'tg': 'self', 'sn': SN, 'v': 1, 'd': 0, 'lim': 3, 'ns2': 1, 'n': N0}]
L.insert(L.index(h) + 1, hh)
L.insert(L.index(ex) + 1, {'y': 'state', 't': 'fatal', 'aw': 'self', 'tg': 'self', 'sn': SN, 'v': 0, 'd': 0, 'fps': 1, 'n': NZ})
L[i].pop('ns2')
L[i]['ns'] = '血仇'
fx['add'] += [N0, NH, NZ]
log = """<li><b>2026-12-03（差异清单第 132 批）：tv 258（tools/fix258.py）</b>。万敌行迹水与泥土：【血仇】中受到致命攻击时不退出【血仇】（单场 3 次），这时回复按【血仇】的生命上限 50% 算；第 4 次起照旧退出。<b>对已有配置</b>：开了敌人伤害、万敌被打到致命时，前 3 次留在【血仇】。</li>"""
record = """2026-12-03（差异清单第 132 批）：tv 258（tools/fix258.py）。万敌水与泥土。"""
F.finish('差异清单第 132 批（万敌水与泥土）', log, record)
print('done tv', TV, cid)
