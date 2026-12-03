"""tv 235（2026-12-03）：差异清单第 109 批
敌人打我方时的“受到的伤害降低”（dbuf dr）带伤害条件 ec 时，以前按第一个敌人判断；现在 drOf(tg, 攻击者) 把攻击者当 ec 的 en（dbSnap(tg, en)），
“风化状态下的敌方目标对桑博造成的伤害降低15%”这类按攻击者判断。
① 桑博行迹加料（1108103）：dr 15，ec {dk: 风化}（攻击者身上有风化）。
② 波提欧战技（131502）“波提欧受到对方（【绝命对峙】的敌人）攻击时，受到的伤害提高15%”、E4（131504）“降低12%”（= +3%）：
   dr −15（E4 起 −3：xe 4 + 星魂里放 −3 的版本），ec {est: 嘲讽}（攻击者身上有波提欧给的嘲讽，即对峙目标），施放战技时挂、d 2。
（敌人那 30% / 12% 易伤仍对我方所有人生效，没区分来源。）

用法：python3 tools/fix235.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 235
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert T['1108103']['params'] == [[0.15]] and S['131502']['params'][9][1] == 0.15 and '受到的伤害提高效果降低12%' in R['131504']['desc']
c = F.C[1108]; NA = '行迹加料：风化状态下的敌人对桑博造成的伤害降低 15%（按攻击的敌人身上有没有风化）'
c['eff'].append({'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'dr', 'v': 15, 'd': 0, 'bk': 'jl', 'ec': {'dk': '风化'}, 'n': NA})
F.touch(1108); F.FIX['1108']['add'].append(NA)
c = F.C[1315]; L = c['eff']
i = [k for k, e in enumerate(L) if e.get('bk') == 'jm'][0]
NB = '战技：波提欧受到【绝命对峙】的敌人攻击时受到的伤害 +15%（按攻击的敌人身上有没有波提欧给的嘲讽）'
L.insert(i + 1, {'y': 'dbuf', 't': 'skill', 'tg': 'self', 'm': 'dr', 'v': -15, 'd': 2, 'bk': 'jmdr', 'xe': 4, 'ec': {'est': '嘲讽'}, 'n': NB})
e4 = [x for x in c['eid'] if x['r'] == 4][0]
e4['eff'].append({'y': 'dbuf', 't': 'skill', 'tg': 'self', 'm': 'dr', 'v': -3, 'd': 2, 'bk': 'jmdr', 'ec': {'est': '嘲讽'}, 'n': 'E4：波提欧受到【绝命对峙】的敌人攻击时受到的伤害提高效果降低 12%（= +3%）'})
F.touch(1315); F.FIX['1315']['add'].append(NB)
F.rep('    const drOf = tg => dbSnap(tg).reduce(', '    const drOf = (tg, by) => dbSnap(tg, by && by.kind === "enemy" ? by : undefined).reduce(')
F.rep('      d *= drOf(tg) * (src && src.kind === "enemy"', '      d *= drOf(tg, src) * (src && src.kind === "enemy"')
log = """<li><b>2026-12-03（差异清单第 109 批）：tv 235（tools/fix235.py）</b>。敌人打我方时，“受到的伤害降低”的条件改按攻击的那个敌人判断（以前按第一个敌人）。桑博行迹加料“风化状态下的敌人对桑博造成的伤害降低 15%”、波提欧战技“受到【绝命对峙】的敌人攻击时受到的伤害 +15%”（4 魂 +3%）补上了。<b>对已有配置</b>：只在开了“敌人伤害扣我方生命值”时影响我方掉血。</li>"""
record = """2026-12-03（差异清单第 109 批）：tv 235（tools/fix235.py）。drOf 按攻击者算 ec；桑博加料、波提欧对峙受伤 +15%。"""
F.finish('差异清单第 109 批（受到伤害按攻击者判断）', log, record)
print('done tv', TV)
