"""tv 303（2026-12-09）：差异清单第 173 批（只影响伤害）
- 飞霄秘技岚身、希儿【强化版】秘技：游戏里这次伤害必定暴击。新字段 DB c1 → e.cr100：hitd 记录带 cr100，dmgCalc 里暴击率按至少 100%。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 303
F = Fix(sys.argv[1], TV, sys.argv[2])
for cid, txt in ((1220, '秘技岚身：进入战斗后对敌方全体造成 200% 攻击力的伤害，必定暴击（用了秘技再启用）'),
                 (1102, '【强化版】秘技：进入战斗时对随机敌方目标造成 1 次战技倍率的伤害，必定暴击（用了秘技再启用）')):
    new = [dict(e) for e in F.C[cid]['eff']]; ren = {}
    for e in new:
        if e['y'] == 'hitd':
            assert '必定暴击' in e['n'] and '期望' in e['n']; ren[e['n']] = txt; e['n'] = txt; e['c1'] = 1
    assert len(ren) == 1
    F.rebuild(cid, new, rename=ren)
F.rep('      if (x.na1) e.notA1 = 1;', '      if (x.na1) e.notA1 = 1;\n      if (x.c1) e.cr100 = 1;   // 这次伤害必定暴击（飞霄 / 希儿秘技，tv 303）')
F.rep('sup: eff.hitK, db: dbSnap(o), edb: edbSnap(e0), eAll: edbAll(), seq: seq++, ebk: ebkNow() }; dotRecs.push(r);',
      'sup: eff.hitK, db: dbSnap(o), edb: edbSnap(e0), eAll: edbAll(), seq: seq++, ebk: ebkNow(), ...(eff.cr100 ? { cr100: 1 } : {}) }; dotRecs.push(r);')
F.rep('      return (r.__dmg = e ? dmgCalc(u, e, { t: r.t, uid: u.id, db: r.db, edb: r.edb, ebk: r.ebk, lsCut: r.lsCut }) : null); }',
      '      if (e && r.cr100) e = Object.assign({}, e, { cr100: 1 });\n      return (r.__dmg = e ? dmgCalc(u, e, { t: r.t, uid: u.id, db: r.db, edb: r.edb, ebk: r.ebk, lsCut: r.lsCut }) : null); }')
F.rep('    const critM = e.dot || e.brk ? 1 :', '    if (e.cr100) cr = Math.max(cr, 100);   // 必定暴击（tv 303）\n    const critM = e.dot || e.brk ? 1 :')
log = """<li><b>2026-12-09（差异清单第 173 批）：tv 303（tools/fix303.py）</b>。飞霄秘技岚身、希儿【强化版】秘技的进战伤害按必定暴击算（以前按面板暴击率算期望）。只影响伤害，开了这两条秘技伤害的配置伤害变高。</li>"""
record = "2026-12-09（差异清单第 173 批）：tv 303（tools/fix303.py）。飞霄 / 希儿秘技 c1 → cr100 必定暴击。"
F.finish('差异清单第 173 批（秘技必定暴击）', log, record)
print('done', TV)
