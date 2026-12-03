"""tv 217（2026-12-03）：差异清单第 91 批
三月七（巡猎）终结技（122403）“使下一次强化普攻的初始段数增加2段”：以前强化普攻一律按初始 3 段。
模板加状态【段数+2】（终结技获得，施放强化普攻后解除，和“解除强化”同一时机）；dmgCalc 里 1224 的 b2 在这次行动开始时有这个状态（rec.sts）就 × 5 / 3；
XR 新字段 recSt（这次行动记录的状态里有它才算）：师父附加伤害多一行 +2 段（40% / 44%）。随机多出的段仍不算（概率）。

用法：python3 tools/fix217.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 217
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['122403']['params'][9][1] == 2 and '使下一次强化普攻的初始段数增加#2[i]段' in S['122403']['desc']
c = F.C[1224]; L = c['eff']
NA = '终结技：下一次强化普攻初始段数 +2（状态【段数+2】，施放强化普攻后解除；只影响伤害）'
NR = '天赋：施放强化普攻后【段数+2】解除'
i = [k for k, e in enumerate(L) if e['n'] == '天赋：施放强化普攻后解除强化'][0]
L.insert(i + 1, {'y': 'state', 't': 'ally', 'aw': 'self', 'aa': ['ebasic'], 'tg': 'self', 'sn': '段数+2', 'v': 0, 'n': NR})
L.append({'y': 'state', 't': 'ult', 'tg': 'self', 'sn': '段数+2', 'v': 1, 'd': 0, 'n': NA})
F.touch(1224); F.FIX['1224']['add'] += [NR, NA]
F.XR['1224'].append({'k': 'sf3', 'n': '战技【师父】：终结技后的强化普攻多 2 段，附加伤害再 +2 × 20%', 'on': ['b2'], 'st': 'atk', 'v': [0.4, 0.44], 'lk': 's', 'skPath': F.XR['1224'][0]['skPath'], 'elSk': 1, 'recSt': '段数+2'})
F.rep('        let rEl = r.el;\n', '        let rEl = r.el;\n        if (r.recSt && !(rec.sts || []).includes(r.recSt)) continue;   // 这次行动开始时有这个状态（tv 217）\n')
F.rep('    if (SPKw && tidOf(u) === "1501"', '    if (tidOf(u) === "1224" && e.key === "b2" && rec && (rec.sts || []).includes("段数+2") && num(e.v) > 0) e = Object.assign({}, e, { v: num(e.v) * 5 / 3 });   // 三月七（巡猎）终结技：下一次强化普攻初始段数 +2（tv 217）\n    if (SPKw && tidOf(u) === "1501"')
log = """<li><b>2026-12-03（差异清单第 91 批）：tv 217（tools/fix217.py）</b>。三月七（巡猎）终结技“下一次强化普攻的初始段数 +2”：终结技后获得【段数+2】，下一次强化普攻按 5 段算（伤害和师父附加伤害都按 5 段），施放后解除。随机多出的段仍不算。<b>对已有配置</b>：只影响伤害显示，卡片多 2 条效果。</li>"""
record = """2026-12-03（差异清单第 91 批）：tv 217（tools/fix217.py）。三月七巡猎终结技 +2 段；XR recSt。"""
F.finish('差异清单第 91 批（三月七巡猎终结技 +2 段）', log, record)
print('done tv', TV)
