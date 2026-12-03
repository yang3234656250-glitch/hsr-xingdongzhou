"""tv 262（2026-12-03）：差异清单第 136 批
昔涟献予「诡计」之诗“【老主顾】的防御力降低20%，【老主顾】以外的敌方目标的防御力降低12%”：以前敌方全体 −20%。
老主顾按第一个敌人（主目标）：efirst −20%；新目标 erest（除第一个敌人外的敌人）−12%（3 魂按同比例 13.2%）。

用法：python3 tools/fix262.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 262
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1415]; L = c['eff']
e = [x for x in L if x.get('bk') == 'p_gj2'][0]
OLD = e['n']; NEW = '献予「诡计」之诗：【老主顾】（第一个敌人）防御力 −20%'
e['tg'] = 'efirst'; e['n'] = NEW
N2 = '献予「诡计」之诗：【老主顾】以外的敌方目标防御力 −12%'
L.insert(L.index(e) + 1, dict(e, tg='erest', v=12, lv=[3, 13.2], bk='p_gj3', n=N2))
F.touch(1415); fx = F.FIX['1415']
fx['drop'].append(OLD); fx['trig'][OLD] = 'ult'; fx['map'][OLD] = NEW; fx['add'] += [NEW, N2]
F.rep('(eff.target === "enemies" || !["efirst", "eadj", "ehit", "evt"].includes(eff.target)', '(eff.target === "enemies" || !["efirst", "eadj", "ehit", "evt", "erest"].includes(eff.target)')
F.rep('      if (target === "spath") {', '      if (target === "erest") return U.filter(u => u.kind === "enemy" && !u.gone).slice(1);   // 除第一个敌人外的敌人（老主顾以外，tv 262）\n      if (target === "spath") {')
log = """<li><b>2026-12-03（差异清单第 136 批）：tv 262（tools/fix262.py）</b>。昔涟献予「诡计」之诗：【老主顾】（按第一个敌人）防御力 −20%，其他敌人 −12%（以前全体 −20%）。<b>对已有配置</b>：多个敌人时打副目标的伤害略低。</li>"""
record = """2026-12-03（差异清单第 136 批）：tv 262（tools/fix262.py）。目标 erest；昔涟诡计之诗。"""
F.finish('差异清单第 136 批（昔涟诡计之诗）', log, record)
print('done tv', TV)
