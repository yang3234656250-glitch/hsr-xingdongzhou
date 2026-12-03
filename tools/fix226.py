"""tv 226（2026-12-03）：差异清单第 100 批
彦卿 E1（120901）“对冻结的敌方目标施放攻击后，额外造成 60% 攻击力的冰属性附加伤害”：XR e1 以前默认关（只能手动勾）。
edbAll() 多存 fz（每个敌人当时是否冻结）；XR 新字段 frzAny（主目标冻结时才算）。e1 加 frzAny、默认开。

用法：python3 tools/fix226.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 226
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '冻结' in R['120901']['desc'], R['120901']['desc']
e1 = [r for r in F.XR['1209'] if r['k'] == 'e1'][0]; assert e1.get('off') == 1
e1.pop('off'); e1['frzAny'] = 1; e1['n'] = 'E1：攻击冻结的敌人时 60% 攻击力附加伤害（按主目标当时是否冻结自动判断）'
F.rep('      return { ord: ens.map(z => z.id), m: Object.fromEntries(ens.map(z => [z.id, dbSnap(z)])),',
      '      return { ord: ens.map(z => z.id), fz: Object.fromEntries(ens.map(z => [z.id, !!z.frozen])), m: Object.fromEntries(ens.map(z => [z.id, dbSnap(z)])),')
F.rep('        if (r.slowAny) {', '        if (r.frzAny) { const A6 = rec && rec.eAll, mid6 = A6 && A6.ord ? A6.ord[0] : null; if (!(A6 && A6.fz && mid6 != null && A6.fz[mid6])) continue; }   // 主目标处于冻结（彦卿 E1，tv 226）\n        if (r.slowAny) {')
log = """<li><b>2026-12-03（差异清单第 100 批）：tv 226（tools/fix226.py）</b>。彦卿 1 魂“对冻结的敌人攻击后额外 60% 攻击力附加伤害”按主目标当时是否冻结自动判断、默认开（以前只能手动勾）。<b>对已有配置</b>：只影响伤害显示；手动勾过的照旧。</li>"""
record = """2026-12-03（差异清单第 100 批）：tv 226（tools/fix226.py）。edbAll.fz、XR frzAny；彦卿 E1。"""
F.finish('差异清单第 100 批（彦卿 1 魂冻结附加伤害）', log, record)
print('done tv', TV)
