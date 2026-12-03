"""tv 230（2026-12-03）：差异清单第 104 批
开拓者•记忆：迷迷充能满 100% 时立即行动，“下一次行动”对指定队友施放【我会！帮你！】使其行动提前 100%：
以前在充能满的那一刻（cnt）就给队友拉条（近似）。改成充能满时给开拓者记状态【迷迷充能满】，迷迷那次行动后（ally aw sm + ns）再给队友拉条 100%、移除状态。

用法：python3 tools/fix230.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 230
F = Fix(sys.argv[1], TV, sys.argv[2])
for cid in (8007, 8008):
    if cid not in F.C: continue
    c = F.C[cid]; L = c['eff']
    k = [i for i, e in enumerate(L) if e['n'] == '忆灵技：迷迷下一次行动对指定队友施放我会！帮你！，行动提前 100%（按充满时近似）']
    if not k: continue
    i = k[0]; OLD = L[i]['n']
    NA = '忆灵天赋：充能满时记下【迷迷充能满】（迷迷这次行动施放【我会！帮你！】）'
    NB = '忆灵技：迷迷充能满后的那次行动对指定队友施放我会！帮你！，行动提前 100%'
    NC = '忆灵技：施放【我会！帮你！】后移除【迷迷充能满】'
    L[i:i + 1] = [{'y': 'state', 't': 'cnt', 'tg': 'self', 'sn': '迷迷充能满', 'v': 1, 'd': 0, 'n': NA},
                  {'y': 'advance', 't': 'ally', 'aw': 'sm', 'ns': '迷迷充能满', 'tg': '$ally', 'v': 100, 'n': NB},
                  {'y': 'state', 't': 'ally', 'aw': 'sm', 'ns': '迷迷充能满', 'tg': 'self', 'sn': '迷迷充能满', 'v': 0, 'n': NC}]
    F.touch(cid); fx = F.FIX[str(cid)]; fx['drop'].append(OLD); fx['trig'][OLD] = 'cnt'; fx['map'][OLD] = NB; fx['add'] += [NA, NB, NC]; fx['keep'] = 1
    print('ok', cid)
log = """<li><b>2026-12-03（差异清单第 104 批）：tv 230（tools/fix230.py）</b>。开拓者•记忆：迷迷充能满后，【我会！帮你！】给队友的行动提前 100% 改在迷迷那次行动时给（以前在充能满的那一刻就给，近似）。<b>对已有配置</b>：队友被拉条的时机稍晚一点（行动轴可能变）。</li>"""
record = """2026-12-03（差异清单第 104 批）：tv 230（tools/fix230.py）。迷迷帮你在迷迷行动时拉条。"""
F.finish('差异清单第 104 批（迷迷帮你时机）', log, record)
print('done tv', TV)
