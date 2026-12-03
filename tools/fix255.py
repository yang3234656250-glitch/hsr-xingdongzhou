"""tv 255（2026-12-03）：差异清单第 129 批
真理医生行迹归纳“施放战技时，目标每有1个负面效果，真理医生暴击率提高2.5%、暴击伤害提高5%，该效果最多叠加6层”：以前每次战技固定叠 3 层（累计到上限）。
新字段 sn1（e.stNeg）：层数设为施放时主目标（第一个敌人）身上的负面效果个数 negOf（不超过上限，1 魂 10 层），没有负面效果时去掉。

用法：python3 tools/fix255.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 255
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1305]; L = c['eff']
NEWN = {'gn': '行迹归纳：施放战技时目标每有 1 个负面效果暴击率 +2.5%，最多 6 层（1 魂 10 层；按施放时主目标身上的负面效果个数）',
        'gnc': '行迹归纳：每层暴击伤害 +5%（层数同上）'}
fx = None
for e in L:
    if e['y'] == 'dbuf' and e.get('bk') in NEWN:
        OLD = e['n']; e.pop('sa', None); e['sn1'] = 1; NEW = NEWN[e['bk']]; e['n'] = NEW
        F.touch(1305); fx = F.FIX['1305']
        if OLD != NEW: fx['drop'].append(OLD); fx['trig'][OLD] = 'skill'; fx['map'][OLD] = NEW
        fx['add'].append(NEW)
        if OLD == NEW: fx['drop'].append(OLD); fx['trig'][OLD] = 'skill'; fx['map'][OLD] = NEW
assert fx and len(fx['add']) == 2
F.rep('if (x.sa) e.stAdd = x.sa;', 'if (x.sa) e.stAdd = x.sa; if (x.sn1) e.stNeg = 1;')
F.rep("        tg.buffs = tg.buffs.filter(b => b.key !== kk);\n        if (Array.isArray(eff.stMod)) {",
      "        if (eff.stNeg) { const en0 = U.find(z => z.kind === \"enemy\" && !z.gone); n = Math.min(lim > 0 ? lim : 99, negOf(en0)); }   // 层数 = 主目标的负面效果个数（真理医生归纳，tv 255）\n        tg.buffs = tg.buffs.filter(b => b.key !== kk);\n        if (Array.isArray(eff.stMod)) {")
log = """<li><b>2026-12-03（差异清单第 129 批）：tv 255（tools/fix255.py）</b>。真理医生行迹归纳：层数按施放战技时主目标身上的负面效果个数（最多 6 层，1 魂 10 层），以前固定每次叠 3 层。<b>对已有配置</b>：真理医生的暴击率 / 暴伤随队伍挂的负面效果变（负面效果少时变低）。</li>"""
record = """2026-12-03（差异清单第 129 批）：tv 255（tools/fix255.py）。字段 sn1（stNeg）；真理医生归纳。"""
F.finish('差异清单第 129 批（真理医生归纳）', log, record)
print('done tv', TV)
