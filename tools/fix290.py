"""tv 290（2026-12-06）：差异清单第 163 批（用户定夺 A2 选①）
用户：给队友的非“固定恢复”的能量也乘接受者的充能效率。
引擎：energyUsesER / energyMode 没写方式的能量效果一律按“吃充能效率”（以前给别人的按固定值）。
模板：原文写“恢复”（不是“固定恢复”）、给别人的 4 条从 fixed 改成 er：昔涟献予「天空」之诗（风堇）、献予「浪漫」之诗（阿格莱雅）、献予「海洋」之诗（海瑟音），光锥同一种心情（我方全体）。
吉尔伽美什给 Saber 的“固定恢复 120 点”不变。

用法：python3 tools/fix290.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 290
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['21007']
assert '为我方全体恢复' in R['desc'] and '固定恢复' not in R['desc']
c = F.C[1415]; F.touch(1415); fx = F.FIX['1415']; n = 0
for e in c['eff']:
    if e['y'] == 'energy' and e.get('m') == 'fixed' and e['tg'] in ('ultpick', 'evto') and any(k in e['n'] for k in ('天空', '浪漫', '海洋')):
        e['m'] = 'er'; OLD = e['n']; n += 1
        fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = OLD; fx['add'].append(OLD)
fx['keep'] = 1
assert n == 3, n
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[21007]['eff'] if x['y'] == 'energy'][0]; assert e['m'] == 'fixed'; e['m'] = 'er'
F.rep('const energyUsesER = (eff, onSelf) => eff.mode === "er" ? true : eff.mode === "fixed" ? false : onSelf;',
      'const energyUsesER = (eff, onSelf) => eff.mode === "fixed" ? false : true;   // 用户定（tv 290）：非“固定恢复”的能量都乘接受者的充能效率')
F.rep('const energyMode = e => e.mode === "er" || e.mode === "fixed" || e.mode === "full" ? e.mode : e.target === "self" ? "er" : "fixed";',
      'const energyMode = e => e.mode === "er" || e.mode === "fixed" || e.mode === "full" ? e.mode : "er";   // tv 290：没写方式的按吃充能效率')
log = """<li><b>2026-12-06（差异清单第 163 批）：tv 290（tools/fix290.py）</b>。用户定：<b>给队友的能量，原文写“恢复”（不是“固定恢复”）的也乘接受者的充能效率</b>。改了昔涟献予「天空」/「浪漫」/「海洋」之诗、光锥同一种心情；自己加的没选方式的能量效果也按吃充能效率。“固定恢复”（吉尔伽美什给 Saber 等）不变。<b>对已有配置</b>：风堇 / 阿格莱雅 / 海瑟音被昔涟此诗回能、装同一种心情的队伍，充能效率高的角色回能变多（可能提前开大）。</li>"""
record = """2026-12-06（差异清单第 163 批）：tv 290（tools/fix290.py）。给别人的非固定能量吃接受者充能效率（用户定）。"""
F.finish('差异清单第 163 批（能量吃接受者充能效率）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 21007) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
