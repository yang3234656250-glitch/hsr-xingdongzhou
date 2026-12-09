"""tv 317（2026-12-09）：差异清单第 187 批
- 昔涟献予「大地」之诗（官方 1141525 #3 = 3、#4 = 0.8）：“德谬歌施放忆灵技时……使【龙灵】的下 3 次攻击造成等同于【同袍】护盾量 80% 的相应属性附加伤害”。
  ① 昔涟卡：德谬歌施放忆灵技时，丹恒•腾荒获得充能型状态【大地之诗附伤】3 点（先清后给 = 重置为 3）；
  ② 丹恒•腾荒卡：强化的【龙灵】行动（发动追加攻击）时，若有【大地之诗附伤】：新效果类型 shdd（按护盾量造成伤害）= 【同袍】身上丹恒•腾荒这组护盾（shk dh）当前护盾量 × 80%，
     记一条直接伤害（dotRecs 的 bv = 基础值，会暴击、吃附加伤害能吃的增伤），然后状态 −1（ce）；
  dotDmgOf 新分支 r.bv：dmgCalc(u, 倍率 1, key x, baseOv = bv)。3 魂 88% 没按昔涟星魂变（先按 80%）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 317
F = Fix(sys.argv[1], TV, sys.argv[2])
X = F.C[1415]; new = []
for e in X['eff']:
    e = dict(e); new.append(e)
    if e['y'] == 'state' and e.get('sn') == '献予「大地」之诗' and e['t'] == 'ally':
        new.append({"y": "state", "t": "ally", "aw": "sm", "tg": "oc", "tt": 1414, "sn": "大地之诗附伤", "v": 0, "d": 0, "n": "献予「大地」之诗：德谬歌施放忆灵技时，【龙灵】的下 3 次攻击重新计数（先清掉）"})
        new.append({"y": "state", "t": "ally", "aw": "sm", "tg": "oc", "tt": 1414, "sn": "大地之诗附伤", "v": 3, "ts": "chg", "ce": 1, "n": "献予「大地」之诗：【龙灵】的下 3 次攻击造成等同于【同袍】护盾量 80% 的附加伤害（记在丹恒•腾荒身上，3 点）"})
F.rebuild(1415, new)
D = F.C[1414]; new = []
for e in D['eff']:
    e = dict(e)
    if e['y'] == 'fua' and e['t'] == 'ally' and e.get('aw') == 'sm' and e.get('uc') == 1:
        new.append({"y": "shdd", "t": "ally", "aw": "sm", "nc": 1, "ns": "大地之诗附伤", "tg": "skpick", "v": 80, "shk": "dh", "n": "昔涟献予「大地」之诗：强化的【龙灵】攻击时，额外造成等同于【同袍】护盾量 80% 的附加伤害"})
        new.append({"y": "state", "t": "ally", "aw": "sm", "nc": 1, "ns": "大地之诗附伤", "tg": "self", "sn": "大地之诗附伤", "v": -1, "ts": "chg", "ce": 1, "n": "昔涟献予「大地」之诗：消耗 1 次（下 3 次攻击）"})
    new.append(e)
assert sum(1 for e in new if e['y'] == 'shdd') == 1
F.rebuild(1414, new)
F.rep('      if (eff.type === "hitd") {', '''      if (eff.type === "shdd") {   // 按护盾量造成一次附加伤害（昔涟献予「大地」之诗：【同袍】护盾量 × v%，tv 317）
        const o = src ? (ownerOf(src) || src) : null; if (!o) return;
        const pk = byId[skPickTarget(o, Math.max(1, num(o.skN)), U)]; if (!pk || pk.gone) return;
        const k0 = o.id + ":" + (eff.shk || ""), sv = Object.entries(pk.shd || {}).reduce((p, [k, s]) => (k === k0 || !eff.shk) && s && num(s.left) > 0 ? p + num(s.v) : p, 0);
        if (!(sv > 0)) return;
        const e0 = U.find(z => z.kind === "enemy" && !z.gone);
        const r = { t, uid: o.id, en: e0 ? e0.id : null, k: "大地之诗附加伤害", bv: sv * num(val) / 100, db: dbSnap(o), edb: edbSnap(e0), eAll: edbAll(), seq: seq++, ebk: ebkNow() }; dotRecs.push(r);
        addLog(`${o.name}「${r.k}」：【同袍】${pk.name} 护盾量 ${Math.round(sv)} × ${num(val)}%`, false, srcColor, o.id); log[log.length - 1].dd = [r];
        return;
      }
      if (eff.type === "hitd") {''')
F.rep('    if (r.xk) return (r.__dmg = dmgCalc(u,', '    if (r.bv != null) return (r.__dmg = dmgCalc(u, { v: 1, adj: 0, rnd: 0, tg: 1, el: 0, stat: "atk", key: "x", n: r.k, lv: 0 }, { t: r.t, uid: u.id, db: r.db, edb: r.edb, ebk: r.ebk }, r.bv));   // 按护盾量等固定基础值的附加伤害（会暴击，tv 317）\n    if (r.xk) return (r.__dmg = dmgCalc(u,')
F.rep('  const TYPEL = { bg: "好活当赏", hitd: "直接伤害",', '  const TYPEL = { bg: "好活当赏", hitd: "直接伤害", shdd: "按护盾量伤害",')
log = """<li><b>2026-12-09（差异清单第 187 批）：tv 317（tools/fix317.py）</b>。昔涟献予「大地」之诗：德谬歌施放忆灵技时，强化的【龙灵】下 3 次攻击额外造成等同于【同袍】护盾量 80% 的附加伤害（按【同袍】身上丹恒•腾荒给的护盾当时的量；昔涟 3 魂 88% 还按 80%）。<b>对已有配置</b>：昔涟 + 丹恒•腾荒的队伍伤害变高。</li>"""
record = "2026-12-09（差异清单第 187 批）：tv 317（tools/fix317.py）。效果类型 shdd + dotRecs bv；昔涟大地之诗龙灵附加伤害。"
F.finish('差异清单第 187 批（大地之诗龙灵附加伤害）', log, record)
print('done', TV)
