"""tv 324（2026-12-09）：差异清单第 194 批
- 新环节“开战削韧”：
  ① 伤害设置新勾选框“主动攻击进入战斗”（S.dg.oAtk，默认不勾）：官方大世界攻击（技能 xx06，AttackType MazeNormal，StanceDamageDisplay 10）
     “攻击敌人，进入战斗后削弱敌方目标对应属性韧性”→ 开怪角色（选了开怪秘技角色时是他，没有就是队伍第 1 个角色）的属性是弱点的每个敌人削 10 点韧性（不吃击破效率），削到 0 照常击破。
  ② 战斗开始阶段（进战效果、秘技）造成的削韧都记成“开战削韧值”（en.oCut：上面这次 + 秘技的固定削韧 tfix，比如乱破）。
- 大丽花秘技“心，是最好的坟茔”（132107 参数 [20, 0.6]）：“对处于弱点击破状态的敌方目标，会将开战削韧值转化为 1 次 60% 的超击破伤害”
  → 秘技那条开着时，开始阶段结束时已处于弱点击破状态的敌人，按它的开战削韧值造成 1 次 60% 的超击破伤害（日志写“大丽花秘技：……超击破”）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 324
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('<label for="dg-nobrk" title="勾上 = 不模拟韧性条：敌人不会被击破、不会因为击破推后行动，也没有击破伤害"><input type="checkbox" id="dg-nobrk" data-dg="noBrk"> 不模拟韧性和击破</label>',
      '<label for="dg-nobrk" title="勾上 = 不模拟韧性条：敌人不会被击破、不会因为击破推后行动，也没有击破伤害"><input type="checkbox" id="dg-nobrk" data-dg="noBrk"> 不模拟韧性和击破</label>\n'
      '                  <label for="dg-oatk" title="勾上 = 在大世界先攻击敌人再进入战斗（官方：攻击敌人，进入战斗后削弱敌方目标对应属性韧性）：开怪角色（选了开怪秘技角色时是他，没有就是队伍第 1 个角色）的属性是弱点的每个敌人削 10 点韧性。战斗开始阶段的削韧算“开战削韧值”（大丽花秘技会把破韧敌人的开战削韧值转成超击破）"><input type="checkbox" id="dg-oatk" data-dg="oAtk"> 主动攻击进入战斗（开战削韧）</label>')
F.rep('    let curRec = null, atkNowF = 0;\n', '    let curRec = null, atkNowF = 0, openPh = 0;   // openPh：战斗开始阶段（开战削韧，tv 324）\n')
F.rep('          tg.tcur -= pts * 3;\n', '          tg.tcur -= pts * 3; if (openPh) tg.oCut = num(tg.oCut) + pts * 3;\n')
F.rep('      const OPN = openerId(U); const S0 = U.map(',
      '      const OPN = openerId(U); openPh = 1;\n'
      '      if (S.dg && S.dg.oAtk && brkOn) {   // 主动攻击进入战斗：开怪角色属性是弱点的敌人削 10 点韧性（官方 MazeNormal StanceDamageDisplay 10，tv 324）\n'
      '        const oa = byId[OPN] || U.find(z => z.kind === "ally" && !z.sm && !z.gone), wl = oa ? ELW[(tplOf(oa) || {}).elem] : null;\n'
      '        if (wl) for (const en of U.filter(z => z.kind === "enemy" && !z.gone)) { const mx = toughMax(en), m = monOf(en); if (!(mx > 0) || en.broken || en.tpr) continue; if (m && m.w && !m.w.includes(wl) && !hasWk(en, wl)) continue;\n'
      '          if (en.tcur == null) en.tcur = mx; en.tcur -= 30; en.oCut = num(en.oCut) + 30; addLog(`${oa.name} 主动攻击进入战斗：${en.name} 削韧 10 点`, false, oa.color); if (en.tcur <= 1e-9) doBreak(en, oa, wl, mx); }\n'
      '      }\n'
      '      const S0 = U.map(')
F.rep('      for (const [u, L] of S0) for (const e of L) if (e.type === "cast") apply(e, u, u.color);\n',
      '      for (const [u, L] of S0) for (const e of L) if (e.type === "cast") apply(e, u, u.color);\n'
      '      openPh = 0;\n'
      '      { const DH = U.find(z => z.kind === "ally" && !z.sm && !z.gone && tidOf(z) === "1321" && (z.effects || []).some(e => !e.off && /^秘技心，是最好的坟茔/.test(e.note || "")));   // 大丽花秘技：破韧敌人的开战削韧值 → 1 次 60% 超击破（132107，tv 324）\n'
      '        if (DH && brkOn) for (const en of U.filter(z => z.kind === "enemy" && !z.gone && z.broken && num(z.oCut) > 0)) { const r = { t, uid: DH.id, en: en.id, k: "超击破", mult: num(en.oCut) / 30 * 60 / 100, stat: "brk", why: "sbk", db: dbSnap(DH, en), edb: edbSnap(en), defIg: 0, seq: seq++, ebk: true }; dotRecs.push(r);\n'
      '          addLog(`大丽花秘技：${en.name} 的开战削韧值 ${fmt(num(en.oCut) / 3, 1)} 点转化为 1 次 60% 的超击破伤害`, false, DH.color); log[log.length - 1].dd = [r]; } }\n')
log = """<li><b>2026-12-09（差异清单第 194 批）：tv 324（tools/fix324.py）</b>。新环节“开战削韧”：伤害设置新勾选框“主动攻击进入战斗”（默认不勾）——官方大世界攻击“进入战斗后削弱敌方目标对应属性韧性”，开怪角色（选了开怪秘技角色时是他，没有就是队伍第 1 个角色）的属性是弱点的每个敌人削 10 点韧性（官方数值 10，不吃击破效率），削到 0 照常击破；战斗开始阶段的削韧（这次 + 秘技的固定削韧，比如乱破）都算“开战削韧值”。大丽花秘技“心，是最好的坟茔”：开始阶段结束时已处于弱点击破状态的敌人，开战削韧值转化为 1 次 60% 的超击破伤害（官方参数 0.6）。<b>对已有配置</b>：不勾新选项时只有“大丽花秘技 + 乱破秘技削到破韧”这种组合会多一次超击破。</li>"""
record = "2026-12-09（差异清单第 194 批）：tv 324（tools/fix324.py）。开战削韧 S.dg.oAtk / en.oCut / openPh；大丽花秘技超击破。"
F.finish('差异清单第 194 批（开战削韧 / 大丽花秘技）', log, record)
print('done', TV)
