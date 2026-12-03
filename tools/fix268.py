"""tv 268（2026-12-03）：差异清单第 142 批
砂金•戏浪固有行迹【欢愉万相★三赌牌局】（官方 151329；第 1 档 / 阿哈 2 魂档 = 速度 +15% / +25%、热意 +1 / +2、爽点 +1 / +2）：以前只在 notes。
“若只有星神★阿哈1位「欢愉」命途的队友，则纵享惊涛单人效果也会生效（页面 maxEl 1 已经是这样），且获得加强：我方全体速度提高、队友施放攻击后额外获得热意和爽点”。
加 6 条（wxA 1 / 2 分档，maxEl 1）；新字段 mxa（e.maxElA）：欢愉万相期间数欢愉角色时不算星神★阿哈（1511），纵享惊涛原有的单人效果也加上 = 只有阿哈 1 位欢愉队友时升格后也生效：队友攻击后我方全体速度 +15% / +25%（同组刷新，升格期间一直有）、+1 / +2 热意、+1 / +2 笑点（爽点按笑点算）。

用法：python3 tools/fix268.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 268
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1513]; L = c['eff']
assert any('三赌牌局' in n or '只有星神★阿哈1位' in n for n in c['notes'])
add = []
for tier, sp, n in ((1, 15, 1), (2, 25, 2)):
    tag = '' if tier == 1 else '（阿哈 2 魂档）'
    add += [{'y': 'spd', 't': 'atk', 'aw': 'others', 'tg': 'allies', 'm': 'pct', 'v': sp, 'd': 0, 'bk': 'sdpj', 'wxa': tier, 'maxEl': 1, 'n': f'固有行迹三赌牌局{tag}：欢愉万相期间、只有砂金•戏浪 1 名欢愉角色时，我方全体速度 +{sp}%'},
            {'y': 'count', 't': 'atk', 'aw': 'others', 'tg': 'self', 'v': n, 'wxa': tier, 'maxEl': 1, 'n': f'固有行迹三赌牌局{tag}：队友施放攻击后额外 +{n} 热意'},
            {'y': 'punch', 't': 'atk', 'aw': 'others', 'tg': 'self', 'v': n, 'wxa': tier, 'maxEl': 1, 'n': f'固有行迹三赌牌局{tag}：队友施放攻击后额外 +{n} 爽点（按笑点算）'}]
for e in add: e['mxa'] = 1
F.touch(1513); fx = F.FIX['1513']
for e in L:
    if e.get('maxEl') == 1:
        e['mxa'] = 1; fx['drop'].append(e['n']); fx['trig'][e['n']] = e['t']; fx['map'][e['n']] = e['n']; fx['add'].append(e['n'])
L += add
F.rep('if (x.maxEl) e.maxEl = x.maxEl;', 'if (x.maxEl) e.maxEl = x.maxEl; if (x.mxa) e.maxElA = 1;')
F.rep('      if (eff.maxEl && elCount > eff.maxEl) return;', '      if (eff.maxEl && (eff.maxElA && wxActive() ? elCount - (U.some(z => z.kind === "ally" && !z.sm && z.elation && tidOf(z) === "1511") ? 1 : 0) : elCount) > eff.maxEl) return;   // maxElA：欢愉万相期间星神★阿哈不算（三赌牌局，tv 268）')
c['notes'] = [x for x in c['notes'] if '三赌牌局' not in x and '只有星神★阿哈1位' not in x]
fx['add'] += [e['n'] for e in add]
log = """<li><b>2026-12-03（差异清单第 142 批）：tv 268（tools/fix268.py）</b>。砂金•戏浪固有行迹【欢愉万相★三赌牌局】：欢愉万相（升格）期间、队里除星神★阿哈外只有砂金•戏浪 1 名欢愉角色时（纵享惊涛的单人效果这时也生效），队友攻击后我方全体速度 +15%（阿哈 2 魂 +25%），额外 +1（+2）热意和 +1（+2）爽点（按笑点算）。<b>对已有配置</b>：这类队伍升格后速度、笑点、热意都变多。</li>"""
record = """2026-12-03（差异清单第 142 批）：tv 268（tools/fix268.py）。砂金•戏浪三赌牌局。"""
F.finish('差异清单第 142 批（砂金•戏浪三赌牌局）', log, record)
print('done tv', TV)
