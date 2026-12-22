"""tv 357，基于 tv 356。用法 python tools/fix357.py index.html StarRailRes/index_new/cn"""
import sys
from fixlib import Fix

F = Fix(sys.argv[1], 357, sys.argv[2])
rep = F.rep
# Avatar_Castorice_00_Ability 的 InfectModifier 为 Override。
anchor = '      if (u.sm.pause && o) o.paused = true;'
rep(anchor, '''      if (!was && u.sm.key === "dragon" && tidOf(o) === "1407") {
        const key = o.id + ":tal:ddmg", inherited = o.buffs.find(b => b.key === key);
        u.buffs = u.buffs.filter(b => b.key !== key && b.key !== u.id + ":torch");
        if (inherited && fx(o, "hpLoss").some(e => e.bk === "tal" && e.target === u.id)) {
          u.buffs.push({ ...inherited });
          addLog(`${u.name} 登场，继承${o.name}的天赋增伤 ${inherited.n || 1} 层`, false, color, u.id);
        }
      }
''' + anchor)
# Servant_CastoriceServant_00_Ability PointB2。只预判本次焰息，不在生命消耗循环里重复结算伤害。
anchor = '    const lethalCap = z =>'
rep(anchor, '''    const stopFlame = (u, rec) => {
      if (!eHpOn || u.gone || rec.selfCost.boom || u.sm.key !== "dragon" || tidOf(byId[u.sm.owner]) !== "1407") return false;
      const live = ENo();
      if (!live.length || live.some(z => !(z.ehx > 0))) return false;
      const preview = { ...rec };
      reSnap(preview, u);
      const d = memDmgOf0(preview, SU[u.id] || u);
      if (!d || !(d.total > 0)) return false;
      const shares = d.tw?.length ? new Map(d.tw) : null, incoming = new Map();
      for (const z of live) {
        if (monOf(z)?.immuneDmg) continue;
        const dst = bearer(z) || z;
        const hit = shares ? d.total * (shares.get(z.id) || 0) : d.total / d.mult * d.v;
        incoming.set(dst, (incoming.get(dst) || 0) + hit);
      }
      if (live.some(z => {
        const dst = bearer(z) || z, rule = monOf(dst);
        return !monOf(z)?.immuneDmg && !rule?.immuneDmg && !dst.zcS &&
          dst.ehc - (rule?.hpFloor || 0) > (incoming.get(dst) || 0) + 1e-9;
      })) return false;
      const key = u.id + ":torch";
      u.buffs = u.buffs.filter(b => b.key !== key);
      u.buffs.push({key, src:u.id, mode:"pct", v:100, n:1, own:true, bornTurn:u.turns, left:1, expire:Infinity});
      marks.push({ t, uid:u.id, label:"倒置的火炬 +100%", color:u.color, from:u.name });
      addLog(`${u.name} 第 ${rec.selfCost.n} 次焰息后，敌方全体已致命或无法继续扣血，停止连放，速度提高 100%，持续 1 回合`, false, u.color, u.id);
      return true;
    };
''' + anchor)
anchor = '        const entry = log[log.length - 1], by = new Map(), reps ='
rep(anchor, '        let stopBreath = false;\n' + anchor)
anchor = 'curRec.selfCost = { n: g.l.length, boom: !!g.boom };'
rep(anchor, '{ ' + anchor + ' if (eff.burst && stopFlame(tg, curRec)) { stopBreath = true; break; } }', 2)
rep('if (!moved || tgs.every(z => z.gone)) break;', 'if (stopBreath || !moved || tgs.every(z => z.gone)) break;')
# 银狼强化秘技 1100607。显示削韧量未核实，保留原默认值。
rep('const DGC = { lv: 95,', 'const DGC = { oCutPts: 10, lv: 95,')
rep('的属性是弱点的每个敌人削 10 点韧性。', '的属性是弱点的每个敌人按右侧点数削韧。银狼强化秘技无视弱点属性。')
anchor = 'data-dg="oAtk"> 主动攻击进入战斗（开战削韧）</label>'
rep(anchor, anchor + '''
                  <label title="每个符合条件的敌人削减的韧性。默认 10 点，可按实测的秘技数值调整。">开战削韧 <input type="number" min="0" step="any" style="width:64px" data-dg="oCutPts"> 点</label>''')
rep('开怪角色属性是弱点的敌人削 10 点韧性', '普通开怪默认削 10 点韧性')
anchor = '        if (wl) for (const en of U.filter(z => z.kind === "enemy" && !z.gone)) { const mx = toughMax(en), m = monOf(en);'
rep(anchor, '''        const silverTech = !!OPN && tidOf(oa) === "1006", pts = Math.max(0, num(S.dg.oCutPts, 10));
''' + anchor.replace('if (wl)', 'if (wl && pts > 0)'))
rep('if (m && m.w && !m.w.includes(wl) && !hasWk(en, wl)) continue;\n          if (en.tcur == null) en.tcur = mx; en.tcur -= 30; en.oCut = num(en.oCut) + 30;', 'if (!silverTech && m && m.w && !m.w.includes(wl) && !hasWk(en, wl)) continue;\n          if (en.tcur == null) en.tcur = mx; en.tcur -= pts * 3; en.oCut = num(en.oCut) + pts * 3;')
rep('主动攻击进入战斗：${en.name} 削韧 10 点','主动攻击进入战斗：${en.name} 削韧 ${pts} 点${silverTech ? "（银狼秘技无视弱点）" : ""}')
F.finish('第 219 批，死龙天赋扩散、焰息停手与银狼秘技削韧',
         '<li><b>2026-12-22 · tv 357</b> 按技能配置和行迹说明，死龙登场继承遐蝶的天赋增伤。开启敌人生命值后，逐次预估焰息累计伤害，敌方全体致命或无法再掉血时停手并加速。银狼强化秘技开怪无视弱点属性，开战削韧可填，默认仍为 10 点。</li>',
         '2026-12-22 tv 357（tools/fix357.py）死龙天赋扩散、倒置的火炬与银狼强化秘技。')
