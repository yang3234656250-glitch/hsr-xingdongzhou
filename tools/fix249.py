"""tv 249（2026-12-03）：差异清单第 123 批
愿虹光永驻天空（23042）“装备者施放普攻、战技和终结技时消耗我方全体……生命值，并使装备者的忆灵下一次攻击后额外对攻击目标造成1次等同于 250%～500% 生命值消耗总量的基于装备者的忆灵属性的附加伤害，随后清空生命值消耗总量”：以前附加伤害没算。
光锥两条消耗生命值效果加 ra（e.rainAcc）：实际损失累计到装备者 u.rainAcc；装备者的忆灵（有忆灵技伤害数据的）下一次行动记到 rec.rain 并清空。
memDmgOf 外包一层：rec.rain > 0 时加 生命值消耗总量 × 倍率（按叠影）× 这次忆灵攻击的增伤 / 暴击 / 防御 / 抗性 / 易伤 / 韧性区。

用法：python3 tools/fix249.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 249
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23042']
assert '额外对攻击目标造成1次等同于#6[f1]%生命值消耗总量' in R['desc']
P = [p[5] for p in R['params']]
L = {l['id']: l for l in F.DB['lcs']}
l = L[23042]
for e in l['eff']:
    if e['y'] == 'hpcost': e['ra'] = 1
    if e['y'] == 'dbuf' and 'rain' == e.get('bk'): e['n'] = e['n'].replace('（忆灵下一次攻击的附加伤害没算）', '')
F.rep('if (x.evtp != null) e.evTpl = x.evtp;', 'if (x.evtp != null) e.evTpl = x.evtp;\n      if (x.ra) e.rainAcc = 1;')
F.rep('            if (lost > 1e-6) fireEv("hpLoss", tg, lost);\n',
      '            if (lost > 1e-6 && eff.rainAcc && src) src.rainAcc = num(src.rainAcc) + lost;   // 愿虹光永驻天空：生命值消耗总量（tv 249）\n            if (lost > 1e-6) fireEv("hpLoss", tg, lost);\n')
F.rep('      if (o && a.sm.key === "ika") {',
      '      if (o && a.sm.mem && num(o.rainAcc) > 0 && (DMGX.mem[String(tidOf(o))] || {})[a.sm.key]) { rec.rain = o.rainAcc; rec.rainR = num(o.lcR, 1); o.rainAcc = 0; }   // 愿虹光永驻天空：忆灵这次攻击带上生命值消耗总量（tv 249）\n      if (o && a.sm.key === "ika") {')
F.rep('  function memDmgOf(a, u) {',
      '''  function memDmgOf(a, u) {   // 愿虹光永驻天空：忆灵攻击后按生命值消耗总量的附加伤害（tv 249）
    const r = memDmgOf0(a, u);
    if (r && r.total > 0 && num(a.rain) > 0) {
      const P = %s, add = num(a.rain) * P[Math.max(0, Math.min(4, num(a.rainR, 1) - 1))] * num(r.dmgM, 1) * num(r.critM, 1) * num(r.defM, 1) * num(r.resM, 1) * num(r.vulnM, 1) * num(r.toughM, 1);
      r.total += add; r.xr = r.xr || { sum: 0, parts: [] }; r.xr.parts.push({ n: `愿虹光永驻天空：生命值消耗总量 ${Math.round(a.rain)} 的附加伤害`, amt: add }); r.xr.sum = num(r.xr.sum) + add;
    }
    return r;
  }
  function memDmgOf0(a, u) {''' % json.dumps(P))
log = """<li><b>2026-12-03（差异清单第 123 批）：tv 249（tools/fix249.py）</b>。光锥愿虹光永驻天空：装备者普攻 / 战技 / 终结技消耗的生命值累计起来，忆灵下一次攻击后额外造成生命值消耗总量 250%～500% 的附加伤害（按忆灵这次攻击的增伤、暴击、防御、抗性、易伤区），随后清空。<b>对已有配置</b>：装备这把光锥的记忆角色伤害变高（要有生命数值才有累计）。</li>"""
record = """2026-12-03（差异清单第 123 批）：tv 249（tools/fix249.py）。愿虹光永驻天空忆灵附加伤害（e.rainAcc / rec.rain）。"""
F.finish('差异清单第 123 批（愿虹光永驻天空）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23042) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV, P)
