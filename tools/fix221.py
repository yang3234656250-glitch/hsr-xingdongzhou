"""tv 221（2026-12-03）：差异清单第 95 批
昔涟献予「大地」之诗（1141525）“对丹恒•腾荒施放时，使龙灵行动提前100%，并使龙灵下一次行动时获得丹恒•腾荒终结技的强化效果……不消耗丹恒•腾荒终结技的强化次数”：
以前没做。新条件 evtp（字段 evTpl）= 事件对象（成为技能目标时 tgd 的施放者）是这个模板。丹恒•腾荒卡上加两条 t tgd evtp 1415：
【龙灵】行动提前 100%；终结技强化次数 +1（下一次龙灵行动按强化，消耗的就是这 1 次 = 不消耗原有次数）。
没做：护盾 150%、“龙灵下 3 次攻击造成同袍护盾量 40% 的附加伤害”（护盾量没进伤害层）。

用法：python3 tools/fix221.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 221
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '对丹恒•腾荒施放时，使龙灵行动提前100%，并使龙灵下一次行动时获得丹恒•腾荒终结技的强化效果' in S['1141525']['desc']
c = F.C[1414]; L = c['eff']
up = [e for e in L if e['y'] == 'count' and e['t'] == 'ult'][0]
NA = '昔涟献予「大地」之诗：昔涟对丹恒•腾荒施放终结技时，【龙灵】行动提前 100%'
NB = '昔涟献予「大地」之诗：同时【龙灵】下一次行动获得终结技的强化效果（强化次数 +1，不消耗原有次数）'
L += [{'y': 'advance', 't': 'tgd', 'evtp': 1415, 'tg': 'sm:long', 'v': 100, 'n': NA},
      {'y': 'count', 't': 'tgd', 'evtp': 1415, 'tg': 'self', 'v': 1, 'n': NB}]
F.touch(1414); F.FIX['1414']['add'] += [NA, NB]
F.rep('      if (eff.evSt) {', '      if (eff.evTpl != null && !(evTarget && String(tidOf(evTarget)) === String(eff.evTpl))) return;   // 事件对象是这个模板（昔涟对丹恒•腾荒施放，tv 221）\n      if (eff.evSt) {')
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.evtp != null) e.evTpl = x.evtp;')
log = """<li><b>2026-12-03（差异清单第 95 批）：tv 221（tools/fix221.py）</b>。昔涟献予「大地」之诗“对丹恒•腾荒施放时，龙灵行动提前 100%，龙灵下一次行动获得终结技的强化效果（不消耗强化次数）”：昔涟开大目标选丹恒•腾荒时生效。新条件“事件对象是某个角色”。护盾 150% 和“龙灵下 3 次攻击按同袍护盾量的附加伤害”还没做。<b>对已有配置</b>：昔涟开大目标是丹恒•腾荒的配置，龙灵会提前行动并多一次强化行动（行动轴会变）。</li>"""
record = """2026-12-03（差异清单第 95 批）：tv 221（tools/fix221.py）。条件 evtp；昔涟大地之诗对丹恒•腾荒施放。"""
F.finish('差异清单第 95 批（昔涟献予大地之诗）', log, record)
print('done tv', TV)
