"""tv 220（2026-12-03）：差异清单第 94 批
昔涟 E6（141506）“德谬歌每次触发【献予「真我」之诗】施放【花与箭的舞曲】时，根据已触发次数：1次：德谬歌在场时，敌方全体目标的防御力降低20%”：
以前德谬歌一登场（smOn）就挂。改成：第一次触发【献予「真我」之诗】（故事满 3，t cnt）时挂上并给昔涟记状态【真我已触发】（d 0）；
之后德谬歌再次登场（smOn）时有这个状态才挂；德谬歌消失时照旧移除。

用法：python3 tools/fix220.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 220
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '1次：德谬歌在场时，敌方全体目标的防御力降低20%' in R['141506']['desc']
c = F.C[1415]; e6 = [x for x in c['eid'] if x['r'] == 6][0]; L = e6['eff']
i = [k for k, x in enumerate(L) if x.get('bk') == 'e6def' and x['t'] == 'smOn'][0]
base = dict(L[i])
L[i:i + 1] = [
    {'y': 'state', 't': 'cnt', 'tg': 'self', 'sn': '真我已触发', 'v': 1, 'd': 0, 'n': 'E6：记下献予「真我」之诗已经触发过（之后德谬歌在场时敌方防御力 −20%）'},
    dict(base, t='cnt', n='E6：第 1 次触发献予「真我」之诗起，德谬歌在场时敌方全体防御力 −20%'),
    dict(base, t='smOn', ns='真我已触发', n='E6：德谬歌再次登场时（献予「真我」之诗触发过）敌方全体防御力 −20%'),
]
e6['notes'] = []
F.touch(1415)
log = """<li><b>2026-12-03（差异清单第 94 批）：tv 220（tools/fix220.py）</b>。昔涟 6 魂“献予「真我」之诗触发 1 次后，德谬歌在场时敌方全体防御力 −20%”：改成第一次触发献予「真我」之诗（故事满 3）时才挂，之后德谬歌再登场时接着有；以前德谬歌一登场就有。<b>对已有配置</b>：只影响伤害显示，第一次献予「真我」之诗之前没有这 20%。</li>"""
record = """2026-12-03（差异清单第 94 批）：tv 220（tools/fix220.py）。昔涟 E6 防御降低从第一次真我之诗起。"""
F.finish('差异清单第 94 批（昔涟 6 魂防御降低时机）', log, record)
print('done tv', TV)
