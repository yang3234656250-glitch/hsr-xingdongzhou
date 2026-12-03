"""tv 261（2026-12-03）：差异清单第 135 批
知更鸟•晴歌 E1（151201）“「晴空乐手」会记录我方目标造成的非真实伤害的100%，施放忆灵技时对生命值最高的敌方目标额外造成记录伤害总额（11%+当前气氛值点数*0.1%）的真实伤害，随后清空记录值的50%”：以前没做。
memDmgOf 包装里加：晴空乐手（sm key band）每次行动 = 忆灵技，记录值 R = 上一次乐手行动后的我方行动 / 终结技伤害合计 + 上一次剩下的 50%；
额外真实伤害 = R × (11% + 气氛值 × 0.1%)（气氛值用行动时晴歌的计数 a.oc）。近似：不扣真实伤害、持续伤害 / 击破伤害没算进记录。

用法：python3 tools/fix261.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 261
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '额外造成记录伤害总额（11%+当前气氛值点数*0.1%）的真实伤害，随后清空记录值的50%' in R['151201']['desc']
F.rep('''    const r = memDmgOf0(a, u);
''', '''    const r = memDmgOf0(a, u);
    if (r && u && u.sm && u.sm.key === "band") { const o = allUnits().find(x => x.id === u.sm.owner); if (o && num(o.eid) >= 1 && String(tidOf(o)) === "1512") { const rv = bandRec(u, a); if (rv > 0) { const add = rv * (0.11 + num(a.oc) * 0.001); r.total += add; r.xr = r.xr || { sum: 0, parts: [] }; r.xr.parts.push({ n: `1 魂：晴空乐手记录值 ${Math.round(rv)} × ${fmt((0.11 + num(a.oc) * 0.001) * 100, 1)}% 的真实伤害`, amt: add }); r.xr.sum = num(r.xr.sum) + add; } } }   // tv 261
''')
F.rep('  function cipherRec(o, m) {', '''  function bandRec(u, a) {   // 知更鸟•晴歌 1 魂：晴空乐手这次施放忆灵技时的记录值（tv 261）
    if (!R_REF || !a) return 0;
    if (a.__brec !== undefined) return a.__brec;
    a.__brec = 0;
    const by = Object.fromEntries(allUnits().map(z => [z.id, z])), before = (z, w) => z.t < w.t - 1e-9 || (Math.abs(z.t - w.t) < 1e-9 && z.seq != null && w.seq != null && z.seq < w.seq);
    const mine = (R_REF.actions || []).filter(x => x.uid === u.id && x !== a && before(x, a)); const prev = mine.length ? mine[mine.length - 1] : null;
    const inW = z => before(z, a) && (!prev || before(prev, z));
    let sum = 0;
    for (const x of R_REF.actions || []) { if (x === a || x.uid === "aha" || !inW(x)) continue; const w = by[x.uid]; if (!w || w.kind !== "ally") continue; let d = null; try { d = dmgOf(x, w); } catch (e) { d = null; } if (d && d.total > 0) sum += d.total; }
    for (const z of R_REF.ultMarks || []) { if (!(z.t < a.t - 1e-9) || (prev && !(z.t > prev.t - 1e-9))) continue; const w = by[z.uid]; if (!w || w.kind !== "ally") continue; let d = null; try { d = ultDmgOf(z, w); } catch (e) { d = null; } if (d && d.total > 0) sum += d.total; }
    const r = sum + (prev ? 0.5 * bandRec(u, prev) : 0);
    a.__brec = r; return r;
  }
  function cipherRec(o, m) {''')
log = """<li><b>2026-12-03（差异清单第 135 批）：tv 261（tools/fix261.py）</b>。知更鸟•晴歌 1 魂：晴空乐手记录我方造成的伤害，每次施放忆灵技额外造成记录值 ×（11% + 气氛值 × 0.1%）的真实伤害，随后记录值清掉一半。近似：没扣真实伤害，持续伤害 / 击破伤害没算进记录。<b>对已有配置</b>：1 魂以上晴歌的队伍伤害变高。</li>"""
record = """2026-12-03（差异清单第 135 批）：tv 261（tools/fix261.py）。知更鸟•晴歌 E1 记录值（bandRec）。"""
F.finish('差异清单第 135 批（知更鸟•晴歌 1 魂）', log, record)
print('done tv', TV)
