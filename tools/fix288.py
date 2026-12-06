"""tv 288（2026-12-06）：差异清单第 161 批
昔涟献予「岁月」之诗“「长夜」施放【迷梦，流失，如露】时造成的伤害提高 18%”：以前按「长夜」所有攻击算（sc m）。
增益范围改成 sc "mm"（dmgCalc 的普通范围不认它）；memDmgOf 的长夜分支施放迷梦（忆质 ≥16）时把 sc mm 的增伤按和其他增伤相加折进倍率（写法同死龙西风的驻足）。

用法：python3 tools/fix288.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 288
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1413]; L = c['eff']
e = [x for x in L if x.get('bk') == 'yue'][0]
OLD = e['n']; NEW = '忆灵技献予「岁月」之诗：「长夜」施放【迷梦，流失，如露】时造成的伤害 +18%'
e['sc'] = 'mm'; e['n'] = NEW
F.touch(1413); fx = F.FIX['1413']; fx['drop'].append(OLD); fx['trig'][OLD] = 'smOn'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('      if (c >= sp.need) { e = { v: pv(sp.mv) * c, adj: pv(sp.madj) * c, tg: 4 }; name = `${sp.n2}（${c} 点忆质）`; }',
      '      if (c >= sp.need) { e = { v: pv(sp.mv) * c, adj: pv(sp.madj) * c, tg: 4 }; name = `${sp.n2}（${c} 点忆质）`;\n'
      '        const Y = (a.db || []).reduce((p, x) => p + (x[0] === "dmg" && x[1] === "mm" ? num(x[2]) : 0), 0);   // 只对迷梦的增伤（献予「岁月」之诗，tv 288）：和其他增伤相加，折进倍率\n'
      '        if (Y > 0) { const B = num(o.dmg) + dsum(a.db, "dmg", "m"), f = (1 + (B + Y) / 100) / (1 + B / 100); e.v *= f; e.adj *= f; name += `（迷梦增伤 +${fmt(Y, 1)}%）`; } }')
log = """<li><b>2026-12-06（差异清单第 161 批）：tv 288（tools/fix288.py）</b>。昔涟献予「岁月」之诗“「长夜」施放【迷梦，流失，如露】时造成的伤害 +18%”：只算迷梦（忆质 ≥16 时那一下），平常的【追忆，蹁跹，如雨】不再吃到（以前按「长夜」所有攻击算）。<b>对已有配置</b>：昔涟对长夜月施放过此诗的队伍，「长夜」平常攻击的伤害变低。</li>"""
record = """2026-12-06（差异清单第 161 批）：tv 288（tools/fix288.py）。献予「岁月」之诗只算迷梦（sc mm）。"""
F.finish('差异清单第 161 批（献予「岁月」之诗）', log, record)
print('done tv', TV)
