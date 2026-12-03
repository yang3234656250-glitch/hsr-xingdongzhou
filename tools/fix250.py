"""tv 250（2026-12-03）：差异清单第 124 批
新手任务开始前（22000）“当装备者攻击防御力被降低的敌方目标后，恢复 4～8 点能量”：以前按千冶•刃结界（ns 无量忿怒 so team）近似，别的降防来源不算。
新效果条件 edf（e.eDef）：这次攻击击中的敌人里有身上带防御力降低（敌人增益 kind d、st defRed）的才生效。光锥去掉 ns / so，换成 edf。

用法：python3 tools/fix250.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 250
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['22000']
assert '当装备者攻击防御力被降低的敌方目标后' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
e = L[22000]['eff'][0]; assert e['y'] == 'energy'
e.pop('ns'); e.pop('so'); e['edf'] = 1
e['n'] = '新手任务开始前：攻击防御力被降低的敌人后恢复能量（按这次击中的敌人身上有没有防御力降低自动判断）'
F.rep('if (x.slowMin) e.slowMin = 1;', 'if (x.slowMin) e.slowMin = 1;\n      if (x.edf) e.eDef = 1;   // 击中的敌人有防御力降低（新手任务开始前，tv 250）')
F.rep('if (!eff.eWl && !eff.eDk && !eff.eBr && !eff.negMin && !eff.slowMin) return true;',
      'if (eff.eDef && !hitEns().some(z => (z.buffs || []).some(b => b.kind === "d" && b.st === "defRed" && num(b.v) > 0))) return false;   // 击中的敌人有防御力降低（tv 250）\n      if (!eff.eWl && !eff.eDk && !eff.eBr && !eff.negMin && !eff.slowMin) return true;')
log = """<li><b>2026-12-03（差异清单第 124 批）：tv 250（tools/fix250.py）</b>。光锥新手任务开始前“攻击防御力被降低的敌方目标后恢复能量”：按这次击中的敌人身上实际有没有防御力降低判断（佩拉、银狼、千冶•刃煞火缠身等都算；以前只认千冶•刃结界）。<b>对已有配置</b>：装备这把光锥的回能会变（行动轴可能变）。</li>"""
record = """2026-12-03（差异清单第 124 批）：tv 250（tools/fix250.py）。条件 edf；新手任务开始前。"""
F.finish('差异清单第 124 批（新手任务开始前）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 22000) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
