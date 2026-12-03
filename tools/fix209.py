"""tv 209（2026-12-03）：差异清单第 83 批
托帕 E1（111201）“陷入【负债证明】状态下的敌方目标受到追加攻击时，将会陷入【被执行】状态，单次攻击内最多生效1次。【被执行】使敌方目标受到的追加攻击的暴击伤害提高25%，最多叠加2层”：
以前是一条进战就叠满 2 层、对所有敌人的追加攻击都生效。改成：我方任意追加攻击后（aFua aw all），这次击中了带托帕【负债证明】的敌人（hbk fz）就叠 1 层（st 2，bk e1）；
增益只对【负债证明】的目标生效（ec.ebk "fz:dvuln"）。“【负债证明】被移除时【被执行】也移除”：换目标后旧层数仍留着、但只对新的【负债证明】目标生效（没清零，存疑）。

用法：python3 tools/fix209.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 209
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '【被执行】使敌方目标受到的追加攻击的暴击伤害提高25%，最多叠加2层' in R['111201']['desc']
c = F.C[1112]; e1 = [x for x in c['eid'] if x['r'] == 1][0]; assert len(e1['eff']) == 1 and e1['eff'][0]['v'] == 50
e1['eff'] = [{'y': 'dbuf', 't': 'aFua', 'aw': 'all', 'hbk': 'fz', 'tg': 'team', 'm': 'cd', 'v': 25, 'st': 2, 'sc': 'f', 'd': 0, 'bk': 'e1', 'ec': {'ebk': 'fz:dvuln'},
              'n': 'E1：【负债证明】的敌人受到追加攻击后陷入【被执行】：受到的追加攻击暴伤 +25%，最多 2 层（只对【负债证明】的目标）'}]
F.touch(1112)
log = """<li><b>2026-12-03（差异清单第 83 批）：tv 209（tools/fix209.py）</b>。托帕 1 魂【被执行】按原文叠层：带【负债证明】的敌人每受到一次我方追加攻击叠 1 层“受到的追加攻击暴伤 +25%”（最多 2 层），只对【负债证明】的目标生效。以前进战就叠满 2 层、打谁都算。换【负债证明】目标时旧层数没清（存疑）。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 83 批）：tv 209（tools/fix209.py）。托帕 E1 被执行 aFua hbk fz 叠层 + ec.ebk。"""
F.finish('差异清单第 83 批（托帕 1 魂被执行）', log, record)
print('done tv', TV)
