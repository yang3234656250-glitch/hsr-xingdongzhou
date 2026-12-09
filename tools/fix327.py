"""tv 327（2026-12-09）：差异清单第 195 批
- 开拓者•欢愉 固有行迹【欢愉万相★主角光环】后半（官方 800929 [[0.2,2,0.2],[0.3,3,0.2]]）：“终结技触发星神★阿哈的欢愉技前，额外触发一次开拓者的欢愉技，
  本次欢愉技的伤害倍率提高原倍率的 200%（第 2 档 300%），按我方最高【绝活共赏】计算；随后星神★阿哈欢愉技的真实伤害改为按这次开拓者欢愉技伤害的 20%”。
  模拟：elskill 效果的施放者是开拓者•欢愉、目标是星神★阿哈、「欢愉」命途升格中 → 先给开拓者推一个欢愉技标记（ghX = 2 / 星神★阿哈 2 魂 3），再推阿哈的（ghRef 指向开拓者那个）。
  伤害：elskDmgOf 对 ghX 的标记倍率 ×(1 + ghX)、计入的笑点数按我方欢愉角色当时最高的好活当赏（绝活共赏）；阿哈那次另加开拓者这次欢愉技总伤害 20% 的真实伤害。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 327
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('''        if (eff.type === "elskill") {
          marks.push(''', '''        if (eff.type === "elskill") {
          let ghM = null;
          if (src && ["8009", "8010"].includes(tidOf(src)) && src.elation && tidOf(tg) === "1511" && wxActive()) {   // 开拓者•欢愉主角光环：先额外触发一次开拓者的欢愉技（tv 327）
            marks.push({ t, uid: src.id, label: "欢愉技（主角光环）", color: src.color, from: src.name, elv: v, ghX: num(tg.eid) >= 2 ? 3 : 2, seq: seq++, db: dbSnap(src), edb: edbSnap(), eAll: edbAll(), pAt: pool, hc: src.cnt || 0 });
            ghM = marks[marks.length - 1];
            addLog(`${src.name} 固有行迹主角光环：星神★阿哈施放欢愉技前额外施放 1 次欢愉技（倍率提高原倍率的 ${ghM.ghX * 100}%，按我方最高绝活共赏计算）`, false, src.color, src.id);
            log[log.length - 1].em = ghM;
          }
          marks.push(''')
F.rep('''          log[log.length - 1].em = marks[marks.length - 1];   // 伤害显示：阿哈时刻外施放的欢愉技
''', '''          log[log.length - 1].em = marks[marks.length - 1];   // 伤害显示：阿哈时刻外施放的欢愉技
          if (ghM) marks[marks.length - 1].ghRef = ghM;   // 阿哈这次的真实伤害按开拓者那次的 20%（tv 327）
''')
F.rep('''    const e = dmgEntry(u, "e"); if (!e) return null;
    const elN = R_REF''', '''    let e = dmgEntry(u, "e"); if (!e) return null;
    let cons = m.elv;
    if (m.ghX) {   // 开拓者•欢愉主角光环额外的欢愉技：倍率 ×(1 + 200% / 300%)，按我方最高绝活共赏（tv 327）
      const f = 1 + num(m.ghX); e = Object.assign({}, e, { v: num(e.v) * f, adj: num(e.adj) * f, rnd: num(e.rnd) * f });
      try { cons = Math.max(0, ...S.units.filter(x => x.kind === "ally" && !x.sm && x.elation).map(x => bangerAt(x, m))); } catch (er) { cons = m.elv; }
    }
    const elN = R_REF''')
F.rep('''    return dmgCalc(u, e, Object.assign({}, m, { uid: "aha", consumed: m.elv, dbAll: { [u.id]: m.db || [] }, outAha: true, elN }));
  }''', '''    const r = dmgCalc(u, e, Object.assign({}, m, { uid: "aha", consumed: cons, dbAll: { [u.id]: m.db || [] }, outAha: true, elN }));
    if (r && m.ghRef) { const gu = allUnits().find(z => z.id === m.ghRef.uid), g = gu ? elskDmgOf(m.ghRef, gu) : null; if (g && g.total > 0) { r.trueAmt = g.total * 0.2; r.trueK = 0.2; r.total += r.trueAmt; } }   // 主角光环：阿哈欢愉技的真实伤害 = 开拓者那次的 20%
    return r;
  }''')
log = """<li><b>2026-12-09（差异清单第 195 批）：tv 327（tools/fix327.py）</b>。开拓者•欢愉 固有行迹【欢愉万相★主角光环】后半：「欢愉」命途升格期间，终结技让星神★阿哈施放欢愉技之前，先额外施放 1 次开拓者的欢愉技（倍率提高原倍率的 200%，星神★阿哈 2 魂第 2 档 300%；计入的数量按我方欢愉角色当时最高的绝活共赏），随后阿哈这次欢愉技另造成开拓者这次欢愉技伤害 20% 的真实伤害（官方 800929）。<b>对已有配置</b>：开拓者•欢愉终结技目标选星神★阿哈、升格期间的伤害变高；行动轴不变。</li>"""
record = "2026-12-09（差异清单第 195 批）：tv 327（tools/fix327.py）。开拓者•欢愉主角光环额外欢愉技（marks ghX / ghRef）。"
F.finish('差异清单第 195 批（开拓者•欢愉主角光环）', log, record)
print('done', TV)
