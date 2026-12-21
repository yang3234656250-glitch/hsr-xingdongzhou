"""tv 352（2026-12-21，差异清单第 214 批）
1. 黄泉天赋【残梦】（官方 130804“任意单位施放技能期间使敌方目标陷入负面效果，黄泉获得1点【残梦】……该效果每次施放技能最多触发1次”；
   配置 Avatar_Acheron_00_Ability.json 的 MAvatar_Acheron_00_PassiveUltra / _OnListenDeBuffAdd：
   每次施放技能（OnListenBeforeSkillUse）/ 插入技能（OnListenInsertAbilityStart，追加攻击、欢愉技这类）开始时去掉冷却 RuondDeBuffCD、MDF_SkillUseFlag = 1，
   拿到 1 点就挂上冷却；技能结算后 Flag 清 0；带 MAvatar_Acheron_00_Skill03_Special（黄泉自己的终结技期间）不给；
   秘技进战那一段（CallBackBefore / After_MazeSkillEnterBattle，OnEnterBattleFlag）另算 1 次）。
   引擎新变量 skW = 正在施放的技能 {u 施放者, k 种类, got 已触发过的}（skOpen / skWrap）；效果新字段 DB pca → perCast：
   只在 skW 里、每个 skW 最多 1 次、自己的终结技期间不触发。敌人行动也是施放技能（椒丘结界“敌方目标行动时”官方就在 OnBeforeSkillUse 挂【烬煨】）。
2. 黄泉终结技减抗“持续至终结技结束”（官方 Skill34_Phase02 打完就移除 MAvatar_Acheron_00_AllDamageTypeResistance）：
   伤害增益新字段 DB ue → ultEnd（增益 b.ue）：施放者这次终结技的伤害 / 削韧结算完、队友“攻击后”之前移除；去掉“只算终结技伤害”的范围。
3. 真理医生行迹归纳（官方 Skill02_Phase02：按目标负面效果个数逐层 AddModifier，LayerAddWhenStack 1，没有 LifeTime，文件里没有移除它的地方）：
   stNeg（sn1）从“层数设为负面效果个数”改成“加上负面效果个数”，不会掉（上限 6，1 魂 10）。
4. 真理医生 E2（官方 130502“目标每有1个负面效果，则额外造成20%攻击力……附加伤害。每次追加攻击中最多触发4次”）：XR negN 4。
5. 加拉赫【酩酊】回复（官方 MWAvatar_Gallagher_00_Skill03_DeBuffModifier 的 OnAfterBeingAttacked 挂在每个敌人身上）：
   带 hitSt 的治疗按这次击中的【酩酊】敌人各回复 1 次。
6. 银枝【升格】（官方 Skill01 / 02 / 03_Phase02 都是先按敌人数 AddModifier Passive_Charge 再 DamageByAttackProperty）：
   叠层从“攻击后”改成“施放普攻 / 战技 / 终结技时”，这次攻击就吃到；hitN 在终结技“开大时”按终结技的目标数算。
7. 砂金 E4（官方 130404“触发天赋的追加攻击时，会先使砂金防御力提高40%”）：防御力排在追加攻击前面（pri 1）。
8. 黑天鹅【强化版】杯底端倪（官方 11307102“施放普攻、终结技的攻击后”）：普攻 / 终结技那条减防改成攻击后挂。

用法：python3 tools/fix352.py index.html <官方 json 目录>
"""
import sys, os, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 352
F = Fix(sys.argv[1], TV, sys.argv[2])


def fx(cid):
    return F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}, 'keep': 1})


def mig(cid, old, trig, new, more=()):
    f = fx(cid); f['drop'].append(old); f['trig'][old] = trig; f['map'][old] = new; f['add'] += [new, *more]


# ---------- 1 / 2. 黄泉 ----------
F.has('130804', '任意单位施放技能期间使敌方目标陷入负面效果，黄泉获得#点【残梦】')
F.has('130804', '该效果每次施放技能最多触发#次')
F.has('130804', '使敌方全体全属性抗性降低#，持续至终结技结束')
e = F.eff(1308, '天赋：任意单位施放技能期间使敌方目标陷入负面效果时 +1 残梦'); o = e['n']
assert e['t'] == 'dbfAdd' and e['aw'] == 'all' and e['v'] == 1
e['pca'] = 1
e['n'] = '天赋：任意单位施放技能期间使敌方目标陷入负面效果时 +1 残梦（每次施放技能最多 1 次：普攻 / 战技 / 终结技 / 追加攻击 / 欢愉技 / 忆灵行动 / 敌人行动各算一次施放；黄泉自己的终结技期间不给；敌人回合开始的持续伤害、敌人进场时挂上的不算）'
mig(1308, o, 'dbfAdd', e['n'])
e = F.eff(1308, '天赋：终结技期间敌方全体全属性抗性 −20%'); o = e['n']
assert e['t'] == 'ult' and e['sc'] == 'u' and e['d'] == 1
del e['sc']; e['ue'] = 1
e['n'] = '天赋：终结技期间敌方全体全属性抗性 −20%（5 魂 22%），持续至终结技结束'
mig(1308, o, 'ult', e['n'])

# ---------- 3 / 4. 真理医生 ----------
F.hast(1305, '归纳', '施放战技时，目标每有#个负面效果，真理医生暴击率提高#、暴击伤害提高#，该效果最多叠加#层')
for frag, new in (('行迹归纳：施放战技时目标每有 1 个负面效果暴击率 +2.5%', '行迹归纳：施放战技时目标每有 1 个负面效果叠 1 层，每层暴击率 +2.5%，最多 6 层（1 魂 10 层；按施放时主目标身上的负面效果个数往上叠，整场不会掉）'),
                  ('行迹归纳：每层暴击伤害 +5%', '行迹归纳：每层暴击伤害 +5%（层数同上，整场累加不会掉）')):
    e = F.eff(1305, frag); o = e['n']; assert e['sn1'] == 1 and e['ste'] == [1, 10]
    e['n'] = new; mig(1305, o, 'skill', new)
F.has('r:130502', '目标每有#个负面效果，则额外造成等同于真理医生#攻击力的虚数属性附加伤害。该效果在每次追加攻击中最多触发#次')
R = [r for r in F.XR['1305'] if r['k'] == 'e2']; assert len(R) == 1 and R[0]['v'] == [0.6]
R[0].update(v=[0.2], negN=4, n='E2：追加攻击目标每有 1 个负面效果额外 20% 攻击力附加伤害，最多 4 次（按主目标当时的负面效果数）')

# ---------- 5. 加拉赫 ----------
F.has('130104', '陷入【酩酊】状态的目标每次受到我方角色攻击后，会回复攻击者#点生命值')
e = F.eff(1301, '天赋：陷入【酩酊】的敌人受到我方攻击后'); o = e['n']; assert e['hst'] == '酩酊' and e['t'] == 'atk'
e['n'] = '天赋：陷入【酩酊】的敌人受到我方攻击后，回复攻击者生命值（这次攻击击中几个【酩酊】的敌人就回复几次）'
mig(1301, o, 'atk', e['n'])

# ---------- 6. 银枝 ----------
F.has('130204', '施放普攻、战技、终结技时，每击中#个敌方目标，为银枝恢复#点能量并获得#层【升格】')
F.has('r:130201', '每层【升格】额外使暴击伤害提高#')
L = F.C[1302]['eff']; e = F.eff(1302, '天赋：每击中 1 个敌方目标获得 1 层【升格】'); o = e['n']
assert e['t'] == 'atk' and e['ph'] == 1 and e['aw'] == 'self'
e['t'] = 'skill'; e['o'] = 'basic'; del e['aw']
e['n'] = '天赋：施放普攻 / 战技时每击中 1 个敌方目标获得 1 层【升格】，暴击率 +2.5%（3 魂 2.8%），最多 10 层（4 魂 12 层；按敌人卡数量；先叠层再造成伤害，这次攻击就吃到）'
e2 = copy.deepcopy(e); e2['t'] = 'ult'; del e2['o']
e2['n'] = '天赋：施放终结技时每击中 1 个敌方目标获得 1 层【升格】（同上，先叠层再造成伤害）'
L.insert(L.index(e) + 1, e2); mig(1302, o, 'atk', e['n'], [e2['n']])
E1 = [r for r in F.C[1302]['eid'] if r['r'] == 1][0]['eff']; e = F.eff(1302, 'E1 审美王国的缺口', 1); assert e['t'] == 'atk'
e['t'] = 'skill'; e['o'] = 'basic'; del e['aw']
e['n'] = 'E1 审美王国的缺口：每层【升格】额外使暴击伤害 +4%（施放普攻 / 战技时叠的，层数同天赋）'
e2 = copy.deepcopy(e); e2['t'] = 'ult'; del e2['o']; e2['n'] = 'E1：施放终结技时叠的【升格】同样 +4% 暴击伤害'
E1.insert(E1.index(e) + 1, e2)

# ---------- 7. 砂金 ----------
F.has('r:130404', '触发天赋的追加攻击时，会先使砂金防御力提高#，持续#回合')
e = F.eff(1304, 'E4 意外绞刑：触发天赋的追加攻击时先使砂金防御力 +40%', 4); assert e['t'] == 'cnt' and 'pri' not in e
e['pri'] = 1; e['n'] = 'E4 意外绞刑：触发天赋的追加攻击时先使砂金防御力 +40%，持续 2 回合（这次追加攻击和宾果的护盾就吃到）'; F.touch(1304)

# ---------- 8. 黑天鹅 ----------
F.hast(1307, '杯底端倪', '施放普攻、终结技的攻击后，也会有#的基础概率使受到攻击的敌方目标陷入战技的防御力降低效果，持续#回合')
e = F.eff(1307, '行迹杯底端倪：施放普攻、终结技的攻击后'); o = e['n']; assert e['t'] == 'basic' and e['o'] == 'ult'
e['t'] = 'atk'; del e['o']; e['aw'] = 'self'; e['aa'] = ['basic', 'ebasic', 'ult']
e['n'] = '行迹杯底端倪：施放普攻、终结技的攻击后，受到攻击的敌方目标也会陷入战技的防御力降低效果，持续 3 回合（攻击后才挂，这次攻击自己吃不到）'
mig(1307, o, 'basic', e['n'])

# ---------- 引擎 ----------
F.rep('      if (x.phr) e.phR = x.phr; ', '      if (x.pca) e.perCast = 1;   // 只在施放技能期间、每次施放最多 1 次、自己终结技期间不触发（黄泉【残梦】，tv 352）\n      if (x.ue) e.ultEnd = 1;     // 伤害增益持续到施放者这次终结技结束（黄泉减抗，tv 352）\n      if (x.phr) e.phR = x.phr; ')
F.rep('    const negQ = new Map(); let negFl = 0;',
      '    // 正在施放的技能：u 施放者、k 种类、got 这次已触发过的“每次施放最多 1 次”效果；skL = 最近一次（伤害结算晚一步，消灭敌人时用）（tv 352）\n'
      '    let skW = null, skL = null;\n'
      '    const skOpen = (u, k) => { skL = skW = { u, k, got: {} }; };\n'
      '    const skWrap = (u, k, fn) => { const p = skW; skOpen(u, k); try { return fn(); } finally { skW = p; } };\n'
      '    const negQ = new Map(); let negFl = 0;')
F.rep('      if (eff.perT) { const k = (src ? src.id : "ev") + ":t:" + eff.id;',
      '      if (eff.perCast) {   // 任意单位施放技能期间，每次施放最多 1 次；自己终结技期间不触发（黄泉【残梦】，tv 352）\n'
      '        const H = src ? (ownerOf(src) || src) : null, k = (src ? src.id : "ev") + ":" + eff.id;\n'
      '        if (!skW || skW.got[k] || (skW.k === "u" && H && skW.u && skW.u.id === H.id)) return; skW.got[k] = 1; }\n'
      '      if (eff.perT) { const k = (src ? src.id : "ev") + ":t:" + eff.id;')
F.rep('    const supCast = (actor, freeWhy) => {', '    const supCast = (actor, freeWhy) => skWrap(SUP.H, "z", () => supCast0(actor, freeWhy));\n    const supCast0 = (actor, freeWhy) => {')
F.rep('try { return doFua0(...a); } finally { atkCtx = p; } };', 'try { return a[3] ? doFua0(...a) : skWrap(a[0], "f", () => doFua0(...a)); } finally { atkCtx = p; } };')
F.rep('    const castAct = (u, k, src, noE) => {\n', '    const castAct = (u, k, src, noE) => skWrap(u, "c", () => castAct0(u, k, src, noE));\n    const castAct0 = (u, k, src, noE) => {\n')
F.rep('    const castOther = (u, why) => {\n', '    const castOther = (u, why) => skWrap(u, "u", () => castOther0(u, why));\n    const castOther0 = (u, why) => {\n')
F.rep('    const castUlt = where => {\n', '    const castUlt = where => skWrap(swU, "u", () => castUlt0(where));\n    const castUlt0 = where => {\n')
F.rep('        actSeq++; atkCtx = { u, k: "e" };\n', '        actSeq++; atkCtx = { u, k: "e" }; skOpen(u, "e");\n')
F.rep('        if (dmg === "yes" || (dmg === "ult" && u === swU && sw.inUlt)) atkAct(u, false, "el");\n      }\n',
      '        if (dmg === "yes" || (dmg === "ult" && u === swU && sw.inUlt)) atkAct(u, false, "el");\n      }\n      skW = null;\n')
# 普通回合
F.rep('      actor.turns++; turnSeq++; ntSeq++; actSeq++;', '      skW = null; actor.turns++; turnSeq++; ntSeq++; actSeq++;')
F.rep('        dotTick(actor); fireAll("eturn", actor);', '        dotTick(actor); if (!rec.frz) skOpen(actor, "en"); fireAll("eturn", actor);   // 敌人行动 = 施放技能（从“敌方目标行动时”起算，回合开始的持续伤害不算；tv 352）')
F.rep('      if (actor.sm && byId[actor.sm.owner]) {\n        const o = byId[actor.sm.owner], prev = evTarget; evTarget = actor;',
      '      if (actor.kind === "ally" && actor.sm && !isCd(actor)) skOpen(actor, "m");\n      if (actor.sm && byId[actor.sm.owner]) {\n        const o = byId[actor.sm.owner], prev = evTarget; evTarget = actor;')
F.rep('      if (rec.act) rec.spShort = onAction(actor, rec.act);\n', '      if (rec.act) { skOpen(actor, "a"); rec.spShort = onAction(actor, rec.act); }\n')
F.rep('      allyAct(actor, false);\n      if (!isCd(actor) && actor.kind !== "aha") settle();   // 任意目标行动后\n',
      '      allyAct(actor, false); skW = null;\n      if (!isCd(actor) && actor.kind !== "aha") settle();   // 任意目标行动后\n')
# 额外回合
F.rep('        swU.acting = true;\n        for (const e of fx(swU, "xturn"))', '        swU.acting = true; skOpen(swU, "a");\n        for (const e of fx(swU, "xturn"))', 2)
F.rep('        if (u.sm && byId[u.sm.owner]) {   // 忆灵的额外回合', '        if (!rec.supTurn) skOpen(u, "a");\n        if (u.sm && byId[u.sm.owner]) {   // 忆灵的额外回合')
F.rep('        settle();\n        clearConv();\n', '        skW = null; settle();\n        clearConv();\n', 3)
# 进战：秘技那一段合起来算 1 次；转阶段重放开怪秘技同样
F.rep('      const OPN = openerId(U); openPh = 1;\n', '      const OPN = openerId(U); openPh = 1;\n      const MZ = { u: null, k: "maze", got: {} }, apS = (e, u) => { skW = /秘技/.test(e.note || "") ? MZ : null; try { apply(e, u, u.color); } finally { skW = null; } };   // 秘技进战那一段：每次施放最多 1 次的效果合起来算 1 次（tv 352）\n')
for c in ('if (preEff(e) && e.type !== "cast")', 'if (!preEff(e) && e.type !== "cast" && !(num(e.spGe) > 0))', 'if (!preEff(e) && e.type !== "cast" && num(e.spGe) > 0)'):
    F.rep('for (const [u, L] of S0) for (const e of L) ' + c + ' apply(e, u, u.color);', 'for (const [u, L] of S0) for (const e of L) ' + c + ' apS(e, u);')
F.rep('for (const [u, F] of L) for (const e of F) { apply(e, u, u.color); n++; }', 'skWrap(null, "maze", () => { for (const [u, F] of L) for (const e of F) { apply(e, u, u.color); n++; } });')
# 消灭敌人（伤害结算晚一步）：算在造成伤害的那次施放里；持续伤害打死的不算
F.rep('try { fireEv("kill", killer); } finally { killEn = k0; } }', 'const w0 = skW; if (!skW && killK && killK !== "d") skW = skL; try { fireEv("kill", killer); } finally { killEn = k0; skW = w0; } }')
F.rep('      fireAll("ekill", en);   //', '      { const w0 = skW; if (!skW && killK && killK !== "d") skW = skL; try { fireAll("ekill", en); } finally { skW = w0; } }   //')
# 终结技结束时移除的增益
F.rep('        if (eff.lSt && src) b.lst = [src.id, String(eff.lSt)];\n', '        if (eff.lSt && src) b.lst = [src.id, String(eff.lSt)];\n        if (eff.ultEnd && src) b.ue = 1;\n')
F.rep('    const atkAct = (who, fromFua, act) => {', '    const ultEndF = who => { if (!who) return; const f = b => !(b.ue && b.src === who.id); for (const z of [...U, EV0, TEAM0]) if (z.buffs && z.buffs.some(b => b.ue)) z.buffs = z.buffs.filter(f); };   // “持续至终结技结束”的增益（黄泉减抗，tv 352）\n    const atkAct = (who, fromFua, act) => {')
F.rep('jdHit(who, fromFua ? "f" : ACT2K[act]); atkNowF = 0; teamFire("atk"', 'jdHit(who, fromFua ? "f" : ACT2K[act]); if (!fromFua && act === "ult") ultEndF(who); atkNowF = 0; teamFire("atk"')
F.rep('      if (u.atkUlt !== false) atkAct(u, false, "ult");\n', '      if (u.atkUlt !== false) atkAct(u, false, "ult"); else ultEndF(u);\n')
# 归纳：往上叠
F.rep('n = Math.min(lim > 0 ? lim : 99, negOf(en0)); }   // 层数 = 主目标的负面效果个数（真理医生归纳，tv 255）',
      'n = Math.min(lim > 0 ? lim : 99, (old ? old.n || 1 : 0) + negOf(en0)); }   // 每个负面效果叠 1 层，整场不会掉（真理医生归纳，tv 352；tv 255 起曾写成“设为”）')
# 酩酊：每个击中的敌人各回复 1 次
F.rep('      if (eff.type === "heal" && HEALM.includes(eff.mode)) { doHeal(eff, src, srcColor); return; }',
      '      if (eff.type === "heal" && HEALM.includes(eff.mode)) { const nH = eff.hitSt ? Math.max(1, hitEns().filter(z => hasSt(z, eff.hitSt)).length) : 1; for (let i = 0; i < nH; i++) doHeal(eff, src, srcColor); return; }   // hitSt：这次攻击击中几个有这个状态的敌人就回复几次（加拉赫【酩酊】，tv 352）')
# 开大时（lastAct 还没换成终结技）按终结技的目标数
F.rep('      const k = { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", fua: "f" }[a && a.lastAct], e = who && k ? dmgEntry(who, k) : null, tg = e ? e.tg : 1;',
      '      const k = atkCtx && atkCtx.u === a && atkCtx.k === "u" ? "u" : { basic: "b", ebasic: "b2", skill: "s", fskill: "s", ult: "u", fua: "f" }[a && a.lastAct], e = who && k ? dmgEntry(who, k) : null, tg = e ? e.tg : 1;   // “开大时”的效果按终结技的目标数（银枝【升格】，tv 352）')
# 编辑器提示
F.rep('${e.smMem ? `<span class="hint">只算忆灵登场</span>` : ""}', '${e.smMem ? `<span class="hint">只算忆灵登场</span>` : ""}${e.perCast ? `<span class="hint">每次施放技能最多 1 次</span>` : ""}${e.ultEnd ? `<span class="hint">到终结技结束</span>` : ""}')

log = """<li><b>2026-12-21（差异清单第 214 批）：tv 352（tools/fix352.py）</b>。① <b>黄泉【残梦】每次施放技能最多 +1</b>（官方 130804“任意单位施放技能期间使敌方目标陷入负面效果，黄泉获得 1 点【残梦】……该效果每次施放技能最多触发 1 次”）：以前一次技能里每条施加负面的效果各 +1（椒丘 1 次战技 +6），现在普攻 / 战技 / 终结技 / 追加攻击 / 欢愉技 / 忆灵行动 / 敌人行动各算一次施放、每次最多 1 点（新字段 perCast，引擎变量 skW = 正在施放的技能）；敌人回合开始的持续伤害（【奥迹】叠层）、敌人进场挂上的（自己 4 魂易伤、黑天鹅杯底端倪）不算；秘技进战那一段合起来算 1 次；黄泉自己的终结技期间不给（官方配置 MAvatar_Acheron_00_PassiveUltra 的冷却和 Skill03_Special 判断）。椒丘结界里敌人行动时挂【烬煨】是在敌人施放技能时，照算。② <b>黄泉终结技减抗</b>“持续至终结技结束”：以前留到黄泉下个回合，队友的终结技也吃到 −20%，现在这次终结技打完就移除（新字段 ultEnd）。③ <b>真理医生行迹归纳</b>：官方配置是按目标负面效果个数逐层往上叠、整场不掉（上限 6，1 魂 10），以前每次战技重设成当时的个数（目标没负面效果就清零，1 魂开局 4 层也没用）。④ <b>真理医生 2 魂</b>附加伤害按主目标实际负面效果数 × 20%，最多 4 次（以前固定按 3 个）。⑤ <b>加拉赫【酩酊】</b>：“陷入【酩酊】状态的目标每次受到我方角色攻击后，会回复攻击者 640 点生命值”，打到几个酩酊的敌人就回复几次（以前每次攻击只回复 1 次）。⑥ <b>银枝【升格】</b>（含 1 魂暴伤）先叠层再造成伤害，这次攻击就吃到（官方技能配置的先后）。⑦ <b>砂金 4 魂</b>“触发天赋的追加攻击时，会先使砂金防御力提高 40%”：第 1 次追加攻击和宾果的护盾也吃到。⑧ <b>黑天鹅杯底端倪</b>“施放普攻、终结技的攻击后”才挂减防，这次攻击自己不吃。<b>对已有配置</b>：带黄泉的队伍【残梦】变少，黄泉开大次数会减少、时间推后（例：黄泉 + 佩拉 + 银狼 + 椒丘、3 个敌人，都勾自动开大，AV 350 内开大 8 次 → 3 次）；带加拉赫的队伍治疗量变多（遐蝶【新蕊】等跟着变，要放了敌人卡才有）；砂金 4 魂护盾变厚；其余只影响伤害数字。没有这几个角色的队伍行动顺序不变（全部 99 个角色模板分 25 组、0 / 6 魂新旧两版逐字对比过）。</li>"""
record = "2026-12-21（差异清单第 214 批）：tv 352（tools/fix352.py）。黄泉【残梦】每次施放技能最多 1 次（perCast / skW）、终结技减抗到终结技结束（ue）；真理医生归纳逐层累加、E2 negN 4；加拉赫酩酊按敌人数回复；银枝升格先叠再打；砂金 E4 先加防；黑天鹅杯底端倪攻击后挂。"
F.finish('差异清单第 214 批（黄泉残梦每次施放 1 次、终结技减抗、归纳累加、酩酊按敌人数、升格先叠）', log, record)
print('done tv', TV)
