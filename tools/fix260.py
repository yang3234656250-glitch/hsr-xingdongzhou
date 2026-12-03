"""tv 260（2026-12-03）：差异清单第 134 批
赛飞儿天赋记录值 + 终结技真实伤害：以前都没做。
终结技“对指定敌方单体造成等同于当前天赋记录值 25% 的真实伤害……总计等同于当前天赋记录值 75% 的真实伤害，由所有技能目标均分”= 合计记录值 100% 的真实伤害。
记录值 = 上一次赛飞儿终结技之后到这次终结技之前，我方所有行动 / 终结技（不含赛飞儿的终结技）的伤害合计 × 12%
  × E1 1.5 × 神行宝鞋（卡片速度 ≥140 ×1.5、≥170 ×2）；E6 另加赛飞儿追加攻击伤害的 16%，并返还上一次清空记录值的 20%。
XR 新 kind "cipher"（v = 记录值倍数）。近似：不分是不是【老主顾】（三百侠盗其他目标 8% 也按 12% 算）、不扣溢出伤害和真实伤害、持续伤害和击破伤害没算进记录。

用法：python3 tools/fix260.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 260
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert all(p[1] == 0.25 and p[2] == 0.75 for p in S['140603']['params']) and all(p[1] == 0.12 for p in S['140604']['params'])
F.xr(1406, [{'k': 'rec', 'n': '终结技：天赋记录值 25% + 75%（均分）的真实伤害（记录值 = 上次终结技后我方伤害合计 × 12%，E1 ×1.5、神行宝鞋按卡片速度 ×1.5 / ×2；E6 加追击 16% 和返还 20%；不分老主顾、没算持续伤害）',
             'on': ['u'], 'kind': 'cipher', 'v': [1.0]}])
F.rep('        if (r.kind === "true") amt = c.mainDmg * v;',
      '''        if (r.kind === "true") amt = c.mainDmg * v;
        else if (r.kind === "cipher") { const rv = cipherRec(o, rec); if (!(rv > 0)) continue; amt = rv * v; }   // 赛飞儿记录值的真实伤害（tv 260）''')
F.rep('  function riderDmg(u, e, rec, DB0, c) {',
      '''  function cipherRec(o, m) {   // 赛飞儿这次终结技时的天赋记录值（tv 260）
    if (!R_REF || !m || !o) return 0;
    const UM = (R_REF.ultMarks || []).filter(z => z.uid === o.id).sort((a, b) => a.t - b.t);
    const me = UM.find(z => Math.abs(z.t - m.t) < 1e-9 && (z === m || z.seq == null || m.seq == null || z.seq === m.seq)) || null; if (!me) return 0;
    if (me.__crec !== undefined) return me.__crec;
    me.__crec = 0;
    const i = UM.indexOf(me), prev = i > 0 ? UM[i - 1] : null, t0 = prev ? prev.t : -1, by = Object.fromEntries(allUnits().map(z => [z.id, z]));
    const inW = z => z.t > t0 + 1e-9 && z.t <= me.t + 1e-9 && !(prev && Math.abs(z.t - prev.t) < 1e-9);
    let sum = 0, fua = 0;
    for (const a of R_REF.actions || []) { if (!inW(a)) continue; const w = by[a.uid]; if (a.uid !== "aha" && !(w && w.kind === "ally")) continue; let d = null; try { d = a.uid === "aha" ? elationDmgOf(a) : dmgOf(a, w); } catch (e) { d = null; } if (d && d.total > 0) { sum += d.total; if (a.uid === o.id && a.fua) fua += d.total; } }
    for (const z of R_REF.ultMarks || []) { if (z.uid === o.id || !inW(z)) continue; const w = by[z.uid]; if (!w || w.kind !== "ally") continue; let d = null; try { d = ultDmgOf(z, w); } catch (e) { d = null; } if (d && d.total > 0) sum += d.total; }
    const sp = num(o.spd), mul = 0.12 * (num(o.eid) >= 1 ? 1.5 : 1) * (sp >= 170 ? 2 : sp >= 140 ? 1.5 : 1);
    let r = sum * mul + (num(o.eid) >= 6 ? fua * 0.16 * (num(o.eid) >= 1 ? 1.5 : 1) * (sp >= 170 ? 2 : sp >= 140 ? 1.5 : 1) + (prev ? 0.2 * cipherRec(o, prev) : 0) : 0);
    me.__crec = r; return r;
  }
  function riderDmg(u, e, rec, DB0, c) {''')
log = """<li><b>2026-12-03（差异清单第 134 批）：tv 260（tools/fix260.py）</b>。赛飞儿天赋记录值和终结技的真实伤害：记录值 = 上次终结技后我方伤害合计 × 12%（1 魂 ×1.5，神行宝鞋按卡片速度 ≥140 / ≥170 ×1.5 / ×2；6 魂加追加攻击伤害 16% 和返还上次 20%），终结技合计造成记录值 100% 的真实伤害（主目标 25% + 75% 均分）。近似：不分是不是【老主顾】、不扣溢出伤害，持续伤害 / 击破伤害没算进记录。<b>对已有配置</b>：有赛飞儿的队伍伤害变高。</li>"""
record = """2026-12-03（差异清单第 134 批）：tv 260（tools/fix260.py）。XR kind cipher；赛飞儿记录值。"""
F.finish('差异清单第 134 批（赛飞儿记录值）', log, record)
print('done tv', TV)
