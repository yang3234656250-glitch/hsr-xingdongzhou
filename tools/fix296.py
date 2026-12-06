"""tv 296（2026-12-06）：差异清单第 166 批（光锥附加伤害，只影响伤害）
新：hitd 效果可以不带 hitK、改带 mode atk / def（按装备者攻击力 / 防御力的 value% 造成一次伤害，key = hxk 指定的伤害键，默认 "x" 附加伤害；pen = 按这次攻击打到的敌人数乘）。
- 后会有期（21029）：施放普攻或战技后，对随机 1 个受到攻击的敌人造成 48%～96% 攻击力的附加伤害（按主目标算）。
- 匿影（20018）：施放战技后，下一次普攻造成 60%～120% 攻击力的附加伤害（状态【匿影】记着，普攻后用掉）。
- 这就是我啦！（21030）：施放终结技时伤害值提高装备者防御力的 60%～120%，每个敌人 1 次（按终结技伤害算增益和暴击，× 打到的敌人数）；防御力 16%～32% 是面板常驻，不加。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 296
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
A = ["basic", "ebasic", "skill", "fskill"]
assert not L[21029]['eff'] and not L[20018]['eff'] and not L[21030]['eff']
L[21029]['eff'] = [{"y": "hitd", "t": "atk", "aw": "self", "aa": A, "tg": "enemies", "m": "atk", "v": [48.0, 60.0, 72.0, 84.0, 96.0], "n": "光锥交手如交谈：施放普攻或战技后，对随机 1 个受到攻击的敌人造成攻击力 48%～96% 的附加伤害"}]
L[20018]['eff'] = [
    {"y": "hitd", "t": "atk", "aw": "self", "aa": ["basic", "ebasic"], "ns": "匿影", "tg": "enemies", "m": "atk", "v": [60.0, 75.0, 90.0, 105.0, 120.0], "n": "光锥机关：施放战技后的下一次普攻造成攻击力 60%～120% 的附加伤害"},
    {"y": "state", "t": "atk", "aw": "self", "aa": ["basic", "ebasic"], "tg": "self", "sn": "匿影", "v": 0, "n": "光锥机关：普攻后用掉"},
    {"y": "state", "t": "skill", "tg": "self", "sn": "匿影", "v": 1, "d": 0, "n": "光锥机关：施放战技后，下一次普攻有附加伤害"}]
L[21030]['eff'] = [{"y": "hitd", "t": "atk", "aw": "self", "aa": ["ult"], "tg": "enemies", "m": "def", "v": [60.0, 75.0, 90.0, 105.0, 120.0], "hxk": "u", "pen": 1, "n": "光锥新篇章：施放终结技时伤害值提高防御力的 60%～120%（每个敌人 1 次）"}]
F.rep('      if (x.pe) e.pEl = x.pe; ', '      if (x.hxk) e.hxk = x.hxk; if (x.pen) e.perEn = 1;   // hitd 按属性的伤害：伤害键 / 按打到的敌人数乘（tv 296）\n      if (x.pe) e.pEl = x.pe; ')
F.rep('        const o = src ? ownerOf(src) : null; if (!o || !eff.hitK) return;\n',
      '        const o = src ? ownerOf(src) : null; if (!o) return;\n'
      '        if (!eff.hitK && (eff.mode === "atk" || eff.mode === "def") && num(val) > 0) {   // 按装备者攻击力 / 防御力的 value% 造成一次伤害（光锥附加伤害，tv 296）\n'
      '          const hs = hitEns(), e0 = hs[0] || U.find(z => z.kind === "enemy" && !z.gone), n = eff.perEn ? Math.max(1, hs.length) : 1;\n'
      '          const r = { t, uid: o.id, en: e0 ? e0.id : null, k: healLabel(eff) === "治疗" ? "附加伤害" : healLabel(eff), mult: num(val) / 100 * n, stat: eff.mode, xk: eff.hxk || "x", db: dbSnap(o, e0), edb: edbSnap(e0), seq: seq++, ebk: ebkNow() }; dotRecs.push(r);\n'
      '          addLog(`${o.name}「${r.k}」造成伤害${n > 1 ? `（${n} 个敌人）` : ""}`, false, srcColor, o.id); log[log.length - 1].dd = [r];\n'
      '          return;\n'
      '        }\n'
      '        if (!eff.hitK) return;\n')
F.rep('    const brk = r.stat === "brk";   // 击破伤害',
      '    if (r.xk) return (r.__dmg = dmgCalc(u, { v: r.mult, adj: 0, rnd: 0, tg: 1, el: 0, stat: r.stat || "atk", key: r.xk, n: r.k, lv: 0 }, { t: r.t, uid: u.id, db: r.db, edb: r.edb, ebk: r.ebk }));   // 光锥附加伤害（tv 296）：会暴击，按 xk 的伤害键吃增益\n'
      '    const brk = r.stat === "brk";   // 击破伤害')
log = """<li><b>2026-12-06（差异清单第 166 批）：tv 296（tools/fix296.py）</b>。三把光锥的伤害以前没算，按原文补上（只影响伤害）：① <b>后会有期</b>：施放普攻或战技后对受到攻击的敌人（按主目标）造成攻击力 48%～96% 的附加伤害。② <b>匿影</b>：施放战技后，下一次普攻造成攻击力 60%～120% 的附加伤害。③ <b>这就是我啦！</b>：终结技伤害值提高防御力的 60%～120%，每个敌人 1 次（吃终结技的增伤和暴击）。附加伤害会暴击，只吃不分技能的增伤。<b>对已有配置</b>：装了这三把光锥的伤害会变高。</li>"""
record = "2026-12-06（差异清单第 166 批）：tv 296（tools/fix296.py）。hitd mode atk / def + hxk / pen；后会有期、匿影、这就是我啦！"
F.finish('差异清单第 166 批（光锥附加伤害）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [21029, 20018, 21030].includes(+u.lc)) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
