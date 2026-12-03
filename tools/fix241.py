"""tv 241（2026-12-03）：差异清单第 115 批
希儿【强化版】天赋“若希儿在因天赋【再现】获得的额外回合中消灭敌方目标，此天赋不会生效”：
settleDmg 结算行动记录时记 killRec（和 goRec 同时）；带 kac 的 kill 效果：消灭来自持有者自己的、触发是 kill 的额外回合（rec.extra && why "kill"）时不生效。

用法：python3 tools/fix241.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 241
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '若希儿在因天赋【再现】获得的额外回合中消灭敌方目标，此天赋不会生效' in S['1110204']['desc']
F.rep('    let killK = null;', '    let killRec = null;   // 正在结算的行动记录（希儿【再现】额外回合，tv 241）\n    let killK = null;')
F.rep('goRec = x; try { go(one(x, () => dmgOf(x, w)), x.uid); } finally { goRec = null; }', 'goRec = x; killRec = x; try { go(one(x, () => dmgOf(x, w)), x.uid); } finally { goRec = null; killRec = null; }')
F.rep('          if (kind === "kill" && e.killAct && killK != null && killK !== "a" && killK !== "u") continue;',
      '          if (kind === "kill" && e.killAct && killK != null && killK !== "a" && killK !== "u") continue;\n'
      '          if (kind === "kill" && e.killAct && killRec && killRec.uid === u.id && killRec.extra && killRec.why === "kill") continue;   // 在自己因消灭获得的额外回合里消灭：不生效（希儿【再现】，tv 241）')
c = F.C[1102]; F.touch(1102)
log = """<li><b>2026-12-03（差异清单第 115 批）：tv 241（tools/fix241.py）</b>。希儿【强化版】天赋“在因【再现】获得的额外回合中消灭敌人，此天赋不会生效”：这个额外回合里消灭敌人不再给额外回合和增幅（开了“我方伤害扣敌人生命值”时）。<b>对已有配置</b>：只影响开了扣敌人生命值的配置。</li>"""
record = """2026-12-03（差异清单第 115 批）：tv 241（tools/fix241.py）。killRec；希儿再现额外回合消灭不生效。"""
F.finish('差异清单第 115 批（希儿再现额外回合）', log, record)
print('done tv', TV)
