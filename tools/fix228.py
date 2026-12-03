"""tv 228（2026-12-03）：差异清单第 102 批
昔涟 E2（141502）“每有1名不同的我方角色获得德谬歌忆灵技的增益效果，我方目标通过战技的结界造成的真实伤害倍率提高6%，最多提高24%”：
以前每次开大都 +6%（同一个人重复也算）。改成：开大时这次的目标身上还没有【德谬歌增益记录】才叠 1 层（ns "!德谬歌增益记录" + so pick），然后给目标挂上这个状态（d 0）。

用法：python3 tools/fix228.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 228
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '每有1名不同的我方角色获得德谬歌忆灵技的增益效果' in R['141502']['desc']
c = F.C[1415]; e2 = [x for x in c['eid'] if x['r'] == 2][0]; L = e2['eff']
i = [k for k, x in enumerate(L) if x.get('bk') == 'e2xtra'][0]
L[i] = dict(L[i], ns='!德谬歌增益记录', so='pick', n='E2 十三种光彩，倒映明天：每有 1 名不同的角色获得德谬歌忆灵技的增益（开大目标），结界的真实伤害倍率 +6%，最多 +24%')
L.insert(i + 1, {'y': 'state', 't': 'ult', 'tg': 'ultpick', 'sn': '德谬歌增益记录', 'v': 1, 'd': 0, 'n': 'E2：记下这名角色已经获得过德谬歌忆灵技的增益（同一个人只算一次）'})
F.touch(1415)
log = """<li><b>2026-12-03（差异清单第 102 批）：tv 228（tools/fix228.py）</b>。昔涟 2 魂“每有 1 名不同的角色获得德谬歌忆灵技的增益，结界真实伤害倍率 +6%（最多 24%）”按不同的开大目标叠层，同一个人重复开大不再叠（以前每次开大都 +6%）。<b>对已有配置</b>：只影响伤害显示；一直对同一个人开大的配置这条变低。</li>"""
record = """2026-12-03（差异清单第 102 批）：tv 228（tools/fix228.py）。昔涟 E2 按不同开大目标叠层。"""
F.finish('差异清单第 102 批（昔涟 2 魂不同目标）', log, record)
print('done tv', TV)
