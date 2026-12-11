"""tv 335（2026-12-11）：差异清单第 203 批（用户点名）
- “同一次行动的多段之间，敌人生命值不更新”：开了“我方伤害扣敌人生命值”时，settleDmg 以前把一次攻击的伤害按比例一口气扣下去，
  主目标在打到一半时被消灭，剩下打它的段（弹射、随机单体）就打空了。游戏里弹射 / 随机单体的后续段会打到还在场的敌人。
  现在：主目标的“单体段”先打（扣到 0 为止），随机单体 / 弹射的剩余部分转给还在场的其他敌人（均分；打死了再往下转，最多 6 轮；有分阶段生命值的敌人照收）。
  只对随机单体（rnd）和弹射（tg 0）这部分；指定单体的段在目标消灭后仍然浪费（游戏里也是），群攻每个敌人各算各的不变。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 335
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('''        if (Array.isArray(d.tw) && d.tw.length) { for (const [id, sh] of d.tw) { const z = byId[id] && !byId[id].gone ? byId[id] : main; hurtEnemy(z, d.total * sh, killer); } return; }   // 按每个敌人分到的比例
        const per = d.total / d.mult;
        if (d.tg === 3) { for (const z of [main, ...others]) hurtEnemy(z, per * num(d.v), killer); hurtEnemy(main, per * num(d.rnd), killer); return; }
        hurtEnemy(main, per * (num(d.v) + num(d.rnd)), killer);''',
'''        // 随机单体 / 弹射：先打 z0（扣到 0 为止），剩下的转给还在场的其他敌人（均分，打死了再往下转；有分阶段生命值的照收）（tv 335）
        const spill = (z0, amt) => { if (!(amt > 1e-9)) return; let left = amt;
          if (z0 && !z0.gone && z0.ehx > 0) { const c0 = Math.max(0, z0.ehc); if (z0.phs || left < c0) { hurtEnemy(z0, left, killer); return; } hurtEnemy(z0, c0, killer); left -= c0; if (!z0.gone) { hurtEnemy(z0, left, killer); return; } }
          let R = U.filter(z => z.kind === "enemy" && !z.gone && z.ehx > 0 && z !== z0);
          for (let k = 0; k < 6 && left > 1e-6 && R.length; k++) { const a = left / R.length; let sp = 0; const nx = []; for (const z of R) { if (z.gone) continue; const cap = Math.max(0, z.ehc); if (R.length > 1 && !z.phs && a >= cap) { hurtEnemy(z, cap, killer); sp += a - cap; } else { hurtEnemy(z, a, killer); if (!z.gone) nx.push(z); } } left = sp; R = nx; }
        };
        const rnd0 = num(d.rnd), v0 = num(d.v), rF = d.tg === 0 ? 1 : rnd0 > 0 && v0 + rnd0 > 0 ? rnd0 / (v0 + rnd0) : 0;
        if (Array.isArray(d.tw) && d.tw.length) { let rp = 0, z1 = null; d.tw.forEach(([id, sh], i) => { const z = byId[id] && !byId[id].gone ? byId[id] : main; let a = d.total * sh; if (i === 0 && rF > 0) { rp = a * rF; a -= rp; z1 = z; } if (a > 1e-9) hurtEnemy(z, a, killer); }); if (rp > 0) spill(z1, rp); return; }   // 按每个敌人分到的比例；主目标那份里随机单体 / 弹射的部分会转移
        const per = d.total / d.mult;
        if (d.tg === 3) { for (const z of [main, ...others]) hurtEnemy(z, per * num(d.v), killer); spill(main, per * num(d.rnd)); return; }
        if (d.tg === 0) spill(main, per * (num(d.v) + num(d.rnd)));
        else { hurtEnemy(main, per * num(d.v), killer); spill(main, per * num(d.rnd)); }''')
log = """<li><b>2026-12-11（差异清单第 203 批）：tv 335（tools/fix335.py）</b>。开了“我方伤害扣敌人生命值”时，一次攻击里的弹射 / 随机单体段：主目标被打死后，剩下的伤害转给还在场的其他敌人（均分，打死了再往下转）；以前整次攻击一口气扣在主目标上，主目标中途被消灭后剩下的段就打空了。指定单体的段在目标消灭后仍然浪费（游戏里也是），群攻每个敌人各算各的不变。<b>对已有配置</b>：只影响开了扣敌人生命值的方案：有弹射 / 随机单体伤害的角色打多个敌人时，敌人会更早被消灭；没开扣血时完全不变。</li>"""
record = "2026-12-11（差异清单第 203 批）：tv 335（tools/fix335.py）。settleDmg 弹射 / 随机单体溢出转移 spill。"
F.finish('差异清单第 203 批（弹射 / 随机单体溢出转给其他敌人）', log, record)
print('done', TV)
