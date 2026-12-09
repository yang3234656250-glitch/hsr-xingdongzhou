"""tv 304（2026-12-09）：差异清单第 174 批（只影响伤害）
- 闪耀功勋的魔法少女（129）4 件“我方每累计获得 5 点笑点，欢愉伤害额外无视目标 1% 的防御力，最多叠加 10 层”：
  模拟里新计数 punchGot（我方累计获得的笑点，按实际增加量，含上限截掉后的实际值）；伤害条件 ec.plg = [每 N 点, 最多层数]：数值 × 层数。默认开（以前按叠满 10% 写、默认关）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 304
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
e = R[129]['p4']['eff'][1]; assert e['bk'] == 'r2' and e.get('off')
del e['off']; e['v'] = 1; e['ec'] = {'plg': [5, 10]}; e['n'] = '4件：我方每累计获得 5 点笑点，欢愉伤害额外无视目标 1% 防御力，最多 10 层'
F.rep('    let pool = Math.max(0, num(S.aha.startPunch));', '    let pool = Math.max(0, num(S.aha.startPunch)), punchGot = 0;   // punchGot：我方累计获得的笑点（魔法少女 4 件，tv 304）')
F.rep('      const got = pool - before;\n', '      const got = pool - before; if (got > 0) punchGot += got;\n')
F.rep('c.lyn == null && c.imp == null &&', 'c.lyn == null && c.imp == null && c.plg == null &&')
F.rep('      if (c.imp && ', '      if (c.plg) { f0 *= Math.min(num(c.plg[1]) || Infinity, Math.floor(punchGot / Math.max(1, num(c.plg[0])))); if (!(f0 > 0)) return 0; }   // 按我方累计获得的笑点每 N 点一层（tv 304）\n      if (c.imp && ')
log = """<li><b>2026-12-09（差异清单第 174 批）：tv 304（tools/fix304.py）</b>。闪耀功勋的魔法少女 4 件：“我方每累计获得 5 点笑点额外无视 1% 防御力，最多 10 层”按战斗中实际累计获得的笑点逐层算，默认开（以前按叠满 10% 写、默认关）。只影响伤害。</li>"""
record = "2026-12-09（差异清单第 174 批）：tv 304（tools/fix304.py）。punchGot + ec.plg；魔法少女 4 件。"
F.finish('差异清单第 174 批（魔法少女 4 件）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && u.r4 && +u.rA === 129) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
