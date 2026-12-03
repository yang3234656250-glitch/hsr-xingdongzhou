"""tv 231（2026-12-03）：差异清单第 105 批
开拓者•记忆行迹袖珍的事诗“迷迷施放【坏人！麻烦！】时，立即获得5%充能”：以前迷迷任何行动都 +5%（含充能满后施放【我会！帮你！】那次）。
加 ns "!迷迷充能满"（tv 230 的状态），并挪到“移除【迷迷充能满】”那条前面（同一触发按列表顺序，先判断再移除）。

用法：python3 tools/fix231.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 231
F = Fix(sys.argv[1], TV, sys.argv[2])
for cid in (8007, 8008):
    c = F.C[cid]; L = c['eff']
    k = [i for i, e in enumerate(L) if e['n'] == '行迹袖珍的事诗：迷迷施放【坏人！麻烦！】时获得 5% 充能']
    assert len(k) == 1, cid
    e = L.pop(k[0]); OLD = e['n']
    NEW = '行迹袖珍的事诗：迷迷施放【坏人！麻烦！】时获得 5% 充能（施放【我会！帮你！】那次不算）'
    e = dict(e, ns='!迷迷充能满', n=NEW)
    j = [i for i, x in enumerate(L) if x['n'] == '忆灵技：施放【我会！帮你！】后移除【迷迷充能满】'][0]
    L.insert(j, e)
    F.touch(cid); fx = F.FIX[str(cid)]; fx['drop'].append(OLD); fx['trig'][OLD] = 'ally'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
log = """<li><b>2026-12-03（差异清单第 105 批）：tv 231（tools/fix231.py）</b>。开拓者•记忆行迹袖珍的事诗“迷迷施放【坏人！麻烦！】时 +5% 充能”：充能满后施放【我会！帮你！】的那次行动不再 +5%。<b>对已有配置</b>：迷迷下一轮充能少 5%，充满时间稍晚（行动轴可能变）。</li>"""
record = """2026-12-03（差异清单第 105 批）：tv 231（tools/fix231.py）。迷迷袖珍的事诗不算帮你那次。"""
F.finish('差异清单第 105 批（袖珍的事诗）', log, record)
print('done tv', TV)
