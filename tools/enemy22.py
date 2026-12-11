"""敌人第 22 批（2026-12-10 晚，每日敌人任务，没改 tv：只加 MON 条目 + 三个新的技能字段，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy22.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup HardLevelGroup StageConfig
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig TextMapCHS）
（2026-12-10 晚推不上仓库，2026-12-11 每日校对按项目文档转录合回；index.html 是按 claude.ai 页面 1796868126-7e79 的差异合回的。）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。
   接着第 21 批的“同名不同形态”：按“技能名集合（去掉 <unbreak> 这类标记、去掉空名字）和 MON 全部模板都不同、在官方 StageConfig 关卡里出现过”
   再扫一遍，剩下的：助手涂鸦•赶稿 / •催稿 只少了天赋（第 20 批已说明不另加）、LocalLegend 4 个（取名等用户定），其余新加 5 个
   （名字加后缀分开，追加在 MON.m 末尾，STG 按下标引用不受影响）：
   - 「齐响诗班」神主日（主线·只有第一阶段）= 官方 3025011（模板 3025011，BigBoss；StageConfig Mainline 7 关）：只有第一阶段的 6 招
     （PhaseList 都是 [1]），没有 渐强 / 暴风骤雨的 / 渐宽广 / 太初有道 / 太初有为 / 造物的工。
   - 「齐响诗班」神主日（主线·第一、二阶段）= 官方 3025014（Mainline 7 关；攻击 18，原模板 19.5652）：多了第二阶段的 渐强 / 暴风骤雨的 / 渐宽广，
     没有 太初有道 / 太初有为 / 造物的工；MON.m[].ph {"2": …} 按官方 PhaseList（和第 11 批同一写法，全阶段的写 []）。
     两个都有两个同名同原文的【翩翩起舞的】（第二个 PhaseList 为空），和原模板一样出招表只放一次；渐快 → 翩翩起舞的、渐强 → 暴风骤雨的 紧跟（qfix）。
   - 散装英雄王（圣善夜）= 官方 3003044（模板 3003044，Elite，FateRin 2 关；300304401 同技能只是生命不同）：圣善夜（蓄力）→ 静享天赐安眠。
   - 散装英雄王（为你倾流宝血）= 官方 3003054（Elite，速度 120，FateRin 2 关）：为你倾流宝血 / 为你摆设筵席。这一版的原文是
     “添加1张 / 2张「王之怨念…？」到我方牌库”（活动的卡牌玩法，和「醉于盛会的此刻」同名招不同），不伤害、不对角色施加状态，按第 8 批的规则 ht "辅助"（不选我方角色）。
     MON 原来的 散装英雄王 是 3003034（鞭伤除净恶 / 使者带锁链 / 笼中传福音）。
   - 斯科特的跟班（快！再快点！）= 官方 501205101（模板 5012051，Minion，Mainline 28 关，弱点冰雷）；MON 原来的是 501204101（拖？再拖啊！，雷风）。
   已有同名同原文技能的附加字段（ht、lk 等）全部一致才照抄（同第 21 批）。
B1. 无生不灭（被囚禁的秘所思 MON.sk 1172 / 被操弄的逻各斯 1178）“免疫除【反造物主】外的行动条变化效果影响”：新字段 ndp（天赋，整场生效）：
    我方（含召唤物）对它的推条 / 拉条都不生效（同玻吕刻斯第二阶段的 nd，但一直有效、拉条也挡）。这两个敌人没有韧性，不会被击破，没有击破延后的问题。
    别的敌人对它的行动提前（起床铃声这类）这场战斗里没有，没做。
B2. 无法被消灭 /【重创】/ 永劫回归（只在开了“我方伤害扣敌人生命值”时有用）：
    无生不灭“【秘所思】/【逻各斯】无法被消灭，受到致命攻击后陷入【重创】状态”：新字段 zc：生命值打空（最后一阶段）时不被消灭，
    生命值停在 0、记【重创】（不算消灭：没有击杀回能、不触发“消灭敌人时”和仇隙），重创期间再受伤害不扣；
    永劫回归（MON.sk 1171，两个共用）“自身陷入【重创】状态时，下次行动回复所有生命值并解除【重创】状态”：新字段 zr：它下一次行动开始时回满、解除重创。
    没做（等用户确认）：① 回满的那次行动还出不出招（现在照常按出招表出招）；② 无生不灭“使我方全体行动提前”/“使我方全体恢复能量”没写数值
    （官方参数 秘所思 [0.2]、逻各斯 [0.15]，可能是 20% 拉条 / 15 点或 15% 能量）；“解除【行动锁定】”页面没模拟行动锁定。
    去反抗，去毁灭“使所有秘所思和逻各斯陷入重创可解除”、烧尽神国“若未陷入重创则……”、三千万转“受到伤害时反造物主也会受到伤害”都没做。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 22 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D); T = M.T
NM0, NS0 = len(MON['m']), len(SK)
assert NM0 == 500 and NS0 == 1418, (NM0, NS0)

# ---- A0：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    d = M.L(f); assert max(x.get(k, x.get('GroupID', x.get('ID', 0))) for x in d) == v, f

STG = collections.defaultdict(set)
for st in M.L('StageConfig'):
    for w in st.get('MonsterList', []):
        for v in w.values():
            if isinstance(v, int): STG[v].add((st['StageID'], st['StageType']))

clean = lambda x: re.sub(r'<[^>]+>', '', x or '')


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return {SK[i]['n'] for i in m.get('k', []) + m.get('p', []) if SK[i]['n']}


def offn(mid): return {clean(T(M.MS[x]['SkillName'])) for x in M.MC[mid]['SkillList'] if M.MS.get(x) and T(M.MS[x].get('SkillName'))}


EXTRA = ('n', 't', 'sp', 'd')
# (MonsterID, 官方名字, 新名字, StageType, Rank, 至少几关, qfix)
NEW = [(3025011, '「齐响诗班」神主日', '「齐响诗班」神主日（主线·只有第一阶段）', 'Mainline', 'B', 7, [('渐快', '翩翩起舞的')]),
       (3025014, '「齐响诗班」神主日', '「齐响诗班」神主日（主线·第一、二阶段）', 'Mainline', 'B', 7, [('渐快', '翩翩起舞的'), ('渐强', '暴风骤雨的')]),
       (3003044, '散装英雄王', '散装英雄王（圣善夜）', 'FateRin', 'E', 2, [('圣善夜', '静享天赐安眠')]),
       (3003054, '散装英雄王', '散装英雄王（为你倾流宝血）', 'FateRin', 'E', 2, []),
       (501205101, "斯科特的跟班", "斯科特的跟班（快！再快点！）", "Mainline", "M", 7, [])]
allsets = [names(m) for m in MON['m']]
for mid, base, nm, stype, rk, nst, qfix in NEW:
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m']), nm
    assert len(STG[mid]) >= nst and all(t == stype for _, t in STG[mid]), (mid, STG[mid])
    assert any(m['n'] == base for m in MON['m']) and offn(mid) not in allsets, nm   # 同名模板有，但技能集合和全部模板都不同
    n0 = len(SK)
    o = M.build(MON, mid, nm, qfix=qfix)
    assert o['r'] == rk, (nm, o['r'])
    # 同名同原文（含标签、被打回能）的主动技能只留第一个（神主日的两个【翩翩起舞的】，第二个 PhaseList 为空）
    seen, drop = {}, []
    for i in list(o['k']):
        key = (SK[i]['n'], SK[i]['t'], SK[i]['sp'], SK[i]['d'])
        if key in seen:
            assert '神主日' in nm and SK[i]['n'] == '翩翩起舞的', (nm, SK[i])
            assert o.get('x', {}).get(str(i)) == o.get('x', {}).get(str(seen[key]))
            drop.append(i)
        else: seen[key] = i
    for i in drop:
        o['k'].remove(i); o['q'].remove(i); o.get('x', {}).pop(str(i), None)
    if drop:   # 被丢掉的技能在 SK 末尾之前时，把后面的下标往前挪
        for i in sorted(drop, reverse=True):
            SK.pop(i)
            for f in ('k', 'p', 'q'):
                if f in o: o[f] = [j - 1 if j > i else j for j in o[f]]
            if 'x' in o: o['x'] = {str(int(a) - 1 if int(a) > i else int(a)): b for a, b in o['x'].items()}
    # 阶段（第 11 批写法）
    pl = {}
    for sid in M.MC[mid]['SkillList']:
        sk = M.MS.get(sid)
        if not sk or not T(sk.get('SkillName')): continue
        if T(sk.get('SkillTypeDesc')) == '天赋' or T(sk.get('SkillTag')) == '天赋': continue
        pl.setdefault(clean(T(sk['SkillName'])), sorted(sk.get('PhaseList') or []))
    mx = max([y for v in pl.values() for y in v] or [1])
    if mx >= 2:
        L = [pl[SK[i]['n']] for i in o['k']]
        L = [[] if (not x or set(range(1, mx + 1)) <= set(x)) else [y for y in x if y <= mx] for x in L]
        o['ph'] = {str(mx): L}
    # 已有同名同原文技能的附加字段照抄（全部一致才抄）
    for i in o['k'] + o.get('p', []):
        same = [k for j, k in enumerate(SK) if j < n0 and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))]
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False) for k in same}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    # 同名技能倍率和原来的模板一致（能对上的）
    MON['m'].append(o)
    print('A', nm, {k: v for k, v in o.items() if k not in ('k', 'p', 'q')},
          'k', [(SK[i]['n'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k']],
          'p', [SK[i]['n'] for i in o.get('p', [])], 'q', [SK[i]['n'] for i in o['q']])

g1 = tpl('「齐响诗班」神主日（主线·只有第一阶段）'); g2 = tpl('「齐响诗班」神主日（主线·第一、二阶段）'); g0 = tpl('「齐响诗班」神主日')
assert [SK[i]['n'] for i in g1['q']] == ['幽雅的', '庄严的', '在梦中的', '渐快', '翩翩起舞的'] and 'ph' not in g1
assert [SK[i]['n'] for i in g2['q']] == ['幽雅的', '庄严的', '在梦中的', '渐快', '翩翩起舞的', '渐强', '暴风骤雨的', '渐宽广']
assert g2['ph'] == {'2': [[], [], [], [1], [2], [1], [2], [2]]}, g2['ph']
assert [SK[i]['n'] for i in g2['k']] == ['幽雅的', '庄严的', '在梦中的', '渐快', '渐强', '翩翩起舞的', '暴风骤雨的', '渐宽广']
for g in (g1, g2):   # 倍率和原模板同名技能一致
    for a, b in g.get('x', {}).items():
        same = [i for i in g0['k'] if SK[i]['n'] == SK[int(a)]['n']]
        assert same and g0['x'].get(str(same[0])) == b, (g['n'], SK[int(a)]['n'], b, g0['x'].get(str(same[0])))
assert [SK[i]['n'] for i in g1['p']] == ['有如大梦'] and [SK[i]['n'] for i in g2['p']] == ['有如大梦']
h1 = tpl('散装英雄王（圣善夜）'); assert [SK[i]['n'] for i in h1['q']] == ['圣善夜', '静享天赐安眠'] and h1['s'] == 100 and h1['w'] == '物火雷'
h2 = tpl('散装英雄王（为你倾流宝血）'); assert [SK[i]['n'] for i in h2['q']] == ['为你倾流宝血', '为你摆设筵席'] and h2['s'] == 120 and h2['w'] == '物火虚'
for i, d in zip(h2['k'], ('添加1张「王之怨念…？」到我方牌库。', '添加2张「王之怨念…？」到我方牌库。')):   # 不伤害、不对某个我方角色施加状态：按第 8 批的规则不选我方角色
    assert SK[i]['d'] == d and SK[i]['t'] == '妨害' and SK[i]['sp'] == 0 and 'ht' not in SK[i] and 'x' not in h2, SK[i]
    SK[i]['ht'] = '辅助'
f1 = tpl('斯科特的跟班（快！再快点！）'); assert [SK[i]['n'] for i in f1['q']] == ['快！再快点！'] and f1['w'] == '冰雷' and f1['s'] == 144 and f1['r'] == 'M'

# ---- B：无生不灭 / 永劫回归 ----
B = {1172: ('无生不灭', '免疫除【反造物主】外的行动条变化效果影响。【秘所思】无法被消灭，受到致命攻击后陷入【重创】状态，使我方全体行动提前并解除【行动锁定】状态。', {'ndp': 1, 'zc': 1}),
     1178: ('无生不灭', '免疫除【反造物主】外的行动条变化效果影响。【逻各斯】无法被消灭，受到致命攻击后陷入【重创】状态，使我方全体恢复能量并解除【行动锁定】状态。', {'ndp': 1, 'zc': 1}),
     1171: ('永劫回归', '自身陷入【重创】状态时，下次行动回复所有生命值并解除【重创】状态。', {'zr': 1})}
for j, (n, d, f) in B.items():
    assert SK[j]['n'] == n and SK[j]['d'] == d and not (set(f) & set(SK[j])), SK[j]
    assert any(M.desc(r) == d for r in M.MS.values() if T(r.get('SkillName')) == n), n
    assert all(j in m.get('p', []) and j not in m.get('k', []) for m in MON['m'] if j in m.get('k', []) + m.get('p', [])), j
    SK[j].update(f)
assert [m['n'] for m in MON['m'] if 1172 in m.get('p', [])] == ['被囚禁的秘所思']
assert [m['n'] for m in MON['m'] if 1178 in m.get('p', [])] == ['被操弄的逻各斯']
assert sorted(m['n'] for m in MON['m'] if 1171 in m.get('p', [])) == ['被囚禁的秘所思', '被操弄的逻各斯']
for nm in ('被囚禁的秘所思', '被操弄的逻各斯'):
    m = tpl(nm); assert not m.get('tn') and not m.get('w'), m   # 没有韧性 / 弱点：不会被击破（击破延后不用管）
assert not any(k.get(f) for j, k in enumerate(SK) if j not in B for f in ('ndp', 'zc', 'zr'))
assert len(MON['m']) == NM0 + 5
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


# B1：推条 / 拉条（我方来源）对 ndp 的敌人不生效
rep('        if (eff.type === "advance") { const ov = pull(tg, v * 100);',
    '        if ((eff.type === "advance" || eff.type === "delay") && tg.kind === "enemy" && src && (ownerOf(src) || src).kind === "ally" && enNdp(tg)) { addLog(`${tg.name}【无生不灭】免疫行动条变化（${src.name} 的${eff.type === "advance" ? "拉条" : "推条"} ${fmt(v, 1)}%）`, false, srcColor); continue; }   // MON.sk.ndp：免疫除【反造物主】外的行动条变化（敌人第 22 批 tools/enemy22.py）\n'
    '        if (eff.type === "advance") { const ov = pull(tg, v * 100);')
# enNdp：不依赖 monOf（applyIn 在 monOf 定义之前也可能被调用）
rep('    const leaveEn = (en, k) => {',
    '    const zcOf = en => { const m = monOf(en); return (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.zc) || null; };   // MON.sk.zc：无法被消灭（无生不灭，敌人第 22 批）\n'
    '    const leaveEn = (en, k) => {')
i = s.index('  function simulate(') if '  function simulate(' in s else None
assert i is not None
j = s.index('{', i) + 1
s = s[:j] + '\n    const enNdp = u => !!(u && u.kind === "enemy" && u.mon && (m => m && (m.p || []).some(i => MON.sk[i] && MON.sk[i].ndp))(MON.m.find(m => m.n === u.mon)));   // MON.sk.ndp：免疫除【反造物主】外的行动条变化（无生不灭，敌人第 22 批）' + s[j:]
# B2：无法被消灭 → 重创
rep('    const killEnemy = (en, killer) => {\n',
    '    const killEnemy = (en, killer) => {\n'
    '      { const k = zcOf(en); if (k) { en.ehc = 0; if (en.zcS) return; en.zcS = true;   // MON.sk.zc：无法被消灭，受到致命攻击后陷入【重创】（不算消灭：没有击杀回能、不触发“消灭敌人时”；敌人第 22 批）\n'
    '        marks.push({ t, uid: en.id, label: "重创", color: "var(--enemy)", from: killer ? killer.name : "" });\n'
    '        addLog(`${en.name}【${k.n}】：无法被消灭，受到致命攻击后陷入【重创】状态（生命值 0，不算被消灭）`, false, "var(--enemy)"); return; } }\n')
rep('    const hurtEnemy = (en, a, killer) => { if (!en || en.gone || !(en.ehx > 0) || !(a > 0)) return;\n',
    '    const hurtEnemy = (en, a, killer) => { if (!en || en.gone || !(en.ehx > 0) || !(a > 0)) return;\n'
    '      if (en.zcS) return;   // 【重创】期间生命值停在 0（敌人第 22 批）\n')
rep('        if (actor.tpr) { actor.tpr = null; actor.ndl = null;',
    '        if (actor.zcS) { const m = monOf(actor), k = (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.zr);   // MON.sk.zr：永劫回归：陷入【重创】后下次行动回复所有生命值并解除【重创】（敌人第 22 批）\n'
    '          if (k) { actor.zcS = null; actor.ehc = actor.ehx; marks.push({ t, uid: actor.id, label: "解除重创", color: "var(--enemy)", from: "" }); addLog(`${actor.name}【${k.n}】：回复所有生命值（${Math.round(actor.ehx)}）并解除【重创】状态`, false, "var(--enemy)"); } }\n'
    '        if (actor.tpr) { actor.tpr = null; actor.ndl = null;')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 22 批')
