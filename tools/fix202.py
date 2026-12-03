"""tv 202（2026-12-03）：差异清单第 76 批
玲可天赋（111004）“施放战技或终结技时……若该目标持有【求生反应】，则持续治疗效果额外回复等同于玲可 4.5% 生命上限 +120 的生命值”：
以前只有战技那条带额外部分（hx）；终结技给全体的持续治疗对持有【求生反应】的目标没有。加一条 t ult、tg st:求生反应、ho 2、hx 1（写法同战技那条）。

用法：python3 tools/fix202.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 202
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '施放战技或终结技时' in S['111004']['desc'] and S['111004']['params'][9] == [2, 0.036, 96, 0.045, 120]
c = F.C[1110]; L = c['eff']
src = [e for e in L if e['n'] == '天赋：目标持有【求生反应】（2 回合）时，持续治疗额外回复这么多（并在同一次治疗里）'][0]
i = [k for k, e in enumerate(L) if e['n'] == '天赋：施放终结技时我方全体获得持续治疗，每回合开始时回复，持续 3 回合（含行迹 +1）'][0]
NA = '天赋：施放终结技时，持有【求生反应】的目标的持续治疗额外回复这么多（并在同一次治疗里）'
L.insert(i + 1, dict(src, t='ult', tg='st:求生反应', n=NA))
F.touch(1110); F.FIX['1110']['add'].append(NA)
log = """<li><b>2026-12-03（差异清单第 76 批）：tv 202（tools/fix202.py）</b>。玲可终结技给的持续治疗，对持有【求生反应】的目标也额外回复 4.5% 生命上限 +120（5 魂 4.8% +133.5），和战技那条一样；以前只有战技有。<b>对已有配置</b>：玲可开大后【求生反应】目标的持续治疗量变多。</li>"""
record = """2026-12-03（差异清单第 76 批）：tv 202（tools/fix202.py）。玲可终结技求生反应额外持续治疗。"""
F.finish('差异清单第 76 批（玲可终结技求生反应）', log, record)
print('done tv', TV)
