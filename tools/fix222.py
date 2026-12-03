"""tv 222（2026-12-03）：差异清单第 96 批
Saber 战技（101402）“……可为Saber恢复满能量，则使本次战技倍率提高，每有1点【炉心共鸣】使本次战技的伤害倍率提高14%（12 级 15.4%）”、E2（101402 星魂）“每点额外 +7%”：
以前没算进伤害。cntE 方式 fill 真的消耗时在当前行动记录上记 cfill = 消耗的点数；dmgCalc 里 Saber（1014）战技（key s）倍率 + 点数 × (14% / 15.4% + E2 7%)（加在主目标倍率上，同 mlt）。
星之冠冕 / E2 按实际获得点数叠层没做。

用法：python3 tools/fix222.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 222
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert S['101402']['params'][9][3] == 0.14 and S['101402']['params'][11][3] == 0.154 and '额外使本次战技的伤害倍率提高7%' in R['101402']['desc']
F.rep('{ curWhy = `消耗 ${n} 点${tg.cntName || "计数"}`; addEnergy(tg, n * v, false); subCnt(tg, n); }',
      '{ curWhy = `消耗 ${n} 点${tg.cntName || "计数"}`; if (curRec && curRec.uid === tg.id) curRec.cfill = n; addEnergy(tg, n * v, false); subCnt(tg, n); }')
F.rep('    if (tidOf(u) === "1224" && e.key === "b2"',
      '    if (tidOf(u) === "1014" && e.key === "s" && rec && num(rec.cfill) > 0 && num(e.v) > 0) e = Object.assign({}, e, { v: num(e.v) + num(rec.cfill) * ((dmgLv(u, "s") > 10 ? 0.154 : 0.14) + (num(u.eid) >= 2 ? 0.07 : 0)) });   // Saber 风王铁槌：每点炉心共鸣倍率 +14%（E2 +7%，tv 222）\n'
      '    if (tidOf(u) === "1224" && e.key === "b2"')
log = """<li><b>2026-12-03（差异清单第 96 批）：tv 222（tools/fix222.py）</b>。Saber 战技“消耗【炉心共鸣】充满能量时，每点使本次战技倍率 +14%（3 魂 15.4%；2 魂每点再 +7%）”算进伤害了（以前没算）。行迹星之冠冕 / 2 魂按实际获得点数叠层还没做。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 96 批）：tv 222（tools/fix222.py）。Saber 风王铁槌倍率按消耗的炉心共鸣（rec.cfill）。"""
F.finish('差异清单第 96 批（Saber 风王铁槌倍率）', log, record)
print('done tv', TV)
