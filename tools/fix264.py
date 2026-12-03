"""tv 264（2026-12-03）：差异清单第 138 批
远坂凛天赋自在远坂流条件“若战技点小于等于3点或本次【回路连接】状态已主动施放5次【伪•螺旋剑】”：以前只判断战技点 ≤3。
onAction 记 u.skChain（正常回合的战技 = 1，紧接着的额外回合里每次战技 +1）；新字段 xc（e.orChain）：战技点条件不满足时，事件对象的 skChain ≥ N 也算满足。

用法：python3 tools/fix264.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 264
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert any('已主动施放5次' in v['desc'] or '已主动施放#' in v['desc'] for k, v in S.items() if k.startswith('1508'))
c = F.C[1508]; L = c['eff']
e = [x for x in L if x['y'] == 'fua' and x.get('xsp') == 3][0]
OLD = e['n']; NEW = '天赋自在远坂流：Archer 施放【伪•螺旋剑】攻击后，若战技点 ≤3 或本次回路连接已主动施放 5 次，远坂凛和 Archer 发动连携追加攻击（每回合 1 次，远坂凛回合结束时重置）'
e['xc'] = 5; e['n'] = NEW
F.touch(1508); fx = F.FIX['1508']; fx['drop'].append(OLD); fx['trig'][OLD] = 'aSk'; fx['map'][OLD] = NEW; fx['add'].append(NEW)
F.rep('if (x.xsp != null) e.maxSP = x.xsp;', 'if (x.xsp != null) e.maxSP = x.xsp; if (x.xc) e.orChain = x.xc;')
F.rep('if (eff.maxSP != null && eff.maxSP !== "" && sp > num(eff.maxSP)) return;', 'if (eff.maxSP != null && eff.maxSP !== "" && sp > num(eff.maxSP) && !(eff.orChain && evTarget && num(evTarget.skChain) >= num(eff.orChain))) return;   // 或：本次回路连接已主动施放 N 次（tv 264）')
F.rep('      if (k === "basic" && u) u.bN = num(u.bN) + 1;', '      if (k === "basic" && u) u.bN = num(u.bN) + 1;\n      if (k === "skill" && u) u.skChain = curRec && curRec.uid === u.id && curRec.extra ? num(u.skChain) + 1 : 1;   // 连续施放战技的次数（回路连接，tv 264）')
F.rep('lim = pw > 0 ? pw : Math.round(num(e.allyCap));\n          if (lim > 0 && (teamCnt[k] || 0) >= lim) continue;', 'lim = pw > 0 ? pw : Math.round(num(e.allyCap));\n          if (e.maxSP != null && e.maxSP !== "" && sp > num(e.maxSP) && !(e.orChain && num(who.skChain) >= num(e.orChain))) continue;   // 战技点条件不满足时不占每回合次数（tv 264）\n          if (lim > 0 && (teamCnt[k] || 0) >= lim) continue;')
log = """<li><b>2026-12-03（差异清单第 138 批）：tv 264（tools/fix264.py）</b>。远坂凛自在远坂流：条件加上“本次【回路连接】已主动施放 5 次【伪•螺旋剑】”（战技点 >3 时，Archer 第 5 次连续战技也触发连携追加攻击）；另外战技点条件不满足时不再占掉“每回合 1 次”（以前回路连接第一次战技时战技点 >3，这一回合后面战技点降到 ≤3 也不会再触发）。<b>对已有配置</b>：战技点多时连携追击可能多一次。</li>"""
record = """2026-12-03（差异清单第 138 批）：tv 264（tools/fix264.py）。字段 xc（orChain）、u.skChain；远坂凛。"""
F.finish('差异清单第 138 批（远坂凛 5 次）', log, record)
print('done tv', TV)
