"""tv 299（2026-12-08）：差异清单第 169 批（遗器 / 光锥按原文，只影响伤害）
- 新触发 dbfAdd「我方对敌人施加负面效果后」（队友触发，事件对象 = 施加者（召唤物按主人），遗器 / 光锥用 aw self）：
  doDBuf 挂上易伤 / 减防 / 减抗 / 虚弱 / 降攻（NEGST，数值 > 0）、持续伤害（含 syn 同步层数，不含只延长的 ext）、添加弱点、
  给敌人挂状态（value > 0）、给敌人减速、弱点击破（击破附带的裂伤 / 灼烧 / 冻结 / 禁锢……）时记下施加者，
  在最外层效果处理完时（batchFx，和小伊卡 flushNow 同一时机）每个施加者触发一次；新字段 dfk（字段 dbfK）= 只算某种（defRed …）。
  · 死水深潜的先驱（117）4 件“装备者对敌方目标施加负面效果后，上述效果提高100%，持续1回合”：另加暴击率 +4%、暴伤 +8%（≥2 个负面）/ +4%（≥3 个），d 1。
  · 叩问天工的名冶（132）4 件【助燃】“对敌方目标施加防御力降低状态后，使我方全体获得【助燃】，持续2回合，该效果无法叠加”：
    以前每次攻击都给、默认关，改成 dbfAdd + dfk defRed、gk，默认开。
  · 好戏开演（21041）“装备者对敌方目标施加负面状态后，获得一层【戏法】”：以前每次攻击都叠，改成 dbfAdd。
- 停转的萨尔索图（306）2 件“当装备者当前暴击率大于等于50%时”：新伤害增益条件 ec.pcr（出手时的暴击率 = 卡片暴击率 + 自身 / 全队
  不带条件、不限伤害类型的暴击率增益 ≥ X%）。
- 太空封印站（301）/ 不老者的仙舟（302）/ 盗贼公国塔利亚（307）2 件速度门槛加 dy（出手时按当时的速度）。
- 引擎修正：tv 211 给 5 条“固定数值 + 速度门槛”的伤害增益加的 dy（赛飞儿神行宝鞋 ×2、昔涟三相的因果、星神★阿哈盒中蕴藏的世界 ×2）
  实际没生效：只有带 srcS 的才记 b.dyn，所以仍按挂上时（战斗开始）的速度判断。改成有 ms 的也记 b.dyn；beOf / beTeam 对这种
  （没有 srcS 的 dyn）按出手时的数值算。
用法：python3 tools/fix299.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 299
F = Fix(sys.argv[1], TV, sys.argv[2])
RS = json.load(open(os.path.join(sys.argv[2], 'relic_sets.json'), encoding='utf-8'))
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
assert RS['117']['desc'][1] == '暴击率提高4%，装备者对陷入不少于2/3个负面效果的敌方目标造成的暴击伤害提高8%/12%。装备者对敌方目标施加负面效果后，上述效果提高100%，持续1回合。'
assert RS['132']['desc'][1] == '装备者对防御力降低状态的敌方目标造成的暴击伤害提高28%。装备者对敌方目标施加防御力降低状态后，使我方全体获得【助燃】，持续2回合，该效果无法叠加，持有【助燃】的我方目标造成的伤害提高15%。该效果在装备者施放攻击后可再次触发。'
assert RS['306']['desc'][0] == '使装备者的暴击率提高8%。当装备者当前暴击率大于等于50%时，终结技和追加攻击造成的伤害提高15%。'
assert RS['301']['desc'][0] == '使装备者的攻击力提高12%。当装备者的速度大于等于120时，攻击力额外提高12%。'
assert RS['302']['desc'][0] == '使装备者的生命上限提高12%。当装备者的速度大于等于120时，我方全体攻击力提高8%。'
assert RS['307']['desc'][0] == '使装备者的击破特攻提高16%。当装备者的速度大于等于145时，击破特攻额外提高20%。'
assert LR['21041']['desc'].startswith('装备者对敌方目标施加负面状态后，获得一层【戏法】，每层【戏法】使装备者造成的伤害提高#1[i]%，最多叠加#2[i]层，持续#3[i]回合。')
assert [p[:3] for p in LR['21041']['params']] == [[0.06, 3, 1], [0.07, 3, 1], [0.08, 3, 1], [0.09, 3, 1], [0.1, 3, 1]]
for k in ('x.dfk', 'dbfK', 'dbfAdd', 'c.pcr', 'crBattle'): assert k not in F.s, k

RL = {r['id']: r for r in F.DB['relics']}
LC = {l['id']: l for l in F.DB['lcs']}
KEEP = {}   # (eq, 旧说明) → [新说明]：旧效果关着的，新效果也关着

# ---- 117 ----
p4 = RL[117]['p4']['eff']; assert [e['v'] for e in p4] == [8, 4] and p4[0]['n'].endswith('（施加负面后翻倍没算）')
o = p4[0]['n']; p4[0]['n'] = '4件：对有 ≥2 个负面效果的敌人暴击伤害提高 8%'; KEEP[('rA', o)] = [p4[0]['n']]
p4 += [
    {'y': 'dbuf', 't': 'dbfAdd', 'aw': 'self', 'tg': 'self', 'm': 'cr', 'v': 4, 'd': 1, 'bk': 'r4x', 'n': '4件：对敌人施加负面效果后上述效果提高 100%，持续 1 回合：暴击率再 +4%'},
    {'y': 'dbuf', 't': 'dbfAdd', 'aw': 'self', 'tg': 'self', 'm': 'cd', 'v': 8, 'd': 1, 'bk': 'r4y', 'ec': {'dbf': 2}, 'n': '4件：同上，对 ≥2 个负面效果的敌人暴击伤害再 +8%'},
    {'y': 'dbuf', 't': 'dbfAdd', 'aw': 'self', 'tg': 'self', 'm': 'cd', 'v': 4, 'd': 1, 'bk': 'r4z', 'ec': {'dbf': 3}, 'n': '4件：同上，≥3 个负面效果时再 +4%（合计 24%）'}]

# ---- 132 ----
p4 = RL[132]['p4']['eff']; assert p4[1]['t'] == 'atk' and p4[1].get('off') and p4[1]['m'] == 'dmg' and p4[1]['tg'] == 'team'
p4[1] = {'y': 'dbuf', 't': 'dbfAdd', 'aw': 'self', 'dfk': 'defRed', 'tg': 'team', 'm': 'dmg', 'v': 15, 'd': 2, 'bk': 'r132zr', 'gk': 1,
         'n': '4件【助燃】：装备者对敌人施加防御力降低后，我方全体伤害提高 15%，持续 2 回合（该效果无法叠加，队里两人穿只算一份）'}
# 旧的默认关（“装备者会减防时启用”），现在按实际施加自动判断：不沿用旧的开关

# ---- 306 ----
p2 = RL[306]['p2']['eff']; assert [e['sc'] for e in p2] == ['u', 'f'] and not any(e.get('ec') for e in p2)
for e, nn in zip(p2, ['2件：当前暴击率 ≥50% 时终结技伤害提高 15%（按出手时的暴击率：卡片 + 不带条件的暴击率增益）', '2件：同上，追加攻击伤害提高 15%']):
    o = e['n']; e['ec'] = {'pcr': 50}; e['n'] = nn; KEEP[('rP', o)] = [nn]

# ---- 301 / 302 / 307 ----
for rid, nn in ((301, '2件：速度 ≥120 时攻击力额外提高 12%（战斗中才有，面板攻击力里没有；按出手时的速度）'),
                (302, '2件：装备者速度 ≥120 时我方全体攻击力提高 8%（按出手时的速度）'),
                (307, '2件：速度 ≥145 时击破特攻额外提高 20%（按出手时的速度；面板击破特攻里已经算进去就关掉）')):
    e, = RL[rid]['p2']['eff']; assert e.get('ms') and not e.get('dy')
    o = e['n']; e['dy'] = 1; e['n'] = nn; KEEP[('rP', o)] = [nn]

# ---- 21041 ----
e = LC[21041]['eff'][0]; assert e['t'] == 'atk' and e['aw'] == 'self' and e['st'] == 3 and e['d'] == 1 and e['v'] == [6.0, 7.0, 8.0, 9.0, 10.0]
o = e['n']; e['t'] = 'dbfAdd'; e['n'] = '光锥【戏法】：对敌人施加负面状态后伤害提高，最多 3 层，持续 1 回合（一次效果给几个敌人挂上算 1 层）'; KEEP[('lc', o)] = [e['n']]

# ---- 引擎 ----
F.rep('        if (eff.dyn && eff.srcS && src) b.dyn = { eff, src, v, n };   // 出手时按施放者当时的属性重算',
      '        if (eff.dyn && (eff.srcS || eff.ms) && src) b.dyn = { eff, src, v, n };   // 出手时按施放者当时的属性重算（固定数值 + 速度门槛的也算，tv 299：以前只认 srcS，tv 211 那 5 条一直按挂上时的速度）')
F.rep('    const beOf = o => num(o.be) + (o.buffs || []).reduce((p, b) => p + (b.kind === "d" && b.st === "be" ? num(b.v) : 0), 0);',
      '    const beOf = o => num(o.be) + (o.buffs || []).reduce((p, b) => p + (b.kind === "d" && b.st === "be" ? num(b.dyn && !b.dyn.eff.srcS ? dbV(b) : b.v) : 0), 0);   // 固定数值 + 速度门槛的按出手时（盗贼公国塔利亚，tv 299）')
F.rep('    const beTeam = () => TEAM0.buffs.reduce((p, z) => p + (z.kind === "d" && z.st === "be" && z.who === "all" ? num(z.v) : 0), 0);',
      '    const beTeam = () => TEAM0.buffs.reduce((p, z) => p + (z.kind === "d" && z.st === "be" && z.who === "all" ? num(z.dyn && !z.dyn.eff.srcS ? dbV(z) : z.v) : 0), 0);\n'
      '    const crBattle = u => { const o = ownerOf(u) || u; let x = num(o.cr, 5); for (const b of [...(o.buffs || []), ...TEAM0.buffs.filter(z => z.who === "all")]) if (b.kind === "d" && b.st === "cr" && !b.ec && !b.sc && !(b.shK && TEAM0.buffs.some(y => y.key === b.shK))) x += num(dbV(b)); return x; };   // 战斗中的暴击率：卡片 + 不带条件、不限伤害类型的暴击率增益（停转的萨尔索图，tv 299）')
F.rep('      if (c.pcd != null && num(u.cd, 50) < num(c.pcd) - 1e-9) return 0;\n',
      '      if (c.pcd != null && num(u.cd, 50) < num(c.pcd) - 1e-9) return 0;\n'
      '      if (c.pcr != null && crBattle(u) < num(c.pcr) - 1e-9) return 0;   // 当前暴击率 ≥X%（停转的萨尔索图，tv 299）\n')
F.rep('    if (c.pcd != null) L.push(`暴击伤害 ≥${c.pcd}% 时`);\n',
      '    if (c.pcd != null) L.push(`暴击伤害 ≥${c.pcd}% 时`);\n    if (c.pcr != null) L.push(`当前暴击率 ≥${c.pcr}% 时`);\n')
# dbfAdd：记下施加者，最外层效果处理完时触发
F.rep('    const batchFx = fn => { fxDepth++; try { return fn(); } finally { fxDepth--; if (!fxDepth) flushNow(); } };\n',
      '    // 我方对敌人施加负面效果：记下施加者（召唤物按主人）和种类，最外层效果处理完时每个施加者触发一次 dbfAdd（tv 299）\n'
      '    const negQ = new Map(); let negFl = 0;\n'
      '    const negAdd = (src, k) => { const o = src ? (ownerOf(src) || src) : null; if (!o || o.kind !== "ally") return; let q = negQ.get(o.id); if (!q) negQ.set(o.id, q = new Set()); q.add(k); if (!fxDepth) flushNeg(); };\n'
      '    const flushNeg = () => { if (negFl || !negQ.size) return; negFl = 1; try { for (let r = 0; r < 3 && negQ.size; r++) { const L = [...negQ]; negQ.clear(); for (const [id, ks] of L) { const o = byId[id]; if (o && !o.gone) teamFire("dbfAdd", o, e => !e.dbfK || ks.has(e.dbfK)); } } } finally { negFl = 0; negQ.clear(); } };\n'
      '    const batchFx = fn => { fxDepth++; try { return fn(); } finally { fxDepth--; if (!fxDepth) { flushNow(); flushNeg(); } } };\n')
F.rep('      for (const tg of tgs) {\n        const kk = teamT ? key',
      '      let neg1 = 0;\n      for (const tg of tgs) {\n        const kk = teamT ? key')
F.rep('        tg.buffs.push(b);\n      }\n    };\n',
      '        tg.buffs.push(b); neg1 = 1;\n      }\n      if (neg1 && onEnemy && NEGST.includes(eff.mode) && amt0 > 0) negAdd(src, eff.mode);   // 施加了负面效果（tv 299）\n    };\n')
F.rep('          setSt(tg, eff, src, srcColor); continue;\n',
      '          setSt(tg, eff, src, srcColor); if (tg.kind === "enemy" && num(eff.value) > 0) negAdd(src, "st"); continue;\n')
F.rep('d = tg.dots.find(z => z.key === key0); } d.n = Math.max(d.n, mx); }',
      'd = tg.dots.find(z => z.key === key0); } d.n = Math.max(d.n, mx); negAdd(own, "dot"); }')
F.rep('          } else put(key0, eff.dk || "持续伤害", add);\n',
      '          } else put(key0, eff.dk || "持续伤害", add);\n          negAdd(own, "dot");\n')
F.rep('          tg.wk = (tg.wk || []).filter(z => z.key !== key); tg.wk.push({ key, el: wl, left: dur > 0 ? dur : Infinity, st: eff.wst || "", own: own.id });\n',
      '          tg.wk = (tg.wk || []).filter(z => z.key !== key); tg.wk.push({ key, el: wl, left: dur > 0 ? dur : Infinity, st: eff.wst || "", own: own.id }); negAdd(own, "weak");\n')
F.rep('          if ((v === 0 && eff.bk) || n <= 0) continue;   // 共用增益键 + 数值 0 = 清掉这组加速（吉尔伽美什施放战技清空兴致）\n',
      '          if ((v === 0 && eff.bk) || n <= 0) continue;   // 共用增益键 + 数值 0 = 清掉这组加速（吉尔伽美什施放战技清空兴致）\n'
      '          if (tg.kind === "enemy" && v < 0) negAdd(src, "spd");   // 给敌人减速 = 施加负面效果（tv 299）\n')
F.rep('      addLog(`${o.name} 击破 ${en.name} 的弱点（${el}属性）：行动延后 25%${extra}`, false, o.color); log[log.length - 1].dd = [r];\n',
      '      addLog(`${o.name} 击破 ${en.name} 的弱点（${el}属性）：行动延后 25%${extra}`, false, o.color); log[log.length - 1].dd = [r];\n'
      '      negAdd(o, "brk");   // 击破附带的裂伤 / 灼烧 / 冻结 / 触电 / 风化 / 纠缠 / 禁锢也是施加负面效果（tv 299）\n')
F.rep('      if (x.msl) e.msLt = x.msl;   // 施放者速度小于 N 才生效（哀歌覆国的诗人，tv 298）\n',
      '      if (x.msl) e.msLt = x.msl;   // 施放者速度小于 N 才生效（哀歌覆国的诗人，tv 298）\n'
      '      if (x.dfk) e.dbfK = x.dfk;   // dbfAdd 只算施加这种负面效果（defRed …，叩问天工的名冶，tv 299）\n')
F.rep('"dotHit", "wkAdd", "aSup", "fatal"];', '"dotHit", "wkAdd", "aSup", "fatal", "dbfAdd"];')
F.rep('["break", "弱点击破时"], ["wkAdd", "我方为敌人添加弱点时"], ["aSup", "我方使用助战技时"]',
      '["break", "弱点击破时"], ["wkAdd", "我方为敌人添加弱点时"], ["dbfAdd", "我方对敌人施加负面效果后"], ["aSup", "我方使用助战技时"]', 2)   # 触发 / 或触发两个下拉（手动事件那份不加）
F.rep('${e.msLt ? `<span class="hint">速度＜${e.msLt}</span>` : ""}',
      '${e.msLt ? `<span class="hint">速度＜${e.msLt}</span>` : ""}${e.dbfK ? `<span class="hint">只算${({ defRed: "防御力降低", vuln: "易伤", resRed: "抗性降低", dot: "持续伤害", weak: "添加弱点", st: "状态", spd: "减速", brk: "弱点击破" })[e.dbfK] || e.dbfK}</span>` : ""}')

log = """<li><b>2026-12-08（差异清单第 169 批）：tv 299（tools/fix299.py）</b>。光锥 / 遗器按官方原文（只影响伤害）：① 新触发「我方对敌人施加负面效果后」（挂上易伤 / 减防 / 减抗 / 虚弱 / 降攻、持续伤害、添加弱点、给敌人挂状态、减速、弱点击破附带的效果时，按施加者触发；一次效果给几个敌人挂上算 1 次）：<b>死水深潜的先驱</b> 4 件“施加负面效果后，上述效果提高 100%，持续 1 回合”以前没做，现在另加暴击率 4%、暴伤 8% / 12%；<b>叩问天工的名冶</b> 4 件【助燃】“施加防御力降低状态后我方全体伤害提高 15%，持续 2 回合，该效果无法叠加”以前每次攻击都给、默认关，改成真的施加了减防才给、两人穿只算一份、默认开；<b>好戏开演</b>【戏法】“施加负面状态后获得一层”以前每次攻击都叠，改成施加负面效果后才叠。② <b>停转的萨尔索图</b>“当前暴击率 ≥50% 时终结技和追加攻击伤害提高 15%”以前没有条件，现在按出手时的暴击率（卡片 + 不带条件的暴击率增益）判断。③ <b>太空封印站 / 不老者的仙舟 / 盗贼公国塔利亚</b>的速度门槛以前按战斗开始时，改成按出手时的速度。④ 修正：tv 211 说“按出手时的速度”的 5 条（赛飞儿神行宝鞋、昔涟三相的因果、星神★阿哈盒中蕴藏的世界）其实一直按战斗开始时的速度，现在真的按出手时。<b>对已有配置</b>：行动顺序不变；穿 / 装这些的角色和上面三位的伤害可能变（战斗中速度跨过门槛、暴击率不到 50%、没施加负面效果时）。萨尔索图 / 三件位面饰品 / 死水 / 好戏开演旧效果关着的，新效果也关着；名冶【助燃】按实际判断，默认开。</li>"""
record = "2026-12-08（差异清单第 169 批）：tv 299（tools/fix299.py）。新触发 dbfAdd（dfk）：117 翻倍、132 助燃 gk、21041 戏法；306 ec.pcr；301 / 302 / 307 dy；b.dyn 认 ms（修 tv 211）。"
F.finish('差异清单第 169 批（死水 / 名冶 / 萨尔索图 / 三件位面 / 好戏开演，dbfAdd）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
K = [[k[0], k[1], v] for k, v in KEEP.items()]
s = s.replace(a0, a0[:-1] + (' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const R4 = u.r4 ? [+u.rA] : []; '
    'if (!(+u.lc === 21041 || R4.includes(117) || R4.includes(132) || [301, 302, 306, 307].includes(+u.rP))) continue; '
    f'const K = {json.dumps(K, ensure_ascii=False)}, off = K.filter(([q, n]) => (u.effects || []).some(e => e.eq === q && e.note === n && e.off)); '
    'applyEquip(u); for (const [q, n, M] of off) for (const m of M) { const z = u.effects.find(e => e.eq === q && e.note === m); if (z) z.off = true; } } }'))
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
