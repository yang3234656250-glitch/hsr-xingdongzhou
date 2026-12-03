"""tv 207（2026-12-03）：差异清单第 81 批
新伤害增益属性 `eatk`（敌人攻击力降低 %，挂敌人身上，负面效果）：开了“敌人伤害扣我方生命值”时，eAtkOf 乘 (1 − 敌人身上 eatk 之和 / 100)。
加拉赫强化普攻【酒花奔涌】（130108）“并使目标攻击力降低15%，持续2回合”：t ebasic、tg ehit（单体 = 主目标）、eatk 15、d 2。

用法：python3 tools/fix207.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 207
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '并使目标攻击力降低#2[f1]%，持续#3[i]回合' in S['130108']['desc'] and S['130108']['params'][5][1:] == [0.15, 2]
c = F.C[1301]; L = c['eff']
i = [k for k, e in enumerate(L) if e['n'] == '【酒花奔涌】施放后，普攻恢复成普通普攻'][0]
NA = '强化普攻【酒花奔涌】：目标攻击力降低 15%，持续 2 回合（开了敌人伤害时让敌人打我方的伤害变低）'
L.insert(i, {'y': 'dbuf', 't': 'ebasic', 'tg': 'ehit', 'm': 'eatk', 'v': 15, 'd': 2, 'bk': 'jh', 'n': NA})
F.touch(1301); F.FIX['1301']['add'].append(NA)
F.rep('const onEnemy = ["vuln", "defRed", "resRed", "wkn"].includes(eff.mode)', 'const onEnemy = ["vuln", "defRed", "resRed", "wkn", "eatk"].includes(eff.mode)')
F.rep('const NEGST = ["vuln", "defRed", "resRed", "wkn"];', 'const NEGST = ["vuln", "defRed", "resRed", "wkn", "eatk"];')
F.rep('    const eAtkOf = en => { if (num(en.eatk) > 0) return num(en.eatk); const m = monOf(en); return m && m.a && MON.hl ? m.a * MON.hl[eLvOf(en) - 1][0] : 0; };',
      '    const eAtkOf = en => { const a0 = num(en.eatk) > 0 ? num(en.eatk) : (m => m && m.a && MON.hl ? m.a * MON.hl[eLvOf(en) - 1][0] : 0)(monOf(en)); const dn = dbSnap(en).reduce((p, x) => p + (x[0] === "eatk" ? num(x[2]) : 0), 0); return a0 * Math.max(0, 1 - dn / 100); };   // 敌人攻击力降低（dbuf eatk，tv 207）')
F.rep('["defRed", "敌人防御力降低"], ["resRed", "敌人抗性降低"]];', '["defRed", "敌人防御力降低"], ["resRed", "敌人抗性降低"], ["eatk", "敌人攻击力降低（敌人打我方的伤害）"]];')
log = """<li><b>2026-12-03（差异清单第 81 批）：tv 207（tools/fix207.py）</b>。加拉赫强化普攻【酒花奔涌】补上“目标攻击力降低 15%，持续 2 回合”。新的伤害增益类型“敌人攻击力降低”：开了“敌人伤害扣我方生命值”时，敌人打我方的伤害按它身上的攻击力降低减少（算负面效果）。<b>对已有配置</b>：只在开了敌人伤害时影响我方掉血。</li>"""
record = """2026-12-03（差异清单第 81 批）：tv 207（tools/fix207.py）。dbuf eatk；加拉赫酒花奔涌。"""
F.finish('差异清单第 81 批（加拉赫敌人攻击力降低）', log, record)
print('done tv', TV)
