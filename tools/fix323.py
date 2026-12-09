"""tv 323（2026-12-09）：差异清单第 193 批
- 新环节：模拟里记队友的【好活当赏】和它的持续时间（以前只有伤害层 bangGrants 按行动记录事后算）。
  只在队伍里有绯英时记；按 bangGrants 的同一套来源：进战 +20、阿哈时刻结束获得本次计入的笑点数量、效果直接给的（type bg）、
  开拓者•欢愉终结技给目标的 10 点（1 魂之前每次战技 +2，最多 3 次）、开拓者•欢愉战技 +20（阿哈咬它：欢愉技后的下一次战技再 +2）、
  额外回合里的临时好活当赏（这个额外回合结束时失效）。持续 = 持有者第 3 个正常回合开始时失效（爻光、砂金•戏浪 4 个），真珠的不会失效、不记。
- 绯英行迹开不败“队友持有的【好活当赏】结束时，绯英会将其中的 50%（2 魂 100%）转化为自身的【好活当赏】”→ 天赋同步获得等值能量（每份单次最多 100）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 323
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('    const bangSync = n => {',
      '    // 队友的【好活当赏】和持续时间（绯英行迹开不败：结束时 50% / 2 魂 100% 转给绯英 → 同步能量，tv 323）\n'
      '    const bgH = {}, bgFY = () => U.find(z => z.kind === "ally" && !z.sm && !z.gone && z.elation && tidOf(z) === "1505");\n'
      '    const bgXfer = (w, amt) => { const f = bgFY(); if (!f || f === w || !(amt > 0)) return; curWhy = `行迹开不败：${w.name}的好活当赏结束，转给绯英，同步能量`; addEnergy(f, Math.min(100, amt * (num(f.eid) >= 2 ? 1 : 0.5)), false); };\n'
      '    const bgAdd = (w, amt) => { if (!w || w.kind !== "ally" || w.sm || w.gone || !w.elation || !(amt > 0)) return; const tp = tidOf(w); if (tp === "1503" || tp === "1505" || !bgFY()) return; (bgH[w.id] = bgH[w.id] || []).push({ amt, n: 3 + (tp === "1502" || tp === "1513" ? 1 : 0) }); };\n'
      '    const bgTurn = w => { const L = bgH[w.id]; if (!L || !L.length) return; for (const x of L) if (--x.n <= 0) bgXfer(w, x.amt); bgH[w.id] = L.filter(x => x.n > 0); };\n'
      '    const bangSync = n => {')
# 进战 +20
F.rep('      const OPN = openerId(U); const S0 = U.map(',
      '      for (const z of U) bgAdd(z, 20);   // 进战 +20 好活当赏（tv 323）\n      const OPN = openerId(U); const S0 = U.map(')
# 正常回合开始
F.rep('      tickSt(actor, "start"); }   // “每回合开始时持续回合数减 1”的状态（藿藿禳命、风堇雨过天晴）\n',
      '      tickSt(actor, "start"); }   // “每回合开始时持续回合数减 1”的状态（藿藿禳命、风堇雨过天晴）\n      if (actor.kind === "ally" && !actor.sm) bgTurn(actor);   // 队友的好活当赏到期（tv 323）\n')
# 阿哈时刻结束
F.rep('        bangSync(rec.consumed);\n',
      '        bangSync(rec.consumed); for (const z of U) { bgAdd(z, rec.consumed); if (["8009", "8010"].includes(tidOf(z))) z.bgArm = 1; }   // tv 323\n')
F.rep('        bangSync(q.n);\n',
      '        bangSync(q.n); for (const z of U) { bgAdd(z, q.n); if (["8009", "8010"].includes(tidOf(z))) z.bgArm = 1; }   // tv 323\n')
# 效果直接给
F.rep('bgFx.push({ uid: tg.id, t, seq, v });', 'bgFx.push({ uid: tg.id, t, seq, v }); bgAdd(tg, v);')
# 开拓者•欢愉战技
F.rep('      if (k === "basic" && u) u.bN = num(u.bN) + 1;\n',
      '      if (k === "basic" && u) u.bN = num(u.bN) + 1;\n      if (k === "skill" && u && ["8009", "8010"].includes(tidOf(u))) { bgAdd(u, 20 + (u.bgArm ? 2 : 0)); u.bgArm = 0; u.bgSkN = num(u.bgSkN) + 1; }   // 开拓者•欢愉战技好活当赏（阿哈咬它 +2），tv 323\n')
# 开拓者•欢愉终结技给目标
F.rep('      log[log.length - 1].um = ultMarks[ultMarks.length - 1];   // 伤害显示：这行日志对应的开大\n',
      '      log[log.length - 1].um = ultMarks[ultMarks.length - 1];   // 伤害显示：这行日志对应的开大\n'
      '      if (["8009", "8010"].includes(tidOf(u))) { const um = ultMarks[ultMarks.length - 1], tg = um && um.target ? byId[um.target] : null; if (tg) bgAdd(tg, 10 + (num(u.eid) >= 1 ? 2 * Math.min(3, num(u.bgSkN)) : 0)); u.bgSkN = 0; }   // tv 323\n')
# 额外回合里的临时好活当赏：这个额外回合结束时失效
F.rep('        if (u.sm && (smDef(u) || {}).xtk) endTurn(u);   // 召唤物额外回合行动后',
      '        if (q.jh && u.elation && !u.sm && !["1503", "1505"].includes(tidOf(u))) bgXfer(u, num(q.jh));   // 额外回合里的临时好活当赏结束（开不败，tv 323）\n        if (u.sm && (smDef(u) || {}).xtk) endTurn(u);   // 召唤物额外回合行动后')
log = """<li><b>2026-12-09（差异清单第 193 批）：tv 323（tools/fix323.py）</b>。新环节：队伍里有绯英时，模拟会记下队友的【好活当赏】（进战 20、阿哈时刻结束、开拓者•欢愉的战技 / 终结技、效果直接给的、额外回合里的临时好活当赏）和持续时间（持有者第 3 个正常回合开始时失效，爻光 / 砂金•戏浪第 4 个，真珠的不失效）。绯英行迹<b>开不败</b>：队友的好活当赏结束时，其中 50%（2 魂 100%）转给绯英，现在也同步成能量（每份最多 100，以前只在伤害里算）。<b>对已有配置</b>：有绯英和其他欢愉角色的队伍，绯英开大和狐狸老师会提前。银狼LV.999 2 魂延长好活当赏的部分没跟进（模拟里按不延长算）。</li>"""
record = "2026-12-09（差异清单第 193 批）：tv 323（tools/fix323.py）。模拟记队友好活当赏持续时间（bgH / bgAdd / bgTurn），绯英开不败同步能量。"
F.finish('差异清单第 193 批（队友好活当赏持续时间 / 绯英开不败）', log, record)
print('done', TV)
