"""tv 251（2026-12-03）：差异清单第 125 批
欢迎来到银河城（23057）“当装备者对自身单体施放终结技时，获得20点【笑点】。该效果最多触发1次，施放3次普攻后重置可触发次数”：以前开了以后每次开大都给。
新字段 pb（e.perBas）：效果触发 1 次后，持有者要再施放 N 次普攻（强普也算）才能再触发。onAction 里给 u.bN 计普攻次数。
（“对自身单体施放”仍按假设，默认关不变。）

用法：python3 tools/fix251.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 251
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23057']
assert '该效果最多触发1次，施放#4[i]次普攻后重置可触发次数' in R['desc']
N = R['params'][0][3]
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23057]['eff'] if x['y'] == 'punch'][0]
e['pb'] = N   # 说明不改：applyEquip 按说明对上旧效果，保留用户打开的开关
F.rep('if (x.perUlt) e.perUlt = true;', 'if (x.perUlt) e.perUlt = true;\n      if (x.pb) e.perBas = x.pb;   // 触发后要再施放 N 次普攻才能再触发（欢迎来到银河城，tv 251）')
F.rep('      if (eff.perUlt && src) {', '      if (eff.perBas && src) { const k = src.id + ":" + eff.id + ":pb", f = firedMap[k]; if (f != null && num(src.bN) - f < num(eff.perBas)) return; firedMap[k] = num(src.bN); }   // tv 251\n      if (eff.perUlt && src) {')
F.rep('      const k = type === "skill" || type === "fskill" ? "skill" : "basic";\n', '      const k = type === "skill" || type === "fskill" ? "skill" : "basic";\n      if (k === "basic" && u) u.bN = num(u.bN) + 1;   // 普攻次数（perBas 用，tv 251）\n')
F.rep('${e.perUlt ? `<span class="hint">每次开大后只触发一次</span>` : ""}', '${e.perUlt ? `<span class="hint">每次开大后只触发一次</span>` : ""}${e.perBas ? `<span class="hint">触发后施放 ${e.perBas} 次普攻才重置</span>` : ""}')
log = """<li><b>2026-12-03（差异清单第 125 批）：tv 251（tools/fix251.py）</b>。光锥欢迎来到银河城“对自身单体施放终结技时获得笑点”：最多触发 1 次，施放 3 次普攻后才能再次触发（以前开了以后每次开大都给）。仍默认关（对不对自身施放没法自动判断）。<b>对已有配置</b>：开了这条的笑点变少。</li>"""
record = """2026-12-03（差异清单第 125 批）：tv 251（tools/fix251.py）。字段 pb（perBas）；欢迎来到银河城。"""
F.finish('差异清单第 125 批（欢迎来到银河城）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23057) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV, N)
