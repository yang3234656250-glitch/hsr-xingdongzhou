"""tv 320（2026-12-09）：差异清单第 190 批
- 绯英行迹瞰众乐“欢愉技参演编号小于绯英的队友获得【好活当赏】时，绯英会将其中 50%（2 魂 75%）变成自身的【好活当赏】”→ 天赋同步获得等值能量：
  模拟里 bangSync（阿哈时刻结束、参演角色各获得这次计入的笑点数量的好活当赏）对绯英额外按“队伍里排在绯英前面的欢愉队友数”各加一次 n × 50%（2 魂 75%）能量（单次最多 100），
  和伤害层 bangGrants 的转移用同一个顺序（队伍顺序）。开不败（队友的好活当赏结束时转移）仍只在伤害里算。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 320
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('    const bangSync = n => { for (const u of U) if (u.kind === "ally" && !u.gone && u.elation && tidOf(u) === "1505" && n > 0) { curWhy = BSYNC; addEnergy(u, Math.min(100, n), false); } };',
      '    const bangSync = n => { for (const u of U) if (u.kind === "ally" && !u.gone && u.elation && tidOf(u) === "1505" && n > 0) { curWhy = BSYNC; addEnergy(u, Math.min(100, n), false);\n'
      '      const AL = U.filter(z => z.kind === "ally" && !z.sm), me = AL.indexOf(u), k1 = num(u.eid) >= 2 ? 0.75 : 0.5;   // 行迹瞰众乐：排在她前面的欢愉队友同样获得 n 点好活当赏，其中 50%（2 魂 75%）转给绯英 → 同步能量（tv 320）\n'
      '      for (const w of AL) if (w !== u && w.elation && !w.gone && AL.indexOf(w) < me) { curWhy = "行迹瞰众乐：队友获得的好活当赏转给绯英，同步能量"; addEnergy(u, Math.min(100, n * k1), false); } } };')
log = """<li><b>2026-12-09（差异清单第 190 批）：tv 320（tools/fix320.py）</b>。绯英行迹瞰众乐：阿哈时刻结束时，排在她前面的欢愉队友获得的【好活当赏】有 50%（2 魂 75%）转给绯英，现在也同步成能量（以前只在伤害里算）。开不败（队友的好活当赏结束时转移）仍只在伤害里算。<b>对已有配置</b>：绯英排在其他欢愉角色后面的队伍，开大和狐狸老师会提前。</li>"""
record = "2026-12-09（差异清单第 190 批）：tv 320（tools/fix320.py）。绯英瞰众乐转移同步能量。"
F.finish('差异清单第 190 批（绯英瞰众乐能量）', log, record)
print('done', TV)
