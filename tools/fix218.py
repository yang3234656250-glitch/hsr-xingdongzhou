"""tv 218（2026-12-03）：差异清单第 92 批
丹恒•饮月 E6（121306）“我方其他角色施放终结技后，丹恒•饮月下一次施放【盘拏耀跃】时虚数属性抗性穿透提高20%，该效果最多叠加3层”：
以前施放后不清（说明里写着），加 nx ["b2"]（下一次强化普攻后移除）。仍默认关（tv 171 以前就是需要时启用；改成默认开，叠层按其他角色开大次数自动算）。
E1“每段攻击额外获得 1 层【亢心】”没做（亢心仍按满层手动开）。

用法：python3 tools/fix218.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 218
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['121306']['desc'] == '我方其他角色施放终结技后，丹恒•饮月下一次施放【盘拏耀跃】时虚数属性抗性穿透提高20%，该效果最多叠加3层。'
c = F.C[1213]; e6 = [x for x in c['eid'] if x['r'] == 6][0]['eff'][0]; assert e6['bk'] == 'e6' and 'nx' not in e6
e6['nx'] = ['b2']; e6.pop('off', None)
e6['n'] = 'E6：其他角色施放终结技后下一次盘拏耀跃虚数抗性穿透 +20%，最多 3 层（施放盘拏耀跃后清掉）'
F.touch(1213)
log = """<li><b>2026-12-03（差异清单第 92 批）：tv 218（tools/fix218.py）</b>。丹恒•饮月 6 魂“其他角色开大后下一次【盘拏耀跃】虚数抗性穿透 +20%（最多 3 层）”改成默认开、施放盘拏耀跃后清掉（以前默认关、施放后不清）。<b>对已有配置</b>：6 魂丹恒•饮月自动生效，只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 92 批）：tv 218（tools/fix218.py）。丹恒•饮月 E6 nx b2、默认开。"""
F.finish('差异清单第 92 批（丹恒•饮月 6 魂）', log, record)
print('done tv', TV)
