"""tv 206（2026-12-03）：差异清单第 80 批
阿格莱雅 E2（140202）“当阿格莱雅或衣匠行动时，使阿格莱雅与衣匠造成的伤害无视目标14%的防御力，该效果最多叠加3层，持续至除自身与衣匠以外的任意单位主动施放技能时”：
以前是一条默认关的叠满 42%。改成按行动叠层：阿格莱雅回合开始（turn，或额外回合）/ 衣匠回合开始（smTurn sk garment）时给阿格莱雅和衣匠各 +14%（st 3，bk e2）；
其他角色（不含召唤物）行动后（ally aw oc）或施放终结技（aUlt）时清掉（clr）。叠层在这次行动的伤害快照之前，所以这次行动就吃到。

用法：python3 tools/fix206.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 206
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['140202']['desc'] == '当阿格莱雅或衣匠行动时，使阿格莱雅与衣匠造成的伤害无视目标14%的防御力，该效果最多叠加3层，持续至除自身与衣匠以外的任意单位主动施放技能时。'
c = F.C[1402]; e2 = [x for x in c['eid'] if x['r'] == 2][0]; assert len(e2['eff']) == 1 and e2['eff'][0]['v'] == 42
B = {'y': 'dbuf', 'm': 'defIg', 'v': 14, 'st': 3, 'd': 0, 'bk': 'e2'}
e2['eff'] = [
    dict(B, t='turn', o='xturn', tg='self', n='E2：阿格莱雅行动时，阿格莱雅无视防御 +14%（最多 3 层）'),
    dict(B, t='turn', o='xturn', tg='sm:garment', n='E2：阿格莱雅行动时，衣匠无视防御 +14%（最多 3 层）'),
    dict(B, t='smTurn', sk='garment', tg='self', n='E2：衣匠行动时，阿格莱雅无视防御 +14%（最多 3 层）'),
    dict(B, t='smTurn', sk='garment', tg='sm:garment', n='E2：衣匠行动时，衣匠无视防御 +14%（最多 3 层）'),
    {'y': 'dbuf', 't': 'ally', 'o': 'aUlt', 'aw': 'oc', 'tg': 'self', 'm': 'defIg', 'v': 0, 'clr': 1, 'd': 0, 'bk': 'e2', 'n': 'E2：除阿格莱雅与衣匠以外的单位施放技能时，无视防御的叠层清掉'},
]
F.touch(1402)
log = """<li><b>2026-12-03（差异清单第 80 批）：tv 206（tools/fix206.py）</b>。阿格莱雅 2 魂按原文叠层：阿格莱雅或衣匠每次行动，两人无视防御各 +14%（最多 3 层，这次行动就吃到），其他角色行动或开大时清掉。以前是一条默认关的叠满 42%。<b>对已有配置</b>：2 魂以上的阿格莱雅自动生效（不用再手动开），只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 80 批）：tv 206（tools/fix206.py）。阿格莱雅 E2 defIg 叠层 + clr。"""
F.finish('差异清单第 80 批（阿格莱雅 2 魂叠层）', log, record)
print('done tv', TV)
