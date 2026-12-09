"""tv 322（2026-12-09）：差异清单第 192 批
- 绯英固有行迹【欢愉万相★书中折花】最后一段：“当「欢愉」命途升格时……每累计获得 480 点【绝活共赏】，下一次终结技倍率……提高原倍率的 75%（第 2 档 150%）”
  （官方 150529 [[0.75,0.1,60,480],[1.5,0.24,240,480]]）：
  模拟里升格期间绯英获得的绝活共赏（阿哈时刻结束获得本次计入的笑点数量、额外回合开始时的临时绝活共赏）累计到 u.jhTot，每跨过一个 480 的整数倍就记下“下一次终结技加强”；
  她下一次开大时 ultMarks 记 jhb = 0.75（阿哈 2 魂 1.5），ultDmgOf 把终结技倍率 × (1 + jhb)。“及本次终结技天赋欢愉伤害倍率”没做（只改终结技倍率）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 322
F = Fix(sys.argv[1], TV, sys.argv[2])
# 累计
F.rep('    const bangSync = n => {',
      '    const jhAcc = (u, n, why) => { if (!u || u.gone || tidOf(u) !== "1505" || !wxActive() || !(n > 0)) return; u.jhTot = num(u.jhTot) + n; const k = Math.floor(u.jhTot / 480 + 1e-9); if (k > num(u.jhK)) { u.jhK = k; u.jhRdy = 1; addLog(`绯英书中折花：累计获得 ${u.jhTot} 点绝活共赏（${why}），下一次终结技倍率提高`, u.color); } };   // tv 322\n'
      '    const bangSync = n => {')
F.rep('        jhGain(swU, rec.consumed, "阿哈时刻结束");   // 参演角色获得本次计入笑点数量的绝活共赏\n',
      '        jhGain(swU, rec.consumed, "阿哈时刻结束");   // 参演角色获得本次计入笑点数量的绝活共赏\n'
      '        for (const z of U) if (z.kind === "ally" && !z.sm && z.elation) jhAcc(z, rec.consumed, "阿哈时刻结束");   // 绯英书中折花累计（tv 322）\n')
F.rep('        if (q.jh) jhGain(u, q.jh, `${q.from}额外回合开始`);',
      '        if (q.jh) { jhGain(u, q.jh, `${q.from}额外回合开始`); jhAcc(u, num(q.jh), `${q.from}额外回合开始`); }')
# 开大时用掉
F.rep('      log[log.length - 1].um = ultMarks[ultMarks.length - 1];   // 伤害显示：这行日志对应的开大\n',
      '      log[log.length - 1].um = ultMarks[ultMarks.length - 1];   // 伤害显示：这行日志对应的开大\n'
      '      if (u.jhRdy && tidOf(u) === "1505") { u.jhRdy = 0; const AH = U.find(z => z.kind === "ally" && !z.sm && tidOf(z) === "1511"); const um = ultMarks[ultMarks.length - 1]; if (um && um.uid === u.id) um.jhb = AH && num(AH.eid) >= 2 ? 1.5 : 0.75; }   // 绯英书中折花：累计 480 绝活共赏后这次终结技倍率提高（tv 322）\n')
# 伤害
F.rep('    let e = e0;\n    const D = dmgTpl(u), uu = D && D.u;\n',
      '    let e = e0;\n    if (tidOf(u) === "1505" && num(m.jhb) > 0 && e0.n !== "手动填写") e = Object.assign({}, e0, { v: num(e0.v) * (1 + num(m.jhb)), adj: num(e0.adj) * (1 + num(m.jhb)), rnd: num(e0.rnd) * (1 + num(m.jhb)) });   // 绯英书中折花（tv 322）\n    const D = dmgTpl(u), uu = D && D.u;\n')
log = """<li><b>2026-12-09（差异清单第 192 批）：tv 322（tools/fix322.py）</b>。绯英 固有行迹【欢愉万相★书中折花】：「欢愉」命途升格期间每累计获得 480 点【绝活共赏】（阿哈时刻结束获得本次计入的笑点数量、额外回合开始时的临时绝活共赏），下一次终结技倍率提高原倍率的 75%（阿哈 2 魂 150%），日志写“绯英书中折花：累计获得 … 点绝活共赏”。原文“及本次终结技天赋欢愉伤害倍率”的部分没做。<b>对已有配置</b>：升格期间绯英的终结技伤害可能变高。</li>"""
record = "2026-12-09（差异清单第 192 批）：tv 322（tools/fix322.py）。绯英书中折花 480 绝活共赏 → ultMarks.jhb。"
F.finish('差异清单第 192 批（绯英书中折花 480 绝活共赏）', log, record)
print('done', TV)
