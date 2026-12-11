"""tv 338（2026-12-11，用户定：弹射 / 随机单体怎么分）
- 用户：“弹射技能如果有可以选主目标的就第一段打主目标，剩下均分，没有主目标就全部均分”。
  以前弹射（DMG tg 0）整段算在主目标上（tv 335 起主目标死了才往外转）。现在 dmgCalc 的多目标加权（tw）：
  · 有指定主目标的弹射（官方原文“对指定敌方单体造成……并额外造成 N 次伤害，每次对敌方随机单体”）：第一段给主目标，其余段数在在场敌人里均分。
    表 BF（每次几段）：瓦尔特【强化版】战技 5、艾丝妲战技 5、桑博战技 5、那刻夏战技 5、开拓者•同谐战技 5（8005 / 8006）、米沙终结技 = 3 + 当时的段数计数（最多 10）。
  · 没有主目标的弹射（神君、雪衣 / 砂金 / 大丽花追加攻击、卡厄斯兰那、银狼LV.999、开拓者•欢愉欢愉技等）和所有“随机单体”段（DMG rnd）：全部在在场敌人里均分。
  tw 每项多一个“均分部分”的份额；settleDmg 对这部分按在场敌人均分（打死了接着转给其他在场的，tv 335 的 spill）。多目标的防御 / 抗性 / 易伤 / 韧性加权也跟着这个分法算（总伤害按各敌人的乘区加权）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 338
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('    if (EA && EA.ord && EA.ord.length > 1 && (nAll > 1 || nAdj > 0 || spread) && !e.dot && !e.brk) {',
      '    // 弹射 / 随机单体的分法（tv 338，用户定）：有指定主目标的弹射第一段打主目标、其余均分；没有主目标的弹射和所有随机单体段全部均分\n'
      '    const BF = { "1004": { s: 5 }, "1009": { s: 5 }, "1108": { s: 5 }, "1405": { s: 5 }, "8005": { s: 5 }, "8006": { s: 5 }, "1312": { u: "oc" } }, bf0 = (BF[tidOf(u)] || {})[e.key];\n'
      '    const fF = e.tg === 0 ? (bf0 === "oc" ? 1 / Math.max(1, Math.min(10, 3 + num(rec && rec.oc))) : bf0 ? 1 / bf0 : 0) : 1, rW = spread ? 0 : num(e.rnd) + (e.tg === 0 ? num(e.v) * (1 - fF) : 0);\n'
      '    if (EA && EA.ord && EA.ord.length > 1 && (nAll > 1 || nAdj > 0 || spread || rW > 0) && !e.dot && !e.brk) {')
F.rep('      EA.ord.forEach((id, i) => { const w = spread ? (num(e.v) + num(e.rnd)) / EA.ord.length : i === 0 ? e.v + e.rnd : e.tg === 3 ? e.v : e.tg === 2 ? (i <= nAdj ? e.adj : 0) : e.tg === 4 ? e.adj : 0; if (w > 0) W.push([id, w, gOf(id, i)]); });',
      '      const rE = rW / EA.ord.length;   // 每个在场敌人均分到的随机 / 弹射部分\n'
      '      EA.ord.forEach((id, i) => { const w0 = spread ? (num(e.v) + num(e.rnd)) / EA.ord.length : i === 0 ? (e.tg === 0 ? num(e.v) * fF : num(e.v)) : e.tg === 3 ? e.v : e.tg === 2 ? (i <= nAdj ? e.adj : 0) : e.tg === 4 ? e.adj : 0, w = num(w0) + rE; if (w > 0) W.push([id, w, gOf(id, i), rE]); });')
F.rep('      if (sw > 0 && sg > 0 && g0 > 0) { adjF = sg / (sw * g0); tw = W.map(x => [x[0], x[1] * x[2] / sg]); }',
      '      if (sw > 0 && sg > 0 && g0 > 0) { adjF = sg / (sw * g0); tw = W.map(x => [x[0], x[1] * x[2] / sg, num(x[3]) * x[2] / sg]); }   // 第 3 项 = 其中均分（随机 / 弹射）部分的份额')
F.rep('        const rnd0 = num(d.rnd), v0 = num(d.v), rF = d.tg === 0 ? 1 : rnd0 > 0 && v0 + rnd0 > 0 ? rnd0 / (v0 + rnd0) : 0;\n'
      '        if (Array.isArray(d.tw) && d.tw.length) { let rp = 0, z1 = null; d.tw.forEach(([id, sh], i) => { const z = byId[id] && !byId[id].gone ? byId[id] : main; let a = d.total * sh; if (i === 0 && rF > 0) { rp = a * rF; a -= rp; z1 = z; } if (a > 1e-9) hurtEnemy(z, a, killer); }); if (rp > 0) spill(z1, rp); return; }   // 按每个敌人分到的比例；主目标那份里随机单体 / 弹射的部分会转移',
      '        if (Array.isArray(d.tw) && d.tw.length) { let rp = 0; for (const [id, sh, rs] of d.tw) { const z = byId[id] && !byId[id].gone ? byId[id] : main, a = d.total * (sh - num(rs)); rp += d.total * num(rs); if (a > 1e-9) hurtEnemy(z, a, killer); } if (rp > 0) spill(null, rp); return; }   // 按每个敌人分到的比例；均分（随机 / 弹射）部分在在场敌人里均分，打死了接着转（tv 338）')
log = """<li><b>2026-12-11：tv 338（tools/fix338.py）</b>。<b>按用户定的规则</b>：弹射技能如果有指定的主目标（原文“对指定敌方单体造成……并额外造成 N 次伤害”：瓦尔特、艾丝妲、桑博、那刻夏的战技，开拓者•同谐战技，米沙终结技），第一段打主目标、其余段数在场上敌人里均分；没有主目标的弹射（神君、雪衣 / 砂金 / 大丽花的追加攻击、卡厄斯兰那、银狼LV.999、开拓者•欢愉欢愉技等）和所有“随机单体”段全部均分。以前弹射整段算在主目标上。多目标伤害按各敌人的防御 / 抗性 / 易伤 / 韧性加权也按这个分法；开了扣敌人生命值时均分部分打死了会接着转给其他敌人。<b>对已有配置</b>：多个敌人时这些技能的伤害数字会因各敌人的减益 / 弱点不同而略变，开了扣血时敌人被消灭的先后会变；行动轴不变。</li>"""
record = "2026-12-11：tv 338（tools/fix338.py）。弹射：有主目标第一段打主目标其余均分（BF 表），其余全部均分；tw 第 3 项。"
F.finish('弹射 / 随机单体分法（用户定）', log, record)
print('done', TV)
