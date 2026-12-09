"""tv 326（2026-12-09）：用户指定
- 绯英（1505）能量：上限 480（官方 SPNeed 480），终结技只需 / 只扣 240，多出的保留（用户 2026-12-09 定的，和昔涟“最多存 / 每次扣”一样的写法）：
  模板 sp 240（开大所需）+ x.capE 480 + x.startE 100（开局 50% 能量上限 = 240 = 开大所需的 100%）+ x.eTop 1（“能量上限”按 480 算）。
- 新字段 eTop：卡片带 eTop 时，效果里说的“能量上限”用 capE（最多存）而不是开大所需：天赋“终结技欢愉伤害至少计入等同于能量上限的好活当赏”（bgMin maxE）、
  按能量上限百分比恢复（energy mode er 的 maxE × v%）、能量上限 ≥N 的条件（minMaxE）。eTop() 辅助函数在 eCfg 后面。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 326
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1505]; assert c['sp'] == 480
c['sp'] = 240; c.setdefault('x', {}).update({'capE': 480, 'startE': 100, 'eTop': 1})
F.touch(1505, set={'maxE': 240, 'capE': 480, 'startE': 100, 'eTop': 1})
F.rep('  function pickTarget(src, n, units) {',
      '  const eTop = u => { const c = eCfg(u); return u && u.eTop ? c.capE : c.maxE; };   // 效果里说的“能量上限”：带 eTop 的卡片（绯英：上限 480、开大 240）按最多存算（tv 326）\n  function pickTarget(src, n, units) {')
F.rep('eCfg(H).maxE < num(eff.minMaxE) - 1e-9', 'eTop(H) < num(eff.minMaxE) - 1e-9')
F.rep('let a = Math.max(num(eff.eMin), eCfg(tg).maxE * v / 100); if (num(eff.ecx) > 0) a = Math.min(a, eCfg(tg).maxE * num(eff.ecx) / 100 - num(tg.e));',
      'let a = Math.max(num(eff.eMin), eTop(tg) * v / 100); if (num(eff.ecx) > 0) a = Math.min(a, eTop(tg) * num(eff.ecx) / 100 - num(tg.e));')
F.rep('if (r.bgMin === "maxE") g = Math.max(g, eCfg(me).maxE);', 'if (r.bgMin === "maxE") g = Math.max(g, eTop(me));')
log = """<li><b>2026-12-09：tv 326（tools/fix326.py）</b>。<b>按用户定的规则</b>：绯英能量上限 480，终结技只需 240、每次扣 240，多出的保留（和昔涟“最多存 / 每次扣”同一种写法）；开局能量仍是上限的 50% = 240，所以开局就能开大。效果里说的“能量上限”（天赋终结技欢愉伤害至少计入能量上限的好活当赏、按能量上限百分比恢复能量）仍按 480 算。<b>对已有配置</b>：绯英卡片的开大所需改成 240、最多存 480、开局 100%（= 240），开大次数大约翻倍。官方数据只有“能量 480”一个数，没写能存两次，如果实测不对再改回。</li>"""
record = "2026-12-09：tv 326（tools/fix326.py）。绯英 sp 240 + capE 480 + eTop（用户定）。"
F.finish('绯英能量上限 480 / 开大 240（用户定）', log, record)
print('done', TV)
