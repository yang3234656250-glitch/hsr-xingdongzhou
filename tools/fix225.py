"""tv 225（2026-12-03）：差异清单第 99 批
新伤害条件 ec.frz：主目标（挂敌人的按那个敌人）处于冻结状态（en.frozen，击破冻结或技能冻结 frz）。
米沙行迹传冲（1312103）“对陷入冻结状态的敌方目标造成伤害时，暴击伤害提升30%”：以前默认关的常驻增益，改成 ec frz、默认开。

用法：python3 tools/fix225.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 225
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert T['1312103']['params'] == [[0.3]]
c = F.C[1312]; e = [x for x in c['eff'] if '传冲' in x['n']][0]
OLD = e['n']; NEW = '行迹传冲：对冻结的敌人暴击伤害 +30%（按目标当时是否冻结）'
e.pop('off', None); e['ec'] = {'frz': 1}; e['n'] = NEW
F.touch(1312); fx = F.FIX['1312']; fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['off0'] = fx.get('off0', []) + [OLD]
F.rep('c.dkSt == null && c.ebk == null) return f0;', 'c.dkSt == null && c.ebk == null && c.frz == null) return f0;')
F.rep('      if (c.ehp && !cmpP(ePct(en), c.ehp)) return 0;', '      if (c.frz && !en.frozen) return 0;   // 目标处于冻结（米沙传冲，tv 225）\n      if (c.ehp && !cmpP(ePct(en), c.ehp)) return 0;')
log = """<li><b>2026-12-03（差异清单第 99 批）：tv 225（tools/fix225.py）</b>。米沙行迹传冲“对冻结的敌人暴击伤害 +30%”按目标当时是否冻结自动判断、默认开（以前默认关、开了就一直有）。新伤害条件“目标处于冻结状态”。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 99 批）：tv 225（tools/fix225.py）。ec.frz；米沙传冲。"""
F.finish('差异清单第 99 批（米沙传冲）', log, record)
print('done tv', TV)
