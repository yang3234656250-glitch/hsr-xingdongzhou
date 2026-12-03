"""tv 199（2026-12-03）：差异清单第 73 批
镜流【强化版】行迹霜魄（11212103）“获得【朔望】时若已达到上限，镜流下一次攻击无视目标 25% 的防御力”：以前没做。
在每条获得【朔望】的效果（无罅飞光、终结技、累计 20 次受伤、秘技）前面各加一条同触发、同条件的伤害增益：
defIg 25、nx "a"（下一次攻击后移除）、needCnt 4（朔望上限，6 魂 5：lv [6, 25] + lx {needCnt: [4, 5]}）——
排在获得【朔望】之前，所以判断的是获得前是否已满。秘技那条跟秘技一样默认关。

用法：python3 tools/fix199.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 199
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert T['11212103']['desc'] == '获得【朔望】时若已达到上限，镜流下一次攻击无视目标#1[i]%的防御力。' and T['11212103']['params'][0][0] == 0.25
c = F.C[1212]; L = c['eff']; assert c['cnt']['max'] == 4 and c['cnt']['lm'] == [6, 5]
src = ['【强化版】战技无罅飞光：获得 1 层【朔望】', '【强化版】终结技：攻击结束后获得 1 层【朔望】',
       '【强化版】天赋：我方目标累计受到伤害或消耗生命值 20 次后获得 1 层【朔望】', '秘技古镜照神：进入战斗后获得 1 层【朔望】（用了秘技再启用；冻结没做）']
tag = ['无罅飞光', '终结技', '累计受伤', '秘技']
add = []
for n, tg in zip(src, tag):
    i = [k for k, e in enumerate(L) if e['n'] == n]; assert len(i) == 1, n; i = i[0]
    g = L[i]; d = {k: v for k, v in g.items() if k in ('t', 'aw', 'au', 'aa', 'ns', 'ew', 'nth', 'off')}
    nn = f'【强化版】行迹霜魄：获得【朔望】时已达上限（{tg}），下一次攻击无视目标 25% 防御力'
    d.update({'y': 'dbuf', 'tg': 'self', 'm': 'defIg', 'v': 25, 'nx': 'a', 'd': 0, 'bk': 'sp', 'nc': 4, 'lv': [6, 25], 'lx': {'needCnt': [4, 5]}, 'n': nn})
    L.insert(i, d); add.append(nn)
F.touch(1212)
F.FIX['1212']['add'] += add
log = """<li><b>2026-12-03（差异清单第 73 批）：tv 199（tools/fix199.py）</b>。镜流【强化版】行迹霜魄“获得【朔望】时若已达到上限，下一次攻击无视目标 25% 的防御力”补上了：每条获得【朔望】的效果前面各加一条，获得时【朔望】已满（4 层，6 魂 5 层）就给自己挂上无视防御 25%，下一次攻击后移除。<b>对已有配置</b>：镜流卡片多 4 条效果（秘技那条跟秘技一样默认关）；只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 73 批）：tv 199（tools/fix199.py）。镜流霜魄 defIg 25 nx a nc 4（E6 5）。"""
F.finish('差异清单第 73 批（镜流霜魄）', log, record)
print('done tv', TV)
