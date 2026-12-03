"""tv 214（2026-12-03）：差异清单第 88 批
火花固有行迹【欢愉万相★兔子戏法】（150129，[[0.15, 10, 1, 8, 0.5], [0.2, 10, 1, 12, 1.2]]）：
“当「欢愉」命途升格时，欢愉技的伤害倍率提高原倍率的 50%（第 2 档 120%），我方目标造成伤害时无视敌方目标 15%（20%）防御力”。
dmgCalc：这次记录在升格期间（rec.wx）且队里有火花时，我方所有伤害无视防御 +15%（星神★阿哈 2 魂时第 2 档 20%，和爻光 / 阿哈行迹同一判断）；
火花自己的欢愉技（key e）倍率 × 1.5（第 2 档 × 2.2）。“每 10 点【绝活共赏】【红红火火】额外爽点”没做（爽点没建模）。

用法：python3 tools/fix214.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 214
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['150129']['params'] == [[0.15, 10, 1, 8, 0.5], [0.2, 10, 1, 12, 1.2]]
F.rep('    if (tidOf(u) === "1310" && e.key === "s2"',
      '    const SPKw = rec && rec.wx ? S.units.find(x => x.kind === "ally" && !x.sm && tidOf(x) === "1501") : null, AHw = SPKw ? S.units.find(x => x.kind === "ally" && !x.sm && tidOf(x) === "1511") : null, spkT2 = !!(AHw && num(AHw.eid) >= 2);   // 火花固有行迹兔子戏法（升格期间，阿哈 2 魂第 2 档，tv 214）\n'
      '    if (SPKw && tidOf(u) === "1501" && e.key === "e" && num(e.v) > 0) e = Object.assign({}, e, { v: num(e.v) * (spkT2 ? 2.2 : 1.5) });\n'
      '    if (tidOf(u) === "1310" && e.key === "s2"')
F.rep('    { const co = DB0.reduce((p, x) => x[0] === "crO" ? Math.max(p, num(x[2])) : p, 0); if (co > 0 && cr > 100) cd += (cr - 100) * co; }',
      '    if (SPKw) defI += spkT2 ? 20 : 15;   // 兔子戏法：升格时我方目标造成伤害无视防御（tv 214）\n'
      '    { const co = DB0.reduce((p, x) => x[0] === "crO" ? Math.max(p, num(x[2])) : p, 0); if (co > 0 && cr > 100) cd += (cr - 100) * co; }')
F.rep('{ cr += num(u.eid) >= 2 ? 20 : 12; defI = num(u.eid) >= 2 ? 60 : 30; }', '{ cr += num(u.eid) >= 2 ? 20 : 12; defI += num(u.eid) >= 2 ? 60 : 30; }   // tv 214：以前是 =，会把其他无视防御盖掉')
log = """<li><b>2026-12-03（差异清单第 88 批）：tv 214（tools/fix214.py）</b>。火花固有行迹【欢愉万相★兔子戏法】：「欢愉」命途升格期间（和爻光 / 阿哈的固有行迹同一判断），我方所有伤害无视防御 +15%（星神★阿哈 2 魂时 20%），火花的欢愉技倍率 ×1.5（×2.2）。“每 10 点【绝活共赏】额外爽点”没做。另修：星神★阿哈固有行迹的无视防御以前会把她身上其他无视防御盖掉，改成相加。<b>对已有配置</b>：只影响有火花、并且有升格期间的队伍的伤害显示。</li>"""
record = """2026-12-03（差异清单第 88 批）：tv 214（tools/fix214.py）。火花兔子戏法 dmgCalc。"""
F.finish('差异清单第 88 批（火花兔子戏法）', log, record)
print('done tv', TV)
