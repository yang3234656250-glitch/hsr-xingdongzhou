"""tv 243（2026-12-03）：差异清单第 117 批
刃【强化版】E1（1120501）“强化普攻与终结技对指定敌方单体造成的伤害额外提高，提高数值等同于终结技累计已损失生命值的150%”：
终结技那半以前就有（DMG u 的 e1），强化普攻没有。annRec 给有 lossAcc 的角色的行动记录写 lost / lhm（这时的累计已损失生命值和生命上限）；
dmgCalc 里刃（1205）强化普攻（key b2）1 魂起主目标倍率 + 1.5 × lost / lhm（按生命上限折算，和终结技同一写法）。

用法：python3 tools/fix243.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 243
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['1120501']['desc'] == '强化普攻与终结技对指定敌方单体造成的伤害额外提高，提高数值等同于终结技累计已损失生命值的150%。'
F.rep('      rec.sts = a.st ? Object.keys(a.st).filter(k => a.st[k]) : [];\n      rec.ebk = ebkNow();',
      '      rec.sts = a.st ? Object.keys(a.st).filter(k => a.st[k]) : [];\n      if (tx(a).lossAcc) { rec.lost = num(a.lost); rec.lhm = hpNow(a); }   // 刃：这时的累计已损失生命值（1 魂强化普攻用，tv 243）\n      rec.ebk = ebkNow();')
F.rep('    if (tidOf(u) === "1014" && e.key === "s"',
      '    if (tidOf(u) === "1205" && e.key === "b2" && num(u.eid) >= 1 && rec && num(rec.lost) > 0 && num(rec.lhm) > 0 && num(e.v) > 0) e = Object.assign({}, e, { v: num(e.v) + 1.5 * num(rec.lost) / num(rec.lhm) });   // 刃 1 魂：强化普攻主目标 + 累计已损失生命值 150%（tv 243）\n'
      '    if (tidOf(u) === "1014" && e.key === "s"')
log = """<li><b>2026-12-03（差异清单第 117 批）：tv 243（tools/fix243.py）</b>。刃【强化版】1 魂“强化普攻与终结技对主目标的伤害额外提高累计已损失生命值的 150%”：强化普攻那半补上了（终结技以前就有）。<b>对已有配置</b>：只影响 1 魂以上刃的伤害显示。</li>"""
record = """2026-12-03（差异清单第 117 批）：tv 243（tools/fix243.py）。rec.lost / lhm；刃 E1 强化普攻。"""
F.finish('差异清单第 117 批（刃 1 魂强化普攻）', log, record)
print('done tv', TV)
