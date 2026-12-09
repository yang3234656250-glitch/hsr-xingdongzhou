"""tv 316（2026-12-09）：差异清单第 186 批
- 真珠【深度学习】做成状态（记在真珠身上，充能型 ts chg）：终结技获得 3 点、秘技进战 2 点（跟秘技一样默认关）；施放强化普攻后（行动后）−1，减到 0 马上结束（ce）。
- E6“【深度学习】时我方全体全属性抗性穿透 +20%”：以前按终结技后 3 回合近似，现在跟着【深度学习】（bk st:深度学习，状态结束时移除；秘技进战的深度学习也算）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 316
F = Fix(sys.argv[1], TV, sys.argv[2])
C = F.C[1503]; new = []
for e in C['eff']:
    e = dict(e); new.append(e)
    if e['y'] == 'force' and e['t'] == 'ult':
        new.append({"y": "state", "t": "ult", "tg": "self", "sn": "深度学习", "v": 3, "ts": "chg", "ce": 1, "n": "终结技【深度学习】：获得【深度学习】（3 点充能；施放强化普攻后消耗 1 点，行动后没有充能就结束）"})
        new.append({"y": "state", "t": "ally", "aw": "self", "aa": ["ebasic"], "tg": "self", "sn": "深度学习", "v": -1, "ts": "chg", "ce": 1, "n": "【深度学习】：施放强化普攻后消耗 1 点充能，没有充能就结束"})
    if e['y'] == 'force' and e['t'] == 'start':
        new.append({"y": "state", "t": "start", "tg": "self", "sn": "深度学习", "v": 2, "ts": "chg", "ce": 1, "off": 1, "n": "秘技凝润珠光，复刻真迹：进战获得【深度学习】（2 点充能；用了秘技再启用）"})
F.rebuild(1503, new)
E6 = F.eid(1503, 6)['eff']; n = 0
for e in E6:
    if e['y'] == 'dbuf' and e['m'] == 'resPen':
        e['bk'] = 'st:深度学习'; e['d'] = 0; e['ns'] = '深度学习'; e['n'] = 'E6：【深度学习】时我方全体全属性抗性穿透 +20%（跟着【深度学习】结束）'; n += 1
assert n >= 1, n
E6.append({"y": "dbuf", "t": "start", "tg": "team", "m": "resPen", "v": 20, "d": 0, "bk": "st:深度学习", "ns": "深度学习", "n": "E6：秘技进战的【深度学习】同样全属性抗性穿透 +20%"})
log = """<li><b>2026-12-09（差异清单第 186 批）：tv 316（tools/fix316.py）</b>。真珠【深度学习】做成状态：终结技 3 点充能、秘技进战 2 点（默认关），施放强化普攻后消耗 1 点，没有充能就结束。E6 全体抗性穿透 +20% 跟着【深度学习】（以前按终结技后 3 回合近似），秘技进战的也算。<b>对已有配置</b>：真珠 6 魂的伤害会变（取决于强化普攻用了几次）。</li>"""
record = "2026-12-09（差异清单第 186 批）：tv 316（tools/fix316.py）。真珠深度学习状态 + E6 跟状态。"
F.finish('差异清单第 186 批（真珠深度学习）', log, record)
print('done', TV, n)
