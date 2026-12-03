"""tv 200（2026-12-03）：差异清单第 74 批
桂乃芬天赋【吞火】（121004）“桂乃芬在场时，敌方受到的灼烧状态触发伤害后，有100%的基础概率陷入【吞火】状态，受到的伤害提高7%，持续3回合，最多叠加3层”；
E6（121006）“使【吞火】的可叠加层数增加1层”。以前是施放战技时直接给 ehit 叠满 21%（E6 另一条 +7.6%）。
改成 dotHit（dki 灼烧，任何人的灼烧都算，含终结技引爆、击破的灼烧）给受到伤害的那个敌人（evt）叠 1 层 7%（5 魂 7.6%），最多 3 层（ste [6, 4]），持续 3 回合。
秘技“4 次伤害各 100% 使目标陷入【吞火】”仍没做（随机单体）。

用法：python3 tools/fix200.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 200
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert S['121004']['params'][9] == [1, 0, 0, 0.07, 3, 3] and abs(S['121004']['params'][11][3] - 0.076) < 1e-9 and R['121006']['desc'] == '使【吞火】的可叠加层数增加1层。'
c = F.C[1210]; L = c['eff']
OLD = '天赋：灼烧触发伤害后【吞火】受到的伤害 +7%，最多 3 层（按叠满 21% 算），持续 3 回合'
i = [k for k, e in enumerate(L) if e['n'] == OLD]; assert len(i) == 1; i = i[0]
NEW = '天赋：敌方受到灼烧状态触发的伤害后陷入【吞火】：受到的伤害 +7%（5 魂 7.6%），持续 3 回合，最多 3 层（E6 4 层）'
L[i] = {'y': 'dbuf', 't': 'dotHit', 'dki': '灼烧', 'tg': 'evt', 'm': 'vuln', 'v': 7, 'lv': [5, 7.6], 'st': 3, 'ste': [6, 4], 'd': 3, 'bk': 'th', 'n': NEW}
e6 = [x for x in c['eid'] if x['r'] == 6][0]; assert len(e6['eff']) == 1 and e6['eff'][0]['bk'] == 'th6'
e6['eff'] = []; e6['notes'] = ['E6 徒手接子弹：【吞火】可叠加层数 +1（写在天赋那条的 4 层上限里）']
F.touch(1210)
fx = F.FIX['1210']; fx['drop'].append(OLD); fx['trig'][OLD] = 'skill'; fx['map'][OLD] = NEW; fx['add'].append(NEW)
log = """<li><b>2026-12-03（差异清单第 74 批）：tv 200（tools/fix200.py）</b>。桂乃芬天赋【吞火】按原文：敌人每受到一次灼烧触发的伤害（任何人的灼烧，含终结技引爆、击破灼烧）叠 1 层受到伤害 +7%（5 魂 7.6%），持续 3 回合，最多 3 层（6 魂 4 层），只给受到伤害的那个敌人；以前是施放战技时直接给被打的敌人叠满。秘技的 4 次【吞火】仍没做。<b>对已有配置</b>：只影响伤害显示，第一次灼烧结算之前没有【吞火】。</li>"""
record = """2026-12-03（差异清单第 74 批）：tv 200（tools/fix200.py）。桂乃芬吞火 dotHit 叠层，E6 改 ste。"""
F.finish('差异清单第 74 批（桂乃芬吞火）', log, record)
print('done tv', TV)
