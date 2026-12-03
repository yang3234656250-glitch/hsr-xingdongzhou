"""tv 269（2026-12-03）：差异清单第 143 批
椒丘终结技结界“敌方目标……行动时有 60% 的基础概率被施加1层【烬煨】，结界存在期间该效果最多触发6次，且每个敌方目标每回合只能触发1次。椒丘每次施放终结技时重置触发次数。结界持续3回合，自身每回合开始时结界持续回合数减1”：以前没做。
基础概率按命中算（差异清单规则）。加：计数【结界次数】（开大设为 6）、状态【椒丘结界】（开大获得，3 回合，椒丘回合开始 −1）、
敌方回合开始时（eturn）有【椒丘结界】时消耗 1 次计数给这个敌人（evt）挂 1 层【烬煨】（同天赋那组，E1 多 1 层）。
没做：行迹炙香（敌人进场按最高层数）、E6。

用法：python3 tools/fix269.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 269
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
d = S['121803']; assert '结界存在期间该效果最多触发#5[i]次' in d['desc'] and d['params'][0][4] == 6 and d['params'][0][3] == 3
c = F.C[1218]; L = c['eff']
assert 'cnt' not in c
c['cnt'] = {'n': '结界次数', 'at': 0}
tal = [e for e in L if e['y'] == 'dot' and e['t'] == 'ult' and e['tg'] == 'ehit'][0]
SN = '椒丘结界'
N1 = '终结技：开启结界（3 回合，椒丘每回合开始时 −1）'
N2 = '终结技：重置结界触发次数（6 次）'
N3 = '终结技结界：敌方目标行动（回合开始）时被施加 1 层【烬煨】（60% 基础概率按命中算；结界期间最多 6 次）'
new = [{'y': 'state', 't': 'ult', 'tg': 'self', 'sn': SN, 'v': 1, 'd': 3, 'ts': 'start', 'n': N1},
       {'y': 'count', 't': 'ult', 'tg': 'self', 'm': 'set', 'v': 6, 'n': N2},
       dict(tal, t='eturn', tg='evt', ns=SN, uc=1, n=N3)]
i = L.index(tal) + 1; L[i:i] = new
F.touch(1218, set={'cntName': '结界次数', 'cntAt': 0}); F.FIX['1218']['add'] += [N1, N2, N3]
log = """<li><b>2026-12-03（差异清单第 143 批）：tv 269（tools/fix269.py）</b>。椒丘终结技结界：结界期间（3 回合，椒丘回合开始时 −1）敌人每次行动被施加 1 层【烬煨】，每次开大最多 6 次（60% 基础概率按命中算）。卡片多了计数【结界次数】。行迹炙香（敌人进场按最高层数）还没做。<b>对已有配置</b>：椒丘开大后烬煨层数更高，持续伤害变多。</li>"""
record = """2026-12-03（差异清单第 143 批）：tv 269（tools/fix269.py）。椒丘结界烬煨。"""
F.finish('差异清单第 143 批（椒丘结界）', log, record)
print('done tv', TV)
