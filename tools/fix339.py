"""tv 339（2026-12-11，用户点名：“很多条件只看主目标”）
- 伤害增益的出手时条件（ec）里看“目标敌人”的那些（brk 破韧、dk / dkSt / dn 持续伤害、est / nest 状态、wl / wb / wc / nwk 弱点、frz 冻结、imp 禁锢、ehp / hpv 生命值、
  tq 韧性、dfr / dbf / dbn 负面效果、ebk 施放者的增益）以前只按主目标判断，群攻 / 扩散 / 弹射打到其他敌人也用主目标的结果。
  现在：记录行动快照时另存 dbX = {敌人 id: 只含这类增益、按那个敌人判断的快照}（行动 reSnap、开大 ultMarks、追击标记）；
  dmgCalc 的多目标加权 gOf 对每个敌人把“它的 dbX − 主目标的 dbX”加回去：增伤、暴击率 / 暴伤、无视防御、抗性穿透按各自的敌人算。
- 顺带：ecF 没给敌人时的默认目标、condX（ewl / edk / ebr / 负面效果个数等触发条件）、弑魂之炽反击记录、黑天鹅【奥迹】相邻数，tv 337 漏改的“第一个敌人”也改成主目标 / ENo。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 339
F = Fix(sys.argv[1], TV, sys.argv[2])
# 漏改的主目标
F.rep('en = u.kind === "enemy" ? u : en || U.find(x => x.kind === "enemy" && !x.gone) || EV0;', 'en = u.kind === "enemy" ? u : en || mainEn() || EV0;')
F.rep('      const ens = U.filter(x => x.kind === "enemy" && !x.gone), en = ens[0]; if (!en) return false;', '      const ens = ENo(), en = ens[0]; if (!en) return false;')
F.rep('const e0 = U.find(x => x.kind === "enemy" && !x.gone), mul = 1 + z.n * num(zh[1]) / 100;', 'const e0 = mainEn(), mul = 1 + z.n * num(zh[1]) / 100;')
F.rep('const nA = Math.min(2, U.filter(x => x.kind === "enemy" && !x.gone).length - 1);', 'const nA = ENo().na;')
# dbSnap 只取按目标判断的增益（dbOnly）
F.rep('    const dbSnap = (u, en, noT) => !u || !u.buffs ? [] : u.buffs.filter(b => b.kind === "d" && ',
      '    const ECEN = ["frz", "ehp", "hpv", "nwk", "brk", "ebk", "est", "nest", "imp", "dfr", "dbf", "dbn", "tq", "dk", "dkSt", "wb", "wl", "dn", "wc"], ecEn = b => !!(b.ec && ECEN.some(k => b.ec[k] != null));   // 看“目标敌人”的伤害条件（tv 339）\n'
      '    let dbOnly = 0;\n'
      '    const dbSnap = (u, en, noT) => !u || !u.buffs ? [] : u.buffs.filter(b => b.kind === "d" && (!dbOnly || ecEn(b)) && ')
F.rep('TEAM0.buffs.filter(b => (b.who === "all" || (b.who === "mem" && u.sm && u.sm.mem))', 'TEAM0.buffs.filter(b => (!dbOnly || ecEn(b)) && (b.who === "all" || (b.who === "mem" && u.sm && u.sm.mem))')
F.rep('const snapOf = a => { const o = a && a.sm && ((smDef(a) || {}).own || !a.sm.mem) ? byId[a.sm.owner] : null; if (!o) return dbSnap(a); const ok = new Set((o.buffs || []).map(b => b.key)); return dbSnap(o).concat(dbSnap(Object.assign({}, a, { buffs: (a.buffs || []).filter(b => !ok.has(b.key)) }), undefined, 1)); };',
      'const snapOf = (a, en) => { const o = a && a.sm && ((smDef(a) || {}).own || !a.sm.mem) ? byId[a.sm.owner] : null; if (!o) return dbSnap(a, en); const ok = new Set((o.buffs || []).map(b => b.key)); return dbSnap(o, en).concat(dbSnap(Object.assign({}, a, { buffs: (a.buffs || []).filter(b => !ok.has(b.key)) }), en, 1)); };\n'
      '    const dbX = a => {   // 每个在场敌人各自判断的“看目标敌人”的伤害增益（多目标伤害用，tv 339）\n'
      '      if (!a) return undefined; const E = ENo(); if (E.length < 2) return undefined;\n'
      '      const o = ownerOf(a) || a; if (![a, o, TEAM0].some(z => (z.buffs || []).some(b => b.kind === "d" && ecEn(b)))) return undefined;\n'
      '      dbOnly = 1; try { const R = Object.fromEntries(E.map(z => [z.id, snapOf(a, z)])); return Object.values(R).some(L => L.length) ? R : undefined; } finally { dbOnly = 0; } };')
F.rep('    const reSnap = (rec, a) => { if (!a) return; rec.db = snapOf(a);', '    const reSnap = (rec, a) => { if (!a) return; rec.db = snapOf(a); rec.dbX = dbX(a);')
F.rep('      rec.db = snapOf(a); rec.edb = edbSnap(); rec.eAll = edbAll(); rec.pAt = pool;\n', '      rec.db = snapOf(a); rec.dbX = dbX(a); rec.edb = edbSnap(); rec.eAll = edbAll(); rec.pAt = pool;\n')
F.rep('if (um && um.uid === u.id) { um.db = dbSnap(u); um.edb = edbSnap();', 'if (um && um.uid === u.id) { um.db = dbSnap(u); um.dbX = dbX(u); um.edb = edbSnap();')
F.rep('sts: u.st ? Object.keys(u.st).filter(k => u.st[k]) : [], db: dbSnap(u), edb: edbSnap(),', 'sts: u.st ? Object.keys(u.st).filter(k => u.st[k]) : [], db: dbSnap(u), dbX: dbX(u), edb: edbSnap(),')
F.rep('db: u.sm && !u.sm.mem ? snapOf(u) : dbSnap(ownerOf(u)), edb: edbSnap(), eAll: edbAll(), pAt: pool, hpm: hpNow(ownerOf(u))',
      'db: u.sm && !u.sm.mem ? snapOf(u) : dbSnap(ownerOf(u)), dbX: dbX(u.sm && !u.sm.mem ? u : ownerOf(u)), edb: edbSnap(), eAll: edbAll(), pAt: pool, hpm: hpNow(ownerOf(u))')
# dmgCalc gOf
F.rep('      const gOf = (id, i) => {\n',
      '      const DX = rec && rec.dbX, m0 = EA.ord[0], dX = (id, st) => { const L0 = DX && DX[id]; if (!L0 || !L0.length) return 0; const L = L0.filter(x => typeof x[3] !== "string" || x[3].includes(ELo)); return dsum(L, st, e.key) + asS(L, st) + dEl(L, st); };\n'
      '      const cM = (c1, d1) => e.dot || e.brk ? 1 : 1 + Math.min(1, Math.max(0, c1) / 100) * Math.max(0, d1) / 100, noB = e.el || isLv || b2el || e.brk;\n'
      '      const gOf = (id, i) => {\n'
      '        const dd = st => DX ? dX(id, st) - dX(m0, st) : 0;   // 这个敌人比主目标多（少）的“看目标敌人”的增益（tv 339）\n'
      '        const xF = (noB ? 1 : (1 + (bonus + dd("dmg")) / 100) / Math.max(1e-9, dmgM)) * (cM(cr + dd("cr"), cd + dd("cd")) / Math.max(1e-9, critM)), defIx = defI + dd("defIg"), penX = dd("resPen");\n')
F.rep('        const dM = 100 / (100 + (enemyLevel() + 20) * Math.max(0, 1 - (num(cfg.defR) + E2("defRed")) / 100 - defI / 100));',
      '        const dM = 100 / (100 + (enemyLevel() + 20) * Math.max(0, 1 - (num(cfg.defR) + E2("defRed")) / 100 - defIx / 100));')
F.rep('        const rM = Math.min(2, Math.max(0.1, 1 - (rI - num(cfg.pen) - D("resPen") - spkPen - E2("resRed")) / 100));',
      '        const rM = Math.min(2, Math.max(0.1, 1 - (rI - num(cfg.pen) - D("resPen") - penX - spkPen - E2("resRed")) / 100));')
F.rep('        return dM * rM * vM * (bk ? 1 : 0.9);\n      };', '        return dM * rM * vM * (bk ? 1 : 0.9) * xF;\n      };')
log = """<li><b>2026-12-11：tv 339（tools/fix339.py）</b>。伤害增益里“看目标敌人”的条件（目标处于弱点击破状态、有某种持续伤害 / 某个状态 / 某属性弱点、冻结、禁锢、生命值、负面效果个数等）以前只按主目标判断，群攻 / 扩散 / 弹射打到其他敌人也用主目标的结果；现在每个被打到的敌人各自判断：增伤、暴击率 / 暴伤、无视防御、抗性穿透按各自的敌人算（比如只有一个敌人破韧时，“对弱点击破状态的敌人伤害提高”只加在打它的那部分上）。顺带把触发条件（击中的敌人有某弱点 / 持续伤害 / 破韧等）里漏改的“第一个敌人”也换成主目标。<b>对已有配置</b>：只影响多个敌人时的伤害数字，行动轴不变。</li>"""
record = "2026-12-11：tv 339（tools/fix339.py）。dbX：看目标敌人的 ec 按每个敌人各自判断（gOf 加权）。"
F.finish('伤害条件按各自击中的敌人判断', log, record)
print('done', TV)
