"""tv 307（2026-12-09）：差异清单第 177 批
- 绯英 固有行迹【欢愉万相★书中折花】（官方 150529 [[0.75,0.1,60,480],[1.5,0.24,240,480]]）：“「欢愉」命途升格时可积攒最多 60（第 2 档 = 星神★阿哈 2 魂 240）点溢出能量，
  施放终结技后清空并恢复相应的能量值（不触发天赋的获得好活当赏）”。模板 x.ovE = [60, 240]：升格期间（wxActive）addEnergy 被上限截掉的部分记到 u.ovA（不超过上限），
  castOther 开大返还之后一次性加回（fixed，不乘充能效率），日志“书中折花”。480 点【绝活共赏】倍率提高仍没做（伤害）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 307
F = Fix(sys.argv[1], TV, sys.argv[2])
F.C[1505].setdefault('x', {})['ovE'] = [60, 240]
F.rep('      u.e = Math.max(0, Math.min(c.capE, u.e + g));\n',
      '      u.e = Math.max(0, Math.min(c.capE, u.e + g));\n'
      '      { const oX = tx(u).ovE; if (oX && wxActive()) { const lost = before + g - u.e; if (lost > 1e-9) { const AH = U.find(z => z.kind === "ally" && !z.sm && String((tplOf(z) || {}).id) === "1511"); u.ovA = Math.min(num(AH && num(AH.eid) >= 2 ? oX[1] : oX[0]), num(u.ovA) + lost); } } }   // 绯英书中折花：升格时积攒溢出能量（tv 307）\n')
F.rep('      curWhy = "开大后返还"; addEnergy(u, num(u.ultRefund, 5), true);',
      '      curWhy = "开大后返还"; addEnergy(u, num(u.ultRefund, 5), true);\n'
      '      if (num(u.ovA) > 0) { const a = u.ovA; u.ovA = 0; curWhy = "书中折花：恢复升格时积攒的溢出能量"; addEnergy(u, a, false); }   // tv 307')
log = """<li><b>2026-12-09（差异清单第 177 批）：tv 307（tools/fix307.py）</b>。绯英 固有行迹【欢愉万相★书中折花】：「欢愉」命途升格期间被能量上限截掉的部分最多积攒 60 点（星神★阿哈 2 魂 240 点），施放终结技后一次性恢复（以前溢出的直接丢掉）。“每累计 480 点【绝活共赏】倍率提高”仍没做。<b>对已有配置</b>：带星神★阿哈和绯英的队伍，绯英开大可能提前。</li>"""
record = "2026-12-09（差异清单第 177 批）：tv 307（tools/fix307.py）。绯英 x.ovE 溢出能量。"
F.finish('差异清单第 177 批（绯英书中折花溢出能量）', log, record)
print('done', TV)
