"""tv 242（2026-12-03）：差异清单第 116 批
风堇忆灵天赋（1140903）“小伊卡施放技能后使自身所有持续效果持续回合数减1”：小伊卡不上行动序列，身上的天赋增伤（+80%，持续 2 回合）以前按风堇的回合计时。
召唤物模板新字段 xtk：这个召唤物的额外回合行动后，对它身上按自己回合计的增益（count own）−1 回合（endTurn）。
小伊卡 sm 加 xtk；天赋增伤改 cnt own（持续 2 次小伊卡行动）。

用法：python3 tools/fix242.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 242
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '小伊卡施放技能后使自身所有持续效果持续回合数减1' in S['1140903']['desc']
c = F.C[1409]; sm = [m for m in c['sm'] if m['k'] == 'ika'][0]; sm['xtk'] = 1
e = [x for x in c['eff'] if x.get('bk') == 'tal' and x['y'] == 'dbuf'][0]
OLD = e['n']; NEW = '天赋：风堇或小伊卡提供治疗时，小伊卡造成的伤害 +80%，持续 2 回合（按小伊卡施放技能计），最多 3 层（按“为队友提供治疗后”算）'
e['cnt'] = 'own'; e['n'] = NEW
F.touch(1409); fx = F.FIX['1409']; fx['drop'].append(OLD); fx['trig'][OLD] = 'hgive'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('        allyAct(u, false);\n        settle();\n        clearConv();\n        rec.poolD = pool; rec.scoreD = sw.score;   // 显示用',
      '        allyAct(u, false);\n        if (u.sm && (smDef(u) || {}).xtk) endTurn(u);   // 召唤物额外回合行动后，按自己回合计的增益 −1（小伊卡，tv 242）\n        settle();\n        clearConv();\n        rec.poolD = pool; rec.scoreD = sw.score;   // 显示用')
log = """<li><b>2026-12-03（差异清单第 116 批）：tv 242（tools/fix242.py）</b>。风堇忆灵天赋“小伊卡施放技能后使自身所有持续效果持续回合数减 1”：小伊卡身上的天赋增伤（+80%，持续 2 回合）改成按小伊卡施放技能计时（以前按风堇的回合）。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 116 批）：tv 242（tools/fix242.py）。召唤物 sm.xtk；小伊卡天赋增伤 cnt own。"""
F.finish('差异清单第 116 批（小伊卡持续效果）', log, record)
print('done tv', TV)
