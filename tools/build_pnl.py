"""生成页面里的 `const PNL=`（从游戏导入角色时用来按光锥 / 行迹 / 遗器算面板的官方数值表）。
用法：python3 -I tools/build_pnl.py <官方json目录> index.html   （目录里要有 StarRailRes index_new/cn 的
characters / character_promotions / character_skill_trees / light_cones / light_cone_promotions / light_cone_ranks /
relic_sets / relic_main_affixes）。新角色 / 光锥 / 遗器上线后重跑一次。
格式：c 角色 {id: [80 级生命, 攻击, 防御, 基础速度, 属性键, [10 个属性强化节点]]}，l 光锥 {id: [80 级生命, 攻击, 防御, [叠影 1～5]]}，
r 遗器 {id: [2 件, 4 件]}，m 主属性 {"星级部位": {属性: [0 级, 每级]}}；属性写成 [类型下标, 数值]，类型表在 t。"""
import json, sys, re
D, P = sys.argv[1], sys.argv[2]
J = lambda n: json.load(open(f'{D}/{n}.json', encoding='utf-8'))
C, CP, T, L, LP, LR, R, M = map(J, ['characters', 'character_promotions', 'character_skill_trees', 'light_cones', 'light_cone_promotions', 'light_cone_ranks', 'relic_sets', 'relic_main_affixes'])
types = []
r6 = lambda v: round(v, 6)
def pr(ps):
    o = []
    for q in ps:
        if q['type'] not in types: types.append(q['type'])
        o.append([types.index(q['type']), r6(q['value'])])
    return o
top = lambda v, f: round(v[f]['base'] + 79 * v[f]['step'], 3)
out = {'t': types, 'c': {}, 'l': {}, 'r': {}, 'm': {}}
for i, x in C.items():
    v = CP[i]['values'][-1]; nd = {T[k]['anchor']: T[k] for k in x['skill_trees']}
    out['c'][i] = [top(v, 'hp'), top(v, 'atk'), top(v, 'def'), v['spd']['base'], x['element'],
                   [pr([q for l in nd[f'Point{n:02d}']['levels'] for q in l['properties']]) if f'Point{n:02d}' in nd else [] for n in range(9, 19)]]
for i in L:
    v = LP[i]['values'][-1]; p = LR[i]['properties']; assert len(p) == 5, i
    out['l'][i] = [top(v, 'hp'), top(v, 'atk'), top(v, 'def'), [pr(q) for q in p]]
for i, x in R.items():
    p = x['properties']; out['r'][i] = [pr(p[0]) if p else [], pr(p[1]) if len(p) > 1 else []]
for i, x in M.items():
    if len(i) == 2: out['m'][i] = {a['property']: [r6(a['base']), r6(a['step'])] for a in x['affixes'].values()}
line = 'const PNL=' + json.dumps(out, ensure_ascii=False, separators=(',', ':')) + ';   // 官方面板数值（从游戏导入角色用，tools/build_pnl.py 生成）'
s = open(P, encoding='utf-8', newline='').read(); crlf = '\r\n' in s; s = s.replace('\r\n', '\n')
if re.search(r'^const PNL=.*$', s, re.M): s = re.sub(r'^const PNL=.*$', lambda m: line, s, count=1, flags=re.M)
else:
    a = '\nconst DMGX='; assert s.count(a) == 1; s = s.replace(a, '\n' + line + a)
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok', len(line), len(out['c']), len(out['l']), len(out['r']), len(out['m']))
