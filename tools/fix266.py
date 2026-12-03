"""tv 266（2026-12-03）：差异清单第 140 批
Saber 行迹星之冠冕“本场战斗中每获得1点【炉心共鸣】，使Saber的暴击伤害提高4%，该效果最多叠加8层”、E2“每获得1点无视1%防御力，最多15层”：以前开局按叠满。
新字段 sg（e.stGain）：增益每次触发叠的层数 = 这次计数增加的点数（addCnt 发 cntUp 时记 cntGain）。两条改成 t cntUp、v 4 / 1、st 8 / 15、sg。

用法：python3 tools/fix266.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 266
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '每获得1点【炉心共鸣】' in T['101402']['desc'], T['101402']['desc']
c = F.C[1014]; L = c['eff']; F.touch(1014); fx = F.FIX['1014']
e = [x for x in L if x.get('bk') == 'xg2'][0]
OLD = e['n']; NEW = '行迹星之冠冕：本场战斗中每获得 1 点炉心共鸣暴伤 +4%，最多 8 层（按实际获得的点数叠）'
e.update({'t': 'cntUp', 'v': 4, 'st': 8, 'sg': 1, 'n': NEW})
fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW)
e2 = [x for x in F.eid(1014, 2)['eff'] if x.get('bk') == 'e2'][0]
e2.update({'t': 'cntUp', 'v': 1, 'st': 15, 'sg': 1, 'n': 'E2：每获得 1 点炉心共鸣无视 1% 防御力，最多 15 层（按实际获得的点数叠）'})
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.sg) e.stGain = 1;')
F.rep('        if (eff.stNeg) {', '        if (eff.stGain) n = Math.min(lim > 0 ? lim : 99, (old ? old.n || 1 : 0) + Math.max(0, Math.round(num(cntGain))));   // 叠的层数 = 这次计数增加的点数（Saber 星之冠冕，tv 266）\n        if (eff.stNeg) {')
F.rep('        if (cntDepth <= 3 && fx(u, "cntUp").length) { cntDepth++; try { fireCnt(u, "cntUp"); } finally { cntDepth--; } }',
      '        if (cntDepth <= 3 && fx(u, "cntUp").length) { cntDepth++; const g0 = cntGain; cntGain = v; try { fireCnt(u, "cntUp"); } finally { cntDepth--; cntGain = g0; } }')
F.rep('    const addCnt = (u, v) => {', '    let cntGain = 0;   // 正在发的“计数增加后”这次增加了几点（tv 266）\n    const addCnt = (u, v) => {')
log = """<li><b>2026-12-03（差异清单第 140 批）：tv 266（tools/fix266.py）</b>。Saber 行迹星之冠冕（每获得 1 点炉心共鸣暴伤 +4%，最多 8 层）、2 魂（每点无视 1% 防御，最多 15 层）：按本场实际获得的炉心共鸣点数叠层（以前开局按叠满）。<b>对已有配置</b>：Saber 开局几回合伤害变低。</li>"""
record = """2026-12-03（差异清单第 140 批）：tv 266（tools/fix266.py）。字段 sg（stGain，cntGain）；Saber 星之冠冕 / E2。"""
F.finish('差异清单第 140 批（Saber 星之冠冕）', log, record)
print('done tv', TV)
