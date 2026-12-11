"""tv 331（2026-12-11）：差异清单第 199 批
- 非忆灵召唤物（账账、神君、浮元、龙灵这类，模板没有 own、sm 不是忆灵）的伤害快照 snapOf 以前只用召唤物自己身上的增益：
  游戏里它们的伤害就是主人的伤害 → 和 own 的召唤物一样 = 主人身上的增益 + 召唤物独有的（同键的去重）。
  doFua 的追击标记对这类召唤物也改用 snapOf（以前只用主人的，召唤物自己身上的增益（托帕【涨幅惊人！】等）漏了）。
- 修正：own 召唤物（卡厄斯兰那）合并快照时召唤物那一份又带了一遍 TEAM0 的全队增益（重复算）：dbSnap 第 3 参数 noT = 不带 TEAM0。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 331
F = Fix(sys.argv[1], TV, sys.argv[2])
F.rep('const snapOf = a => { const o = a && a.sm && (smDef(a) || {}).own ? byId[a.sm.owner] : null; if (!o) return dbSnap(a); const ok = new Set((o.buffs || []).map(b => b.key)); return dbSnap(o).concat(dbSnap(Object.assign({}, a, { buffs: (a.buffs || []).filter(b => !ok.has(b.key)) }))); };',
      'const snapOf = a => { const o = a && a.sm && ((smDef(a) || {}).own || !a.sm.mem) ? byId[a.sm.owner] : null; if (!o) return dbSnap(a); const ok = new Set((o.buffs || []).map(b => b.key)); return dbSnap(o).concat(dbSnap(Object.assign({}, a, { buffs: (a.buffs || []).filter(b => !ok.has(b.key)) }), undefined, 1)); };   // 非忆灵召唤物也按主人 + 自己独有的（tv 331）')
F.rep('const dbSnap = (u, en) => !u || !u.buffs ? [] : u.buffs.', 'const dbSnap = (u, en, noT) => !u || !u.buffs ? [] : u.buffs.')
F.rep('.concat(u.kind === "ally" ? TEAM0.buffs.filter(b => (b', '.concat(u.kind === "ally" && !noT ? TEAM0.buffs.filter(b => (b')
F.rep('db: dbSnap(ownerOf(u)), edb: edbSnap(), eAll: edbAll(), pAt: pool, hpm: hpNow(ownerOf(u)) ?? undefined, ebk: ebkNow() });',
      'db: u.sm && !u.sm.mem ? snapOf(u) : dbSnap(ownerOf(u)), edb: edbSnap(), eAll: edbAll(), pAt: pool, hpm: hpNow(ownerOf(u)) ?? undefined, ebk: ebkNow() });')
log = """<li><b>2026-12-11（差异清单第 199 批）：tv 331（tools/fix331.py）</b>。账账、神君、浮元、龙灵这类非忆灵召唤物的伤害现在也吃主人身上的伤害增益（游戏里它们的伤害就是主人的伤害：托帕 / 景元自己的行迹、光锥、遗器增益以前算不到账账 / 神君身上）；追击标记同时带上召唤物自己身上的增益（托帕【涨幅惊人！】等）。另修卡厄斯兰那合并快照时全队增益算了两遍。<b>对已有配置</b>：只影响伤害显示，托帕 / 景元 / 灵砂 / 丹恒•腾荒的召唤物伤害会变高，白厄变身的伤害会略低。</li>"""
record = "2026-12-11（差异清单第 199 批）：tv 331（tools/fix331.py）。非忆灵召唤物快照按主人；dbSnap noT。"
F.finish('差异清单第 199 批（非忆灵召唤物吃主人增益）', log, record)
print('done', TV)
