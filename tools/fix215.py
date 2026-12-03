"""tv 215（2026-12-03）：差异清单第 89 批
绯英固有行迹【欢愉万相★书中折花】（150529，[[0.75, 0.1, 60, 480], [1.5, 0.24, 240, 480]]）的“造成的伤害无视敌方目标 10%（第 2 档 24%）防御力”：
dmgCalc 里升格期间（rec.wx）绯英的伤害无视防御 +10%（星神★阿哈 2 魂时第 2 档 24%）。溢出能量积攒、每 480 点【绝活共赏】终结技倍率提高没做（影响开大次数，要另做）。

用法：python3 tools/fix215.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 215
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert S['150529']['params'] == [[0.75, 0.1, 60, 480], [1.5, 0.24, 240, 480]]
F.rep('    if (SPKw) defI += spkT2 ? 20 : 15;',
      '    if (SPKw) defI += spkT2 ? 20 : 15;\n'
      '    if (tidOf(u) === "1505" && rec && rec.wx) { const AH5 = S.units.find(x => x.kind === "ally" && !x.sm && tidOf(x) === "1511"); defI += AH5 && num(AH5.eid) >= 2 ? 24 : 10; }   // 绯英书中折花：升格时无视防御 10%（第 2 档 24%，tv 215）')
log = """<li><b>2026-12-03（差异清单第 89 批）：tv 215（tools/fix215.py）</b>。绯英固有行迹【欢愉万相★书中折花】的“造成的伤害无视敌方目标 10% 防御力”（星神★阿哈 2 魂时 24%）在升格期间算进绯英的伤害。溢出能量积攒、每 480 点【绝活共赏】终结技倍率提高还没做。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 89 批）：tv 215（tools/fix215.py）。绯英书中折花无视防御部分。"""
F.finish('差异清单第 89 批（绯英书中折花无视防御）', log, record)
print('done tv', TV)
