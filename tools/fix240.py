"""tv 240（2026-12-03）：差异清单第 114 批
希儿【强化版】天赋（1110204）“施放普攻、战技、终结技消灭敌方目标时立即获得1个额外回合并进入增幅状态”：以前追加攻击 / 持续伤害消灭也算。
settleDmg 结算持续伤害类记录时 killK = "d"（终结技键的直接伤害仍 "u"、其他直接伤害 "a"）；新条件 kac（字段 killAct）= kill 只算 killK 是 a / u（行动、终结技）。
希儿天赋三条（额外回合、增幅、割裂）加 kac。“在【再现】的额外回合中消灭不生效”仍没判断。

用法：python3 tools/fix240.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 240
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['1110204']['desc'].startswith('施放普攻、战技、终结技消灭敌方目标时')
c = F.C[1102]; n = 0
for e in c['eff']:
    if e['t'] == 'kill' and (e.get('bk') in ('zf', 'gl') or e['y'] == 'extra'): e['kac'] = 1; n += 1
assert n == 3
F.touch(1102)
F.rep('killK = r.sup === "u" ? "u" : "a"; try { go(one(r, () => dotDmgOf(r, w)), r.uid, byId[r.en]); }',
      'killK = r.sup === "u" ? "u" : r.sup || r.fixed || r.swq ? "a" : "d"; try { go(one(r, () => dotDmgOf(r, w)), r.uid, byId[r.en]); }')
F.rep('          if (kind === "kill" && e.killF && killK !== "f") continue;',
      '          if (kind === "kill" && e.killF && killK !== "f") continue;\n'
      '          if (kind === "kill" && e.killAct && killK != null && killK !== "a" && killK !== "u") continue;   // 只算普攻 / 战技 / 终结技消灭（希儿，tv 240）')
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.kac) e.killAct = 1;')
log = """<li><b>2026-12-03（差异清单第 114 批）：tv 240（tools/fix240.py）</b>。希儿【强化版】天赋“施放普攻、战技、终结技消灭敌人时”获得额外回合和增幅：追加攻击、持续伤害消灭的不再触发（开了“我方伤害扣敌人生命值”时）。“【再现】的额外回合中消灭不生效”还没判断。<b>对已有配置</b>：只影响开了扣敌人生命值的配置。</li>"""
record = """2026-12-03（差异清单第 114 批）：tv 240（tools/fix240.py）。killK d + 条件 kac；希儿天赋。"""
F.finish('差异清单第 114 批（希儿天赋消灭来源）', log, record)
print('done tv', TV)
