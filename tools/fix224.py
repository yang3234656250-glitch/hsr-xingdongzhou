"""tv 224（2026-12-03）：差异清单第 98 批
技能造成的冻结（以前只有冰属性弱点击破的冻结）：持续伤害效果 dot 新字段 frz（DB 同名）= 挂上时同时让敌人陷入冻结（en.frozen，跳过下一个回合，和击破冻结同一套：
敌人回合开始先结算这次的冻结附加伤害，再跳过回合）。原文都是“基础概率”的，概率 < 100% 的默认关（概率规则）：
  三月七终结技（50%）、杰帕德战技（65%）关；三月七秘技、镜流秘技（100%，但秘技要用了才启用）关；
  米沙终结技首段（20% + 行迹释放 80% = 100%）默认开。冻结附加伤害：三月七 60%（3 魂 66%）/ 秘技 50%、杰帕德 60%（3 魂 66%）、
  镜流【强化版】秘技 80% 生命上限、米沙 30%（3 魂 32.4%）攻击力。彦卿天赋的冻结跟着它的概率追加攻击，没加。

用法：python3 tools/fix224.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 224
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['100103']['params'][9] == [1.5, 0.5, 1, 0.6] and S['110402']['params'][9] == [2, 0.65, 1, 0.6] and S['131203']['params'][9][3] == 0.3 and S['1121207']['params'][0][4] == 0.8 and S['100107']['params'][0] == [1, 1, 0.5]
def addfx(cid, eff):
    c = F.C[cid]; c['eff'].append(eff); F.touch(cid); F.FIX[str(cid)]['add'].append(eff['n'])
B = {'y': 'dot', 'dk': '冻结', 'frz': 1, 'd': 1, 'bk': 'frz'}
addfx(1001, dict(B, t='ult', tg='ehit', v=60, lv=[3, 66], off=1, n='终结技：受到攻击的敌人有 50% 基础概率陷入冻结 1 回合（每回合开始 60% 攻击力冰属性附加伤害，3 魂 66%；概率，需要时启用）'))
addfx(1001, dict(B, t='start', tg='efirst', v=50, off=1, bk='frzq', n='秘技冻人的瞬间：进入战斗后使敌方单体陷入冻结 1 回合（每回合开始 50% 攻击力附加伤害；用了秘技再启用）'))
addfx(1104, dict(B, t='skill', tg='ehit', v=60, lv=[5, 66], off=1, n='战技：65% 基础概率使目标陷入冻结 1 回合（每回合开始 60% 攻击力冰属性附加伤害；概率，需要时启用）'))
addfx(1212, dict(B, t='start', tg='enemies', v=80, ss='hp', off=1, bk='frzq', n='【强化版】秘技古镜照神：进入战斗后敌方目标陷入冻结 1 回合（每回合开始 80% 生命上限冰属性附加伤害；用了秘技再启用）'))
addfx(1312, dict(B, t='ult', tg='efirst', v=30, lv=[3, 32.4], n='终结技 + 行迹释放：首段攻击前使目标陷入冻结 1 回合（20% + 80% = 100%；每回合开始 30% 攻击力冰属性附加伤害，3 魂 32.4%；后面每段 20% 没算）'))
assert F.s.count('if (x.dk) e.dk = x.dk;') == 1
F.rep('if (x.dk) e.dk = x.dk;', 'if (x.dk) e.dk = x.dk; if (x.frz) e.frz = 1;')
F.rep('          } else put(key0, eff.dk || "持续伤害", add);\n          continue;\n        }\n        if (eff.type === "twn") {',
      '          } else put(key0, eff.dk || "持续伤害", add);\n'
      '          if (eff.frz && !tg.frozen) { tg.frozen = true; marks.push({ t, uid: tg.id, label: "冻结", color: own.color, from: own.name }); addLog(`${tg.name} 被 ${own.name} 冻结（跳过下一个回合）`, false, own.color); }   // 技能造成的冻结（tv 224）\n'
      '          continue;\n        }\n        if (eff.type === "twn") {')
log = """<li><b>2026-12-03（差异清单第 98 批）：tv 224（tools/fix224.py）</b>。技能造成的冻结：米沙终结技首段（加行迹释放 = 100%）默认开，敌人跳过下一个回合、回合开始受到冰属性附加伤害；三月七终结技（50%）、杰帕德战技（65%）按概率规则默认关；三月七 / 镜流秘技的冻结跟秘技一样用了再启用。<b>对已有配置</b>：米沙开大后被打的主目标会跳过一个回合（行动轴会变）。</li>"""
record = """2026-12-03（差异清单第 98 批）：tv 224（tools/fix224.py）。dot frz；三月七、杰帕德、镜流、米沙的冻结。"""
F.finish('差异清单第 98 批（技能冻结）', log, record)
print('done tv', TV)
