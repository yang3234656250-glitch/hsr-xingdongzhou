"""tv 281（2026-12-03）：差异清单第 155 批
真理医生终结技【智者的短见】“仅对真理医生终结技最新施放的目标生效”：以前队友任何攻击都触发追加攻击（按都打到该目标）。
新条件 hfe（e.hitFirst）：这次攻击击中的敌人里有第一个敌人（终结技主目标）才生效。单个敌人时不变。

用法：python3 tools/fix281.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 281
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1305]; L = c['eff']
e = [x for x in L if x['y'] == 'fua' and x['t'] == 'atk' and x.get('uc') == 1][0]
OLD = e['n']; NEW = '终结技：队友攻击击中持有【智者的短见】的目标（终结技主目标 = 第一个敌人）时，发动 1 次天赋的追加攻击（最多 2 次，施放终结技后重置）'
e['hfe'] = 1; e['n'] = NEW
F.touch(1305); fx = F.FIX['1305']; fx['drop'].append(OLD); fx['trig'][OLD] = 'atk'; fx['map'][OLD] = NEW; fx['add'].append(NEW)
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.hfe) e.hitFirst = 1;')
F.rep('      if (eff.hitMin && hitEns().length < num(eff.hitMin)) return false;', '      if (eff.hitMin && hitEns().length < num(eff.hitMin)) return false;\n      if (eff.hitFirst) { const e0 = U.find(z => z.kind === "enemy" && !z.gone); if (e0 && !hitEns().includes(e0)) return false; }   // 击中了第一个敌人（智者的短见，tv 281）')
F.rep('|| eff.eDef || eff.hitMin || eff.atkGt) {', '|| eff.eDef || eff.hitMin || eff.atkGt || eff.hitFirst) {')
log = """<li><b>2026-12-03（差异清单第 155 批）：tv 281（tools/fix281.py）</b>。真理医生【智者的短见】：只有队友攻击击中终结技的目标（第一个敌人）时才发动追加攻击（以前队友任何攻击都算）。单个敌人时不变。</li>"""
record = """2026-12-03（差异清单第 155 批）：tv 281（tools/fix281.py）。条件 hfe；真理医生智者的短见。"""
F.finish('差异清单第 155 批（智者的短见）', log, record)
print('done tv', TV)
