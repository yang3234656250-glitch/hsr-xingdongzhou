"""tv 236（2026-12-03）：差异清单第 110 批
挂在敌人身上、只对施放者自己的攻击生效的伤害增益：新字段 oo（DB 同名，字段 ownOnly）。
doDBuf 给增益记 oo；dbSnap 的快照项带 .oo = 施放者 id；dmgCalc 里（主目标 EDB1、多目标每个敌人 L1）攻击者（召唤物按主人）不是施放者时跳过这项。
波提欧战技【绝命对峙】“该目标受到对方（波提欧）攻击时，受到的伤害提高30%”和 E4 +12%：加 oo（以前队友打这个敌人也吃到）。

用法：python3 tools/fix236.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 236
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1315]
e = [x for x in c['eff'] if x.get('bk') == 'jm'][0]; e['oo'] = 1
e4 = [x for x in c['eid'] if x['r'] == 4][0]['eff'][0]; assert e4['bk'] == 'e4'; e4['oo'] = 1
F.touch(1315)
F.rep('const b = { key, kind: "d", st: eff.mode, sc: eff.dsc || "", src: src ? src.id : null, v: (amtT + ovx) * n, n };',
      'const b = { key, kind: "d", st: eff.mode, sc: eff.dsc || "", src: src ? src.id : null, v: (amtT + ovx) * n, n }; if (eff.ownOnly && src) b.oo = 1;   // 只对施放者自己的攻击生效（tv 236）')
F.rep('return f > 0 ? (b.tEl ? [b.st, b.sc, dbV(b) * f, b.tEl] : [b.st, b.sc, dbV(b) * f]) : null;',
      'return f > 0 ? ((a0, oo) => oo ? Object.assign(a0, { oo }) : a0)(b.tEl ? [b.st, b.sc, dbV(b) * f, b.tEl] : [b.st, b.sc, dbV(b) * f], b.oo ? b.src : null) : null;', 2)
F.rep('    const EDB1 = EDB.some(x => x[3]) ? EDB.filter(x => !x[3] || x[3].includes(EL1)) : EDB;',
      '    const AID = u && u.sm ? u.sm.owner : u ? u.id : null, ooOk = x => !x.oo || x.oo === AID;   // 只对施放者自己的攻击生效的敌方增益（tv 236）\n'
      '    const EDB1 = (EDB.some(x => x[3]) ? EDB.filter(x => !x[3] || x[3].includes(EL1)) : EDB).filter(ooOk);')
F.rep('const L = EA.m[id] || [], L1 = L.some(x => x[3]) ? L.filter(x => !x[3] || x[3].includes(EL1)) : L,',
      'const L = (EA.m[id] || []).filter(ooOk), L1 = L.some(x => x[3]) ? L.filter(x => !x[3] || x[3].includes(EL1)) : L,')
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.oo) e.ownOnly = 1;')
log = """<li><b>2026-12-03（差异清单第 110 批）：tv 236（tools/fix236.py）</b>。波提欧【绝命对峙】“该目标受到波提欧攻击时受到的伤害 +30%”（4 魂再 +12%）只对波提欧自己的攻击生效了，以前队友打这个敌人也吃到。新选项“挂在敌人身上、只对施放者自己的攻击生效”。<b>对已有配置</b>：只影响伤害显示；和波提欧同队的队友打对峙目标的伤害变低。</li>"""
record = """2026-12-03（差异清单第 110 批）：tv 236（tools/fix236.py）。dbuf oo（ownOnly）；波提欧对峙易伤。"""
F.finish('差异清单第 110 批（对峙易伤只算波提欧）', log, record)
print('done tv', TV)
