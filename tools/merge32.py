"""合回 claude.ai 页面第 491 版（1797819157-f328，本地提交 ed719ca，2026-12-21 晚敌人第 32 批，没推上仓库）里仓库没有的部分。
原脚本 tools/enemy32.py 写在项目文档「敌人任务-2026-12-21-敌人第32批-未推送补丁.md」里，是在 904ce2f（tv 352）上跑的；
仓库之后 tv 356 另做了一版“敌人第 32 批”（同一批被召唤的形态，名字后缀不同：（不老仙）/（承露天人）/（诡弈砂金·败罚）），
所以这里**不再加 A 部分的 5 个形态**、也不做 B4（tv 356 的 hpFloor 已经是“生命值最低为1”），只合回 B1 / B2 / B3 / B5：
  B1 丰饶玄鹿三个版本【斑龙触】`sk.frt` + 嘉实之杪【初实】【重实】`sk.fr`；
  B2 黑潮参议【潜伏】`sk.hid` / `sk.hidU` + 官方 AI 选招 `aiPick`；
  B3 召唤登场时机：`MON.m.smn` 每项第 4 个 = 官方 SummonMonster.DelayRatio；
  B5 被囚禁的秘所思 / 被操弄的逻各斯【重创】`sk.zrn` / `zcA` / `zcE`（tv 356 加的（承露天人）两个形态用同一套官方配置 _RS，也写上）。
引擎改动和原脚本一样，tv 354 / 356 / 363 改过的三处锚点按现在的代码改写。不改 tv：新字段都是“没有就是旧行为”。
用法：python3 -I tools/merge32.py index.html <官方 ExcelOutput + TextMapCHS 目录>
"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, num

P, D = sys.argv[1], sys.argv[2]
s, crlf = page(P)
assert 'const hidChk' not in s, '已经合回过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D); T = M.T
clean = lambda x: re.sub(r'<[^>]+>', '', x or '')
nb = lambda x: x.replace('\xa0', ' ')


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def sk_of(m, nm):
    r = [i for i in m['k'] + m.get('p', []) if nb(SK[i]['n']) == nm]; assert len(r) == 1, (m['n'], nm, r); return r[0]


# ---- B1：斑龙触 ----
JS = [sk_of(tpl('嘉实之杪'), x) for x in ('初实', '重实')]; assert JS == [1034, 1035] == tpl('嘉实之杪（幻象）')['q'] == tpl('嘉实之杪')['q']
for i in JS: assert SK[i]['d'].startswith('结出【嘉实】'); SK[i]['fr'] = 1
BR = ['肃风之杪', '缃叶之杪', '繁花之杪', '嘉实之杪']; HX = [x + '（幻象）' for x in BR]
for nm, mid, clr, brs, b, txt in (('丰饶玄鹿', 2024010, BR, BR, 0.25, '清除场上所有的【建木枝梢】'), ('丰饶玄鹿（完整）', 2024011, BR[3:], BR, 0.5, '清除场上所有的【嘉实之杪】'),
                                  ('丰饶玄鹿（幻象）', 2024013, HX[3:], HX, 0.5, '清除场上所有的【嘉实之杪（幻象）】')):
    m = tpl(nm); i = sk_of(m, '斑龙触'); k = SK[i]
    assert k['d'].startswith('当场上存在2个【嘉实】时立即施放该技能') and txt in k['d'] and 'frt' not in k and sum(i in z.get('k', []) for z in MON['m']) == 1
    ms = [M.MS[x] for x in M.MC[mid]['SkillList'] if x in M.MS and clean(T(M.MS[x].get('SkillName'))) == '斑龙触'][0]
    pv = [round(p['Value'], 4) for p in ms['ParamList']]; assert pv[1] == b and pv[0] == m['x'][str(i)][0], (nm, pv)
    k['frt'] = {'m': brs[3:], 'n': 2, 'cl': clr, 'br': brs, 'b': b}

# ---- B2：潜伏 ----
cy = tpl('黑潮参议'); iH, iP, iA = (sk_of(cy, x) for x in ('潜伏', '破灭的理性', '阴谋的躁动')); assert cy['q'] == [iH, iP, iA]
assert '仅可在【潜伏】状态下施放' in SK[iA]['d'] and '受到的伤害提高' in SK[sk_of(cy, '破绽')]['d'] and '则行动延后' in SK[sk_of(cy, '破绽')]['d']
pz = [p['Value'] for p in M.MS[403204004]['ParamList']]; assert pz == [0.5, 0.5] and clean(T(M.MS[403204004]['SkillName'])) == '破绽'
assert sum(iH in z.get('k', []) for z in MON['m']) == 1
SK[iH]['hid'] = {'dl': 50, 'v': 50}; SK[iA]['hidU'] = 1

# ---- B3：官方 DelayRatio（同原脚本）----
DR = {('丰饶玄鹿', '衔枝 • 肃风'): {'肃风之杪': [.5]}, ('丰饶玄鹿', '衔枝 • 缃叶'): {'缃叶之杪': [0]}, ('丰饶玄鹿', '衔枝 • 繁花'): {'繁花之杪': [1]}, ('丰饶玄鹿', '衔枝 • 嘉实'): {'嘉实之杪': [0]},
      ('丰饶玄鹿（完整）', '衔枝 • 引蔓'): {'肃风之杪': [0, 1]}, ('丰饶玄鹿（完整）', '衔枝 • 垂枝'): {'缃叶之杪': [0, .5]},
      ('丰饶玄鹿（完整）', '衔枝 • 榛莽'): {'繁花之杪': [1], '肃风之杪': [.5], '缃叶之杪': [0, .5]}, ('丰饶玄鹿（完整）', '衔枝 • 交藤'): {'嘉实之杪': [.5, 1], '缃叶之杪': [0], '肃风之杪': [.5]},
      ('丰饶玄鹿（幻象）', '衔枝 • 芳芷'): {'肃风之杪（幻象）': [1.2], '繁花之杪（幻象）': [1], '缃叶之杪（幻象）': [0, 0]},
      ('丰饶玄鹿（幻象）', '衔枝 • 荫泽'): {'肃风之杪（幻象）': [1.2], '嘉实之杪（幻象）': [.6], '缃叶之杪（幻象）': [0, 0]},
      ('「监督机器」原型机2号', '增效部署'): {'辅助机械臂单元': [0]}, ('史瓦罗（完整）', '增效部署'): {'辅助机械臂单元': [0]}, ('史瓦罗（完整）', '战术支援'): {'自动机兵•齿狼': [0]},
      ('「身陷樊笼的往昔」（错误）', '呼号如野狗'): {'惊梦剧团的气泡锂犬': [0, 0]},
      ('自动机兵•灰熊', '爆裂指令'): {'自动机兵•蜘蛛': [0]}, ('自动机兵•灰熊（错误）', '爆裂指令'): {'自动机兵•蜘蛛': [0], '自动机兵•甲虫': [0]},
      ('波涛夫人', '高歌邀客入席'): {'浪花侍女': [.25]}, ('飓风大母', '洪潮浪的分娩'): {'泡影稚子': [.25]},
      ('丰饶灵兽•奎木', '啸聚'): {'狈影': [.8]}, ('林登•孤狼•斯科特', '啸聚'): {'狈影': [.8]}}
for a in ('严格的彦卿师父', '被岁阳附身的彦卿', '熔炬的幻影'): DR[(a, '燕归来')] = {'飞剑': [0, 0, .5, .5]}
for a in ('惊梦剧团的甜猿泰山', '群演一号', '群演二号'): DR[(a, '苏乐达派对')] = {'惊梦剧团的气泡锂犬': [.25, .75]}
nD = 0
for (a, b), Z in DR.items():
    m = tpl(a); G = m['smn'][str(sk_of(m, b))]; assert {g[0] for g in G} == set(Z), (a, b, G)
    for g in G:
        assert len(g) in (2, 3) and len(Z[g[0]]) == g[1], (a, b, g)
        if len(g) == 2: g.append(None)
        g.append([num(x) for x in Z[g[0]]]); nD += 1
print('DelayRatio', nD, '项', len(DR), '个技能')

# ---- B5：重创（基础形态 + tv 356 的（承露天人）形态，官方 _RS 配置同一套）----
for a, b, f, mids in (('被囚禁的秘所思', 20, 'zcA', (4032060, 4032061, 4032062)), ('被操弄的逻各斯', 15, 'zcE', (4032070, 4032071, 4032072))):
    for mid in mids:
        assert M.name(mid) == a and [round(p['Value'], 4) for x in M.MC[mid]['SkillList'] if clean(T(M.MS[x]['SkillName'])) == '无生不灭' for p in M.MS[x]['ParamList']] == [b / 100], mid
    for nm in (a, a + '（承露天人）'):
        k = SK[sk_of(tpl(nm), '无生不灭')]; assert k.get('zc') == 1 and ('使我方全体行动提前' if f == 'zcA' else '使我方全体恢复能量') in k['d']
        k[f] = b
for nm in ('被囚禁的秘所思', '被操弄的逻各斯', '被囚禁的秘所思（承露天人）', '被操弄的逻各斯（承露天人）'):
    k = SK[sk_of(tpl(nm), '永劫回归')]; assert k.get('zr') == 1; k['zrn'] = 1

s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:90]); s = s.replace(old, new)


# 引擎 B2：主目标选不中潜伏的（可以当相邻、群攻照打）
rep('      const mi = A.indexOf(m), nb = [A[mi - 1]',
    '      if (m && m.hid && A.some(z => !z.hid)) { const wi = E.indexOf(m); m = A.filter(z => !z.hid).reduce((b, z) => !b || Math.abs(E.indexOf(z) - wi) < Math.abs(E.indexOf(b) - wi) ? z : b, null); }   // 【潜伏】无法成为主目标（仍可作为相邻目标、群攻目标；敌人第 32 批）\n'
    '      const mi = A.indexOf(m), nb = [A[mi - 1]')
rep(': []);   // 全队增益也按持有者检查条件（tEl 一起带上）',
    ': []).concat(u.hidV && !dbOnly ? [["vuln", "", u.hidV]] : []);   // 全队增益也按持有者检查条件（tEl 一起带上）；hidV：黑潮参议【破绽】潜伏时受到的伤害提高（敌人第 32 批）')
rep('    const syncAw = () => {',
    '    // MON.sk.hid / hidU（黑潮参议【潜伏】，敌人第 32 批）：出招按官方 AI（Monster_W4_Scholar_01_AI）\n'
    '    const hidEnd = (z, why) => { z.hid = null; marks.push({ t, uid: z.id, label: "潜伏解除", color: "var(--enemy)", from: "" }); addLog(`${z.name}：解除【潜伏】（${why}）`, false, "var(--enemy)"); };\n'
    '    const hidChk = () => { const E = U.filter(z => z.kind === "enemy" && !z.gone); if (E.length && E.every(z => z.hid)) { hidEnd(E[0], E.length > 1 ? "场上除自身以外的全部敌方单位都处于【潜伏】状态" : "场上没有其他敌方单位"); E[0].hidV = null; } };   // 官方配置里依次判断：第一个解除以后就有没潜伏的了\n'
    '    const sameQ = (en, seq) => { const q = (monOf(en) || {}).q || []; return q.length === seq.length && q.every((x, i) => x === seq[i]); };\n'
    '    const aiPick = (en, seq) => {   // 按官方 AI 选招（没改过出招顺序的敌人卡）；返回 null = 照出招表\n'
    '      const K = (monOf(en) || {}).k || [], iH = K.find(i => MON.sk[i] && MON.sk[i].hid);\n'
    '      if (iH != null) { const iA = K.find(i => MON.sk[i] && MON.sk[i].hidU), iB = K.find(i => i !== iH && i !== iA);\n'
    '        if (!sameQ(en, seq)) return null;\n'
    '        if (en.hidF) { en.hidF = 0; return en.hid ? iA : iB; }   // 上一招放了【潜伏】：还潜伏着放【阴谋的躁动】，被打断了放【破灭的理性】\n'
    '        const E = U.filter(z => z.kind === "enemy" && !z.gone && z.mon !== "借力球"); if (Math.floor(E.length / 2) - E.filter(z => z.hid).length >= 1) { en.hidF = 1; return iH; } return iB; }   // int(敌人数 ÷ 2) − 潜伏的敌人数 ≥ 1 才潜伏\n'
    '      if (K.some(i => MON.sk[i] && MON.sk[i].fr) && frB(en) && sameQ(en, seq)) { const F = K.filter(i => MON.sk[i] && MON.sk[i].fr); return F[frN(frB(en)) >= 1 && F.length > 1 ? 1 : 0]; }   // 嘉实之杪：场上还没有【嘉实】放【初实】，已经有 1 个放【重实】\n'
    '      return null; };\n'
    '    // MON.sk.frt（丰饶玄鹿【斑龙触】）+ MON.sk.fr（嘉实之杪“结出【嘉实】”）（敌人第 32 批）\n'
    '    const frtOf = z => { const i = ((monOf(z) || {}).k || []).find(i => MON.sk[i] && MON.sk[i].frt); return i == null ? null : { z, i, r: MON.sk[i].frt }; };\n'
    '    const frB = en => { for (const z of U) { if (z.kind !== "enemy" || z.gone || z === en) continue; const o = frtOf(z); if (o && o.r.m.includes(String(en.mon || ""))) return o; } return null; };\n'
    '    const frN = o => U.reduce((p, z) => p + (z.kind === "enemy" && !z.gone && o.r.m.includes(String(z.mon || "")) ? num(z.fr) : 0), 0);\n'
    '    const syncAw = () => { hidChk();')
rep('      en.tcur = 0; en.broken = true; en.fcS = null; en.flT = null;   // 冰锋（幻象）这类被弱点击破：锁定解除（敌人第 9 批）\n',
    '      en.tcur = 0; en.broken = true; en.fcS = null; en.flT = null;   // 冰锋（幻象）这类被弱点击破：锁定解除（敌人第 9 批）\n'
    '      if (en.hid) { const h = ((((monOf(en) || {}).k || []).map(i => MON.sk[i])).find(k => k && k.hid) || {}).hid || {}; hidEnd(en, `被弱点击破：行动再延后 ${num(h.dl)}%，受到的伤害提高 ${num(h.v)}% 持续到下次行动开始`); en.dist += num(h.dl) * 100; }   // 【破绽】（敌人第 32 批；官方 StealthBreak：ModifyActionDelay +参数1、易伤到自己下个回合开始）\n')
rep('        if (actor.tpr) { actor.tpr = null; actor.ndl = null;', '        if (actor.hidV && !actor.hid) actor.hidV = null;   // 【破绽】的易伤持续到自身下次行动开始（敌人第 32 批）\n        if (actor.tpr) { actor.tpr = null; actor.ndl = null;')
# 选招
rep('        const seq0 = Array.isArray(actor.seq) ? actor.seq.filter(k => MON.sk[k]) : [],',
    '        const seqR = Array.isArray(actor.seq) ? actor.seq.filter(k => MON.sk[k]) : [], seq0 = (q => q.length ? q : seqR)(seqR.filter(k => !(MON.sk[k].frt && !FG && U.some(z => z.kind === "enemy" && MON.sk[k].frt.m.includes(String(z.mon || "")))))),   // 放了嘉实之杪的卡：【斑龙触】不排进轮流，等【嘉实】够了才放（敌人第 32 批）\n         ')
# （tv 363 千星戍卫的 guard 选招保持在最前；没有 guard 时才按官方 AI）
rep(' % seq.length, skN = fxA ?? (guard ? follow ? 1017 : actor.justice ? 1016 : 1019 : seq[sqI]);',
    ' % seq.length; let skN = fxA ?? (guard ? follow ? 1017 : actor.justice ? 1016 : 1019 : (FG ? null : aiPick(actor, seq)) ?? seq[sqI]);\n'
    '          if (!FG && MON.sk[skN] && MON.sk[skN].hidU && !actor.hid) { const L = seq.map((x, i) => seq[(sqI + i) % seq.length]), n = L.findIndex(x => !MON.sk[x].hidU); if (n > 0) { actor.sqo = num(actor.sqo) + n; skN = L[n]; } }   // 改过出招顺序的：【阴谋的躁动】仅可在【潜伏】状态下施放，不在潜伏就跳到下一招（敌人第 32 批）')
rep('          const dmgTo = tg => sk.trueHp && eHitOn ? num(hpNow(tg)) * sk.trueHp : !xr || !(eA > 0) ? 0 : eA * (',
    '          const frM = sk.frt ? 1 + num(sk.frt.b) * U.filter(z => z.kind === "enemy" && !z.gone && sk.frt.br.includes(String(z.mon || ""))).length : 1;   // 【斑龙触】场上建木枝梢越多伤害越高：官方倍率 参数1 ×（1 + 枝梢数 × 参数2）（敌人第 32 批）\n'
    '          const dmgTo = tg => sk.trueHp && eHitOn ? num(hpNow(tg)) * sk.trueHp : !xr || !(eA > 0) ? 0 : frM * eA * (')
rep('          if (!FG) smnDo(actor, skIdx, sk);   // 召唤（敌人第 24 批）\n',
    '          if (!FG) smnDo(actor, skIdx, sk);   // 召唤（敌人第 24 批）\n'
    '          if (!FG && sk.hid && !actor.gone) { actor.hid = true; actor.hidV = num(sk.hid.v) || null; marks.push({ t, uid: actor.id, label: "潜伏", color: "var(--enemy)", from: "" }); addLog(`${actor.name}【${sk.n}】：进入【潜伏】（无法成为主目标，受到的伤害提高 ${num(sk.hid.v)}%）`, false, "var(--enemy)"); hidChk(); }   // MON.sk.hid（敌人第 32 批）\n'
    '          if (!FG && sk.hidU && actor.hid) { hidEnd(actor, `施放【${sk.n}】`); actor.hidV = null; }\n'
    '          if (!FG && sk.fr) { const o = frB(actor); if (o) { actor.fr = num(actor.fr) + 1; const n = frN(o), go = n >= num(o.r.n) && o.z.krS !== o.i; addLog(`${actor.name}【${sk.n}】：结出【嘉实】（场上共 ${n} 个）${go ? `，${o.z.name} 立即行动施放【${MON.sk[o.i].n}】` : ""}`, false, "var(--enemy)"); if (go) { pull(o.z, 10000); o.z.krS = o.i; marks.push({ t, uid: o.z.id, label: MON.sk[o.i].n, color: "var(--enemy)", from: actor.name }); } } }   // MON.sk.fr / frt（敌人第 32 批；官方：SetActionDelay 0 + CanUseUltra）\n'
    '          if (!FG && sk.frt) { const L = U.filter(z => z.kind === "enemy" && z !== actor && !z.gone && sk.frt.cl.includes(String(z.mon || ""))); for (const z of L) { z.gone = true; z.smwW = true; z.fr = 0; marks.push({ t, uid: z.id, label: "被清除", color: "var(--enemy)", from: actor.name }); } if (L.length) { addLog(`${actor.name}【${sk.n}】：清除场上的 ${L.map(z => z.name).join("、")}（离场，不算被我方消灭；之后可以再被召唤）`, false, "var(--enemy)"); syncAw(); } }\n')
# 引擎 B3（tv 354 起登场用 resetOrder 清排序）
rep('    const smnIn = en => {', '    const smnIn = (en, dr) => {')
rep('      en.gone = false; resetOrder(en); en.dist = 10000; if (en.phs)', '      en.gone = false; resetOrder(en); en.dist = 10000 * num(dr ?? 1); en.fr = 0; en.hid = null; en.hidV = null; en.hidF = 0; if (en.phs)')
rep('en.tcur = toughMax(en); en.lbNx = null; syncAw();\n', 'en.tcur = toughMax(en); en.lbNx = null; en.fr = 0; en.hid = null; en.hidV = null; en.hidF = 0; syncAw();\n')
rep('const got = []; for (const [nm, n, alt] of L) {', 'const got = [], drT = []; for (const [nm, n, alt, dr] of L) {')
rep('{ smnIn(z); if (sk.fo != null', '{ const r = Array.isArray(dr) ? dr[k] : null; if (r != null) drT.push(fmt(r * 100, 0) + "%"); smnIn(z, r); if (sk.fo != null')
rep(' 施放攻击后跟着攻击一次" : "从头跑条"}）`', ' 施放攻击后跟着攻击一次" : drT.length ? `离第一次行动还有 ${drT.join(" / ")} 的行动距离，官方配置` : "从头跑条"}）`')
# 引擎 B5
rep('受到致命攻击后陷入【重创】状态（生命值 0，不算被消灭）`, false, "var(--enemy)"); return; } }',
    '受到致命攻击后陷入【重创】状态（生命值 0，不算被消灭）${k.zcA ? `，我方全体行动提前 ${k.zcA}%` : ""}${k.zcE ? `，我方全体恢复能量上限 ${k.zcE}% 的能量` : ""}`, false, "var(--enemy)");\n'
    '        if (k.zcA) apply({ id: en.id + "-zcA", type: "advance", target: "allies", value: k.zcA, note: k.n }, null, "var(--enemy)"); if (k.zcE) { curWhy = `${en.name}【${k.n}】`; for (const z of U) if (z.kind === "ally" && !z.sm && !z.gone && hasEnergy(z) && !noStdE(z)) addEnergy(z, num(eCfg(z).maxE) * k.zcE / 100, false); }   // MON.sk.zcA / zcE（敌人第 32 批，官方配置）\n'
    '        return; } }')
rep('if (k) { actor.zcS = null; actor.ehc = actor.ehx;', 'if (k) { actor.zcS = null; actor.ehc = actor.ehx; if (k.zrn) { rec.zrn = true; rec.eskill = k.n; actor.sqo = num(actor.sqo) - 1; }')
rep('actor.atkWho && !rec.frz && !lbNx) {', 'actor.atkWho && !rec.frz && !lbNx && !rec.zrn) {   // rec.zrn：【重创】后这次行动只回复生命值，不出招（官方 AI：AIFlag 99 → PassiveSkill03；敌人第 32 批）')

li = ('<li><b>2026-12-26（合回 claude.ai 页面第 491 版的敌人第 32 批，tools/merge32.py，没改 tv）</b>。2026-12-21 晚的敌人任务没推上仓库，只发到了 claude.ai 页面；仓库之后 tv 356 另做了同一批被召唤的形态（（不老仙）/（承露天人）/（诡弈砂金·败罚）），所以那 5 个形态和“生命值最低为1”不再重复加，其余按官方战斗配置（DimbreathBot TurnBasedGameData 的 Config/ConfigAI、ConfigAbility/Monster）合回：'
      '① <b>丰饶玄鹿 / （完整）/（幻象）【斑龙触】</b>“当场上存在2个【嘉实】时立即施放该技能……施放技能后，清除场上所有的【建木枝梢】/【嘉实之杪】”：放了嘉实之杪的卡时，嘉实之杪每次【初实】/【重实】结 1 个【嘉实】，满 2 个玄鹿立即行动施放斑龙触，放完清除枝梢（离场，之后可以再被召唤）；斑龙触不再排进轮流出招；开了敌人伤害时按官方倍率 ×（1 + 枝梢数 × 25% / 50%）。'
      '② <b>黑潮参议【潜伏】</b>：无法成为主目标（换成离它最近的没潜伏的敌人，相邻 / 群攻照样打到）、潜伏时受到的伤害提高 50%、被弱点击破解除并行动延后 50%（易伤持续到自身下次行动开始）、场上其他敌人都在潜伏 / 没有其他敌人时解除；没改过出招顺序的卡按官方 AI 出招（潜伏的敌人数比“敌人总数 ÷ 2（取整）”少时先【潜伏】、下一次【阴谋的躁动】，被打断就放【破灭的理性】）。'
      '③ <b>被召唤的敌人什么时候行动</b>（勾了“等召唤才登场”的卡）：官方 SummonMonster 的 DelayRatio，26 个召唤技能照填（蜘蛛 0%、飞剑 0 / 0 / 50 / 50%、气泡锂犬 25 / 75%、浪花侍女 / 泡影稚子 25%、狈影 80%、丰饶玄鹿的枝梢 50 / 0 / 100 / 0% 等），其他的还是从头跑条。'
      '④ <b>被囚禁的秘所思 / 被操弄的逻各斯【重创】</b>（含（承露天人）形态，开了“我方伤害扣敌人生命值”时）：重创后那次行动只回复全部生命值、不出招；陷入重创时秘所思使我方全体行动提前 20%、逻各斯使我方全体恢复能量上限 15% 的能量（固定值）。'
      '<b>影响行动轴</b>：只有放了黑潮参议、丰饶玄鹿 + 嘉实之杪、这些“等召唤才登场”的卡、开了扣血的秘所思 / 逻各斯的方案会变；其他方案行动顺序不变（已核对）。</li>')
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + li + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 合回敌人第 32 批')
