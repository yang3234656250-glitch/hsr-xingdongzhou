"""tv 227（2026-12-03）：差异清单第 101 批
瓦尔特【强化版】天赋（1100404）“处于【失重】状态下的敌方目标防御力降低40%”：以前是终结技后给被打的敌人 2 回合（近似）。
改成终结技时给敌方全体挂一直有效（d 0）、带伤害条件 ec.est 失重（只在敌人身上有【失重】时生效，跟着状态走）。速度 −5% 仍按 2 回合（加速类没有状态条件）。

用法：python3 tools/fix227.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 227
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '处于【失重】状态下的敌方目标防御力降低#2[i]%' in S['1100404']['desc']
c = F.C[1004]; e = [x for x in c['eff'] if x.get('bk') == 'sz'][0]
OLD = e['n']; NEW = '【强化版】天赋：【失重】状态下的敌人防御力 −40%（跟着【失重】状态）'
e.update({'tg': 'enemies', 'd': 0, 'ec': {'est': '失重'}, 'n': NEW})
F.touch(1004); fx = F.FIX['1004']; fx['drop'].append(OLD); fx['trig'][OLD] = 'ult'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
log = """<li><b>2026-12-03（差异清单第 101 批）：tv 227（tools/fix227.py）</b>。瓦尔特【强化版】天赋“【失重】状态下的敌人防御力 −40%”跟着【失重】状态走（以前按终结技后 2 回合近似，且只给被打的敌人）。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 101 批）：tv 227（tools/fix227.py）。瓦尔特失重防御降低 ec est。"""
F.finish('差异清单第 101 批（瓦尔特失重防御降低）', log, record)
print('done tv', TV)
