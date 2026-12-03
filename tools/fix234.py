"""tv 234（2026-12-03）：差异清单第 108 批
新目标 lowhpc（当前生命值数值最低的角色，不含召唤物 / 忆灵；没有生命数值的不算）。
光锥纵然山河万程（23051）【新鳞】“额外为当前生命值最低的角色回复”：$ally → lowhpc。

用法：python3 tools/fix234.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 234
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
assert '额外为当前生命值最低的角色回复' in LR['23051']['desc']
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23051]['eff'] if x['y'] == 'heal' and x['tg'] == '$ally'][0]
e['tg'] = 'lowhpc'; e['n'] = '新鳞：额外为当前生命值最低的角色回复（按当前生命值数值自动选，只算角色）'
F.rep('      if (target === "lowhp" || target === "hp50" || target === "hp30") {',
      '      if (target === "lowhpc") { const L = U.filter(u => u.kind === "ally" && !u.sm && !u.gone && !isCd(u) && !isOut(u) && hpCur(u) != null); L.sort((a, b) => hpCur(a) - hpCur(b)); return L.length ? [L[0]] : []; }   // 当前生命值数值最低的角色（纵然山河万程，tv 234）\n'
      '      if (target === "lowhp" || target === "hp50" || target === "hp30") {')
F.rep('.concat([["lowhp", "生命值百分比最低的我方目标"],', '.concat([["lowhp", "生命值百分比最低的我方目标"], ["lowhpc", "生命值（数值）最低的角色"],')
log = """<li><b>2026-12-03（差异清单第 108 批）：tv 234（tools/fix234.py）</b>。光锥纵然山河万程【新鳞】“额外为当前生命值最低的角色回复”按当前生命值数值自动选（只算角色），以前按指定队友。新目标“生命值（数值）最低的角色”。<b>对已有配置</b>：装了这把光锥的卡片额外治疗的对象可能变。</li>"""
record = """2026-12-03（差异清单第 108 批）：tv 234（tools/fix234.py）。目标 lowhpc；纵然山河万程。"""
F.finish('差异清单第 108 批（纵然山河万程）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23051) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
