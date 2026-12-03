"""tv 282（2026-12-03）：差异清单第 156 批
赛飞儿天赋“【老主顾】受到我方其他目标攻击后，赛飞儿立即对【老主顾】发动追加攻击”：以前队友任何攻击都触发。
【老主顾】按第一个敌人（主目标；原文是最新战技 / 终结技的主目标，没有时生命上限最高的敌人）：追加攻击加条件 hfe（tv 281，击中了第一个敌人）。

用法：python3 tools/fix282.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 282
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1406]; L = c['eff']
e = [x for x in L if x['y'] == 'fua' and x['t'] == 'atk'][0]
OLD = e['n']; NEW = '天赋：老主顾（按第一个敌人）受到其他队友攻击后追加攻击（每回合 1 次，赛飞儿回合开始重置）'
e['hfe'] = 1; e['n'] = NEW
F.touch(1406); fx = F.FIX['1406']; fx['drop'].append(OLD); fx['trig'][OLD] = 'atk'; fx['map'][OLD] = NEW; fx['add'].append(NEW)
log = """<li><b>2026-12-03（差异清单第 156 批）：tv 282（tools/fix282.py）</b>。赛飞儿天赋：只有队友的攻击打到【老主顾】（按第一个敌人）时才发动追加攻击（以前队友任何攻击都算）。单个敌人时不变。</li>"""
record = """2026-12-03（差异清单第 156 批）：tv 282（tools/fix282.py）。赛飞儿老主顾 hfe。"""
F.finish('差异清单第 156 批（赛飞儿老主顾）', log, record)
print('done tv', TV)
