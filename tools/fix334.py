"""tv 334（2026-12-11）：差异清单第 202 批
- 渊思寂虑的巨树（320）2 件“装备者速度 ≥135 / ≥180 时治疗量提高 12% / 再 8%”：以前 t start + ms，按战斗开始时的速度判断一次。
  改成 hbup over（ovS spd，ovT 门槛 − 0.001、ovP / ovC 0.001）= 每次治疗时按当时的速度判断，跨过门槛马上有、掉下去马上没。仍默认关（面板可能已算进去）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 334
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
E = R[320]['p2']['eff']; assert len(E) == 2
for e, th in zip(E, (135, 180)):
    assert e['ms'] == th; del e['ms']
    e.update({'m': 'over', 'ovS': 'spd', 'ovT': th - 0.001, 'ovP': 0.001, 'ovC': 0.001})
E[0]['n'] = '2件：速度 ≥135 时治疗量 +12%（每次治疗按当时的速度；忆灵的治疗按装备者算；面板的治疗加成里如果已经算进去就别开）'
E[1]['n'] = '2件：速度 ≥180 时治疗量再 +8%（一共 20%，每次治疗按当时的速度；面板的治疗加成里如果已经算进去就别开）'
log = """<li><b>2026-12-11（差异清单第 202 批）：tv 334（tools/fix334.py）</b>。渊思寂虑的巨树 2 件“速度 ≥135 / ≥180 时治疗量提高 12% / 再 8%”改成每次治疗时按当时的速度判断（以前只在战斗开始时判断一次，风堇这类战斗中加速很多的角色之后跨过门槛也不算）。仍默认关（面板的治疗加成里可能已经算进去）。<b>对已有配置</b>：打开了这两条的卡，治疗量会随速度变化。</li>"""
record = "2026-12-11（差异清单第 202 批）：tv 334（tools/fix334.py）。320 hbup over 按治疗时速度。"
F.finish('差异清单第 202 批（渊思寂虑的巨树按当时速度）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, a0[:-1] + ' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm) || +u.rP !== 320) continue; const on = (u.effects || []).filter(e => e.eq === "rP" && !e.off).map(e => (u.effects.filter(z => z.eq === "rP")).indexOf(e)); applyEquip(u); const L = u.effects.filter(z => z.eq === "rP"); L.forEach((z, i) => { z.off = !on.includes(i); }); } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
