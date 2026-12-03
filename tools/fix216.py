"""tv 216（2026-12-03）：差异清单第 90 批
三月七（巡猎）战技（122402）：【师父】为「智识」「毁灭」「巡猎」「记忆」「欢愉」时，“每当施放普攻或造成1段强化普攻的伤害时，额外造成等同于三月七 20% 攻击力的基于【师父】属性的附加伤害”：
XR 以前没有 1224。新 XR 字段 skPath（师父 = skPickAt 战技最新目标，命途在列表里才算）、elSk（附加伤害属性 = 师父的属性，走 xEl 的抗性 / 增伤处理）。
两行：普攻 1 段 20%（3 魂 22%）；强化普攻按初始 3 段 60%（66%）（终结技“下一次强化普攻初始段数 +2”和随机多出的段没算）。

用法：python3 tools/fix216.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 216
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['122402']['params'][9] == [0.1, 0.2, 1] and S['122402']['params'][11][1] == 0.22 and S['122408']['params'][9][3] == 3
P = ['智识', '毁灭', '巡猎', '记忆', '欢愉']
assert '1224' not in F.XR
F.XR['1224'] = [
    {'k': 'sf', 'n': '战技【师父】：师父为智识 / 毁灭 / 巡猎 / 记忆 / 欢愉时，普攻额外造成 20% 攻击力（3 魂 22%）基于师父属性的附加伤害', 'on': ['b'], 'st': 'atk', 'v': [0.2, 0.22], 'lk': 's', 'skPath': P, 'elSk': 1},
    {'k': 'sf2', 'n': '战技【师父】：同上，强化普攻每段 20%（按初始 3 段 60%；终结技 +2 段和随机多出的段没算）', 'on': ['b2'], 'st': 'atk', 'v': [0.6, 0.66], 'lk': 's', 'skPath': P, 'elSk': 1},
]
F.rep('        const pk = r.pickEl || r.pickSt ? pickAt(o, rec) : null;',
      '        let rEl = r.el;\n'
      '        if (r.skPath) { const M0 = skPickAt(o, rec), T5 = M0 ? tplOf(M0) : null; if (!T5 || !r.skPath.includes(T5.path)) continue; if (r.elSk) rEl = ({ Physical: "物", Fire: "火", Ice: "冰", Thunder: "雷", Lightning: "雷", Wind: "风", Quantum: "量", Imaginary: "虚" })[T5.elem] || r.el; }   // 战技目标（三月七【师父】）的命途 / 属性（tv 216）\n'
      '        const pk = r.pickEl || r.pickSt ? pickAt(o, rec) : null;')
F.rep('const xEl = r.el && r.el !== c.el1;', 'const xEl = rEl && rEl !== c.el1;')
F.rep('(xEl ? c.resMEl(r.el, !!r.rnd) : c.resM)', '(xEl ? c.resMEl(rEl, !!r.rnd) : c.resM)')
log = """<li><b>2026-12-03（差异清单第 90 批）：tv 216（tools/fix216.py）</b>。三月七（巡猎）战技【师父】：师父是智识 / 毁灭 / 巡猎 / 记忆 / 欢愉命途时，三月七普攻额外 20% 攻击力（3 魂 22%）、强化普攻每段 20%（按初始 3 段）的附加伤害，属性跟师父（师父 = 卡片上“每次战技目标”选的队友）。终结技“下一次强化普攻初始段数 +2”和随机多出的段还没算。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 90 批）：tv 216（tools/fix216.py）。XR skPath / elSk；三月七巡猎师父附加伤害。"""
F.finish('差异清单第 90 批（三月七巡猎师父附加伤害）', log, record)
print('done tv', TV)
