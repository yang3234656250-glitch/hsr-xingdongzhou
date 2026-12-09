"""tv 309（2026-12-09）：差异清单第 179 批
- 再创天地的救世主（127）4 件：“施放普攻或战技后……持续至装备者下次施放普攻或战技后”：6 条（清掉上一次 / 按忆灵在场重给）从“施放普攻 / 战技时”（伤害快照之前）
  改成“施放普攻 / 战技后”（t ally aw self aa 普攻 / 强普 / 战技 / 不耗点战技）：这次普攻 / 战技仍吃上一次给的增益，结束后再按当时忆灵在不在场重给。
- 真珠行迹【感知容差】说明：效果抵抗 30% → 官方 50%（效果抵抗 / 解除负面不模拟；每个我方回合开始 +5 好活当赏已在伤害里算）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 309
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
E = R[127]['p4']['eff']; assert len(E) == 6
for e in E:
    assert e['t'] == 'skill' and e.get('o') == 'basic'
    e['t'] = 'ally'; e['aw'] = 'self'; e['aa'] = ['basic', 'ebasic', 'skill', 'fskill']; del e['o']
    e['n'] = e['n'].replace('施放普攻 / 战技后，上一次', '施放普攻 / 战技后（行动结束时），上一次')
for e in F.C[1503]['eff']:
    if e['y'] == 'info' and '感知容差' in e['n']:
        e['n'] = '行迹【感知容差】：持有【好活当赏】时我方全体效果抵抗 +50%，施放强化普攻 / 战技时解除我方全体 1 个负面效果（效果抵抗、负面效果不模拟）；我方目标回合开始时真珠获得 5 点【好活当赏】（在伤害里算）'
log = """<li><b>2026-12-09（差异清单第 179 批）：tv 309（tools/fix309.py）</b>。再创天地的救世主 4 件：增益改在施放普攻 / 战技<b>之后</b>结算（以前在施放时先清掉再重给：下次施放时忆灵已不在场，这次普攻 / 战技就吃不到我方全体增伤 15%，原文这次仍有）。真珠【感知容差】说明里的效果抵抗改成官方的 50%（只是说明）。<b>对已有配置</b>：穿救世主 4 件的伤害可能变。</li>"""
record = "2026-12-09（差异清单第 179 批）：tv 309（tools/fix309.py）。救世主 4 件改 ally 行动后；真珠感知容差说明。"
F.finish('差异清单第 179 批（救世主 4 件）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && u.r4 && +u.rA === 127) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
