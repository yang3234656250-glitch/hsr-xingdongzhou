"""tv 212（2026-12-03）：差异清单第 86 批
① 真珠行迹洞察万物“防御力不低于2400时欢愉度+32%，之后每超过100点+3%，最多计入3600点”：按战斗中的防御力（dy + sbt）、每 100 点一档（stp 100），
   新字段 amn（DB 同名）= 属性低于这个数时整条不生效（以前低于 2400 也会按公式给正数）。
② 绯英天赋“欢愉度 = 暴击伤害的 20%”：按战斗中的暴击伤害（卡片 + 身上不限伤害类型的暴伤增益，dy + sbt）。dbAmt 的 srcBt 扩到 cr / cd。

用法：python3 tools/fix212.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 212
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
d = [v for k, v in T.items() if k.startswith('1503') and v.get('name') == '洞察万物'][0]
assert d['params'] == [[2400, 0.32, 100, 0.03, 3600, 0.2]], d
c = F.C[1503]; e = [x for x in c['eff'] if x.get('bk') == 'dong'][0]
OLD = e['n']; NEW = '行迹洞察万物：防御力 ≥2400 时欢愉度 +32%，之后每超过 100 点防御力 +3%，最多计入 3600 点（按战斗中的防御力，出手时重算）'
e.update({'dy': 1, 'sbt': 1, 'stp': 100, 'amn': 2400, 'n': NEW})
F.touch(1503); fx = F.FIX['1503']; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
c = F.C[1505]; e = [x for x in c['eff'] if x.get('bk') == 'qc'][0]
OLD = e['n']; NEW = '天赋：欢愉度 = 暴击伤害的 20%（按战斗中的暴击伤害，出手时重算）'
e.update({'dy': 1, 'sbt': 1, 'n': NEW})
F.touch(1505); fx = F.FIX['1505']; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('if ((k === "atk" || k === "def") && eff.srcBt && !dbAmtG) {',
      'if ((k === "cr" || k === "cd") && eff.srcBt && !dbAmtG) { dbAmtG = 1; try { x += dsum(dbSnap(o), k, ""); } finally { dbAmtG = 0; } }   // 战斗中的暴击率 / 暴伤（不限伤害类型的增益，绯英天赋，tv 212）\n'
      '        if (num(eff.amn) > 0 && x < num(eff.amn)) return 0;   // 属性低于门槛整条不生效（真珠洞察万物，tv 212）\n'
      '        if ((k === "atk" || k === "def") && eff.srcBt && !dbAmtG) {')
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.amn) e.amn = x.amn;')
log = """<li><b>2026-12-03（差异清单第 86 批）：tv 212（tools/fix212.py）</b>。真珠行迹洞察万物按战斗中的防御力算、每 100 点一档，防御力低于 2400 时不生效（以前低于 2400 也会给一点）；绯英天赋“欢愉度 = 暴击伤害的 20%”按战斗中的暴击伤害算。两条都在出手时重算。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 86 批）：tv 212（tools/fix212.py）。srcBt 扩到 cr / cd；新字段 amn；真珠洞察万物、绯英天赋。"""
F.finish('差异清单第 86 批（真珠洞察万物 / 绯英天赋按战斗属性）', log, record)
print('done tv', TV)
