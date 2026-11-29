"""tv 194（2026-11-29）：差异清单第 68 批（模板字段 tc / kd / v6 / d6 / brkAct 被注释吞掉、光锥 夜色流光溢彩 / 那无数个春天 / 回到大地的飞行）
官方原文和参数：Mar-7th StarRailRes index_new/cn/light_cone_ranks.json（参数 params[叠影-1]）。

0. 新发现（引擎 bug）：dbEffects 里有一行
     if (x.ku) …; if (x.nmin != null) …; if (x.slowMin) e.slowMin = 1;   // 注释   // 注释 if (x.tc != null) e.turnCap = x.tc; … if (x.kd) e.killDot = x.kd; … if (x.v6 …) … if (x.d6 …) … if (x.brkAct) …
   后面这几句都在 `//` 注释里，从来没执行过：模板字段 tc（瓦尔特【失重】受击推条每个目标每回合最多 8 次）、kd（卡芙卡行迹掠夺 / 桑博 E2 只算
   身上有触电 / 风化的敌人被消灭）、v6 / d6（卡芙卡秘技、桑博天赋 6 魂数值）、brkAct（姬子 E4 只算战技造成的击破）都没写到卡片上。
   拆成单独几行；老存档：这 4 个角色的卡片按说明从模板补上缺的字段（applyEquip 重建星魂效果）。
1. 夜色流光溢彩 23026“我方角色每次攻击时，使装备者获得1层【歌咏】……最多叠加#2层。装备者施放终结技时，移除【歌咏】并获得【华彩】”：
   页面【歌咏】叠满 5 层后一直在，没有移除。歌咏加 bk gy，新加一条 erbuff 方式 clr（数值 0，同 bk：清掉这组充能效率）t ult。
   引擎：erbuff 方式 clr = 移除施放者给的这组充能效率增益。开大返还的 5 点能量仍在终结技效果之前结算（页面的固定顺序），按移除前的充能效率算（存疑）。
2. 那无数个春天 23029“装备者施放普攻、战技、终结技攻击敌方目标后……”：两条 t atk aw self 加 aa [basic, ebasic, skill, fskill, ult]（追加攻击不算）。
   “【穷寇】期间装备者无法对其施加【卸甲】”没做（只影响伤害，记在清单）。
3. 回到大地的飞行 23034“当装备者对我方单体角色施放战技或终结技后，装备者恢复#1点能量，同时使技能目标获得1层【圣咏】……
   装备者每对我方单体角色施放#5次战技或终结技后，恢复1个战技点”：以前回能 / 战技点 / 圣咏都不看这次技能是不是对我方单体施放。
   新条件 sat（字段 sAlly）：装备者自己（不算光锥 / 遗器 / 星魂来源标记 eq 的效果）这次动作（战技 / 终结技，按 atkCtx.k）的效果里
   有目标是 skpick（m）/ ultpick（m）/ 某个其他我方角色的，才算“对我方单体角色施放”。nth（每 2 次）只数满足条件的那几次。
   圣咏战技那条目标 $ally → skpick（同 tv 193 金血铭刻的时代）。
用法：python3 tools/fix194.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 194
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
L = {l['id']: l for l in F.DB['lcs']}
col = lambda lid, k: [p[k] for p in LR[str(lid)]['params']]
r4 = lambda v: round(v * 100, 4)

# ---------- 0. dbEffects 被注释吞掉的字段 ----------
OLD0 = ('      if (x.ku) e.killU = 1; if (x.nmin != null) e.negMin = x.nmin; if (x.slowMin) e.slowMin = 1;   // 主目标处于减速（瓦尔特 E2）   // 主目标负面效果数 ≥N（佩拉天赋）'
        ' if (x.tc != null) e.turnCap = x.tc;   // 每个目标每回合最多触发 N 次（瓦尔特【失重】受击推条）'
        ' if (x.kd) e.killDot = x.kd;   // 只算有这种持续伤害的敌人被消灭（卡芙卡行迹掠夺）'
        ' if (x.v6 != null) e.v6 = x.v6; if (x.d6 != null) e.d6 = x.d6;   // 6 魂起换一组数值（卡芙卡秘技的触电）'
        ' if (x.brkAct) e.brkAct = x.brkAct;   // 只算这种动作造成的击破（姬子 E4）   // 只算施放终结技消灭敌人')
i = F.s.index('      if (x.ku) e.killU = 1; if (x.nmin != null) e.negMin = x.nmin;')
j = F.s.index('\n', i)
line = F.s[i:j]
assert line.startswith(OLD0), line[:400]
tail = line[len(OLD0):]
NEW0 = ('      if (x.ku) e.killU = 1;   // 只算施放终结技消灭敌人' + tail + '\n'
        '      if (x.nmin != null) e.negMin = x.nmin;   // 主目标负面效果数 ≥N（佩拉天赋）\n'
        '      if (x.slowMin) e.slowMin = 1;   // 主目标处于减速（瓦尔特 E2）\n'
        '      if (x.tc != null) e.turnCap = x.tc;   // 每个目标每回合最多触发 N 次（瓦尔特【失重】受击推条）（tv 194 以前这几句被前面的注释吞掉了，没生效）\n'
        '      if (x.kd) e.killDot = x.kd;   // 只算有这种持续伤害的敌人被消灭（卡芙卡行迹掠夺）\n'
        '      if (x.v6 != null) e.v6 = x.v6; if (x.d6 != null) e.d6 = x.d6;   // 6 魂起换一组数值（卡芙卡秘技的触电）\n'
        '      if (x.brkAct) e.brkAct = x.brkAct;   // 只算这种动作造成的击破（姬子 E4）')
F.s = F.s[:i] + NEW0 + F.s[j:]
print('tail', repr(tail[:80]))
CH0 = [1003, 1004, 1005, 1108]
for cid in CH0:
    c = F.C[cid]; ks = [k for e in c['eff'] + sum([r.get('eff', []) for r in c.get('eid', [])], []) for k in ('tc', 'kd', 'v6', 'd6', 'brkAct') if k in e]
    assert ks, cid

# ---------- 1. 夜色流光溢彩 ----------
d = LR['23026']['desc']
assert '我方角色每次攻击时，使装备者获得1层【歌咏】，每层【歌咏】使装备者的能量恢复效率提高#1[f1]%，最多叠加#2[i]层。装备者施放终结技时，移除【歌咏】并获得【华彩】' in d, d
assert [r4(x) for x in col(23026, 0)] == [3, 3.5, 4, 4.5, 5] and col(23026, 1) == [5] * 5 and col(23026, 4) == [1] * 5
assert [r4(x) for x in col(23026, 3)] == [48, 60, 72, 84, 96] and [r4(x) for x in col(23026, 2)] == [24, 28, 32, 36, 40]
E = L[23026]['eff']
g = [x for x in E if x['y'] == 'erbuff']; assert len(g) == 1 and g[0]['t'] == 'atk' and g[0]['st'] == 5 and g[0]['v'] == [3, 3.5, 4, 4.5, 5] and 'bk' not in g[0]
g[0]['bk'] = 'gy'
N26 = '光锥：施放终结技时移除【歌咏】（充能效率回到没有歌咏）'
E.insert(E.index(g[0]) + 1, {"y": "erbuff", "t": "ult", "tg": "self", "v": 0, "m": "clr", "bk": "gy", "n": N26})
assert [x['d'] for x in E if x['y'] == 'dbuf'] == [1, 1]
F.rep('          const old = tg.buffs.find(b => b.key === key), lim = Math.round(num(eff.stack));\n',
      '          if (eff.mode === "clr") { tg.buffs = tg.buffs.filter(b => b.key !== key); continue; }   // 移除这组充能效率增益（夜色流光溢彩：施放终结技时移除【歌咏】，tv 194）\n'
      '          const old = tg.buffs.find(b => b.key === key), lim = Math.round(num(eff.stack));\n')

# ---------- 2. 那无数个春天 ----------
d = LR['23029']['desc']
assert '装备者施放普攻、战技、终结技攻击敌方目标后，有#2[i]%的基础概率使其陷入【卸甲】状态' in d and '期间装备者无法对其施加【卸甲】' in d, d
assert [r4(x) for x in col(23029, 2)] == [10, 12, 14, 16, 18] and [r4(x) for x in col(23029, 5)] == [14, 16, 18, 20, 22] and col(23029, 3) == [2] * 5
E = L[23029]['eff']; assert len(E) == 2
OLD29 = {}
for x in E:
    assert x['t'] == 'atk' and x['aw'] == 'self' and 'aa' not in x
    x['aa'] = ["basic", "ebasic", "skill", "fskill", "ult"]
    o = x['n']; x['n'] = o.replace('攻击后', '施放普攻 / 战技 / 终结技攻击后', 1) if '攻击后' in o else o.replace('：', '：施放普攻 / 战技 / 终结技攻击后，', 1); assert x['n'] != o; OLD29[o] = x['n']

# ---------- 3. 回到大地的飞行 ----------
d = LR['23034']['desc']
assert '当装备者对我方单体角色施放战技或终结技后，装备者恢复#1[f1]点能量，同时使技能目标获得1层【圣咏】' in d and '装备者每对我方单体角色施放#5[i]次战技或终结技后，恢复1个战技点' in d, d
assert col(23034, 0) == [6, 6.5, 7, 7.5, 8] and [r4(x) for x in col(23034, 1)] == [15, 17.25, 19.5, 21.75, 24] and col(23034, 2) == [3] * 5 and col(23034, 3) == [3] * 5 and col(23034, 4) == [2] * 5
E = L[23034]['eff']; assert len(E) == 5
OLD34 = {}
NEWN34 = {
    '再启程': '光锥：对我方单体施放终结技后恢复能量（这次终结技要有我方单体目标）',
    '对我方单体施放战技后': '光锥：对我方单体施放战技后恢复能量（这次战技要有我方单体目标）',
    '光锥【圣咏】：对我方单体施放战技后目标伤害提高，最多 3 层，持续 3 回合（目标 = 模板里的第一个队友）': '光锥【圣咏】：对我方单体施放战技后目标伤害提高，最多 3 层，持续 3 回合（目标按“每次战技目标”）',
    '光锥【圣咏】：对我方单体施放终结技后同样叠加': '光锥【圣咏】：对我方单体施放终结技后同样叠加（目标按“每次大招目标”）',
    '再启程：每对我方单体角色施放 2 次战技或终结技后，恢复 1 个战技点': '再启程：每对我方单体角色施放 2 次战技或终结技后，恢复 1 个战技点（只数有我方单体目标的那几次）',
}
for x in E:
    o = x['n']; assert o in NEWN34, o
    assert 'sat' not in x
    x['sat'] = 1; x['n'] = NEWN34[o]; OLD34[o] = x['n']
    if x['y'] == 'dbuf' and x['t'] == 'skill': assert x['tg'] == '$ally'; x['tg'] = 'skpick'
OLDA34 = '光锥【圣咏】：对我方单体施放战技后目标伤害提高，最多 3 层，持续 3 回合（目标 = 模板里的第一个队友）'
NEWA34 = NEWN34[OLDA34]
F.rep('      if (x.spg) e.spGe = x.spg;   //', '      if (x.sat) e.sAlly = 1;   // 这次战技 / 终结技要对我方单体施放（回到大地的飞行，tv 194）\n      if (x.spg) e.spGe = x.spg;   //')
F.rep('      if (num(eff.spGe) > 0 && spMax < num(eff.spGe)) return;',
      '      if (eff.sAlly && !aimAlly(src, eff)) return;   // 这次战技 / 终结技对我方单体角色施放才生效（tv 194）\n'
      '      if (num(eff.spGe) > 0 && spMax < num(eff.spGe)) return;')
F.rep('    const ACT2K = { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", el: "e" };',
      '    const ACT2K = { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", el: "e" };\n'
      '    // 这次战技 / 终结技是不是对我方单体角色施放：装备者自己的效果（不算光锥 / 遗器 / 星魂）里，这个触发有目标是 skpick / ultpick / 某个其他我方角色的（tv 194）\n'
      '    const aimAlly = (src, eff) => { const H = src && (ownerOf(src) || src); if (!H) return false;\n'
      '      const k = atkCtx && atkCtx.u === src && (atkCtx.k === "s" || atkCtx.k === "u") ? atkCtx.k : eff.trigger === "skill" ? "s" : eff.trigger === "ult" ? "u" : ""; if (!k) return false;\n'
      '      const tr = k === "s" ? "skill" : "ult";\n'
      '      return (H.effects || []).some(e => { if (e.eq || !(e.trigger === tr || e.or === tr)) return false; const g = String(e.target || ""), z = byId[g];\n'
      '        return g === (k === "s" ? "skpick" : "ultpick") || g === (k === "s" ? "skpickm" : "ultpickm") || g.startsWith("withm:") || !!(z && z !== H && z.kind === "ally" && !z.sm); }); };')

log = """<li><b>2026-11-29（差异清单第 68 批）：tv 194（tools/fix194.py）</b>。① <b>新发现的页面错误</b>：套模板时有一行代码被前面的 // 注释吞掉了，几个模板字段从来没写到卡片上——<b>瓦尔特</b>【失重】受击推条“每个目标每回合最多 8 次”（以前不限次数）、<b>卡芙卡</b>行迹掠夺 / <b>桑博</b> E2“只算身上有触电 / 风化的敌人被消灭”（以前任何敌人被消灭都算）、卡芙卡秘技和桑博天赋的 6 魂数值、<b>姬子</b> E4“只算战技造成的弱点击破”（以前任何击破都算）。拆开以后这几条按模板说明生效，老存档的卡片自动补上。② <b>夜色流光溢彩</b>（官方原文“装备者施放终结技时，移除【歌咏】并获得【华彩】”）：以前【歌咏】叠满 5 层后充能效率一直 +15%～25%，现在施放终结技时移除（之后再按攻击重新叠；开大返还的 5 点能量仍按移除前的充能效率算，页面里返还排在终结技效果之前）。③ <b>那无数个春天</b>（“装备者施放普攻、战技、终结技攻击敌方目标后”施加【卸甲】）：追加攻击不再施加 / 刷新【卸甲】【穷寇】。④ <b>回到大地的飞行</b>（“当装备者对我方单体角色施放战技或终结技后，装备者恢复 6～8 点能量……每对我方单体角色施放 2 次战技或终结技后，恢复 1 个战技点”）：以前不管战技 / 终结技是不是对我方单体施放都给；现在要这次动作有我方单体目标（看装备者自己技能效果的目标是不是“每次战技目标 / 每次大招目标 / 某个队友”，新条件 sAlly），比如知更鸟、花火的终结技不再给；【圣咏】战技那条目标改成“每次战技目标”。<b>对已有配置</b>：瓦尔特（敌人一回合里被打超过 8 次时推条变少）、卡芙卡 / 桑博 / 姬子（开了“我方伤害扣敌人生命值”或有击破时能量 / 充能可能变少）、装了夜色流光溢彩的角色（开大后充能效率掉回去，下一次开大可能变晚）、装了回到大地的飞行而技能不是对我方单体的角色（能量 / 战技点变少），行动顺序可能变化；其余不变。老存档自动迁移，原来关着的效果仍关着。</li>"""
record = """2026-11-29（差异清单第 68 批）：tv 194（tools/fix194.py）。修 dbEffects 被注释吞掉的 tc / kd / v6 / d6 / brkAct（瓦尔特、卡芙卡、桑博、姬子）；光锥 23026 歌咏施放终结技时移除（erbuff 方式 clr）；23029 卸甲 / 穷寇加 aa（不含追加攻击）；23034 新条件 sat（sAlly，对我方单体施放）+ 圣咏战技 skpick。"""
F.finish('差异清单第 68 批（模板字段被注释吞掉、夜色流光溢彩歌咏移除、那无数个春天、回到大地的飞行）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda o: json.dumps(o, ensure_ascii=False)
REN = {**OLD29, **OLD34}
body = (f'const CH0 = {J(CH0)}, LCS = [23026, 23029, 23034], REN = {J(REN)}, KS = ["killDot", "turnCap", "v6", "d6", "brkAct"]; '
        'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const T = tplOf(u), a = T && CH0.includes(T.id), b = LCS.includes(+u.lc); if (!a && !b) continue; '
        'if (a) for (const e of u.effects) { if (e.eq) continue; const x = T.eff.find(q => q.n === e.note); if (!x) continue; const [z] = dbEffects([x], u, null, 1); if (z.type !== e.type) continue; for (const k of KS) if (z[k] != null && e[k] == null) e[k] = z[k]; } '
        'const off = {}; for (const e of u.effects) if (e.eq === "lc" && REN[e.note]) off[REN[e.note]] = !!e.off; '
        f'const o34 = b && +u.lc === 23034 && u.effects.find(e => e.eq === "lc" && e.note === {J(OLDA34)}); '
        'const skOther = u.effects.some(e => !e.eq && e.target === "skpick"); '
        'if (o34 && o34.target && o34.target !== "skpick" && s.units.some(x => x.id === o34.target) && !skOther && !(Array.isArray(u.skTargets) && u.skTargets.some(Boolean))) u.skTargets = [o34.target]; '
        'applyEquip(u); '
        'for (const e of u.effects) if (e.eq === "lc" && off[e.note] !== undefined) { if (off[e.note]) e.off = true; else delete e.off; } '
        '} ')
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); {body}}} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
