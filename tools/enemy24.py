"""敌人第 24 批（2026-12-12 晚，每日敌人任务，没改 tv：新字段都是“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy24.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条：没有新敌人。
B. 敌人召唤（以前召唤类技能什么都不做）：
   - MON.m[].smn = {技能下标: [[被召唤的模板名, 个数], …]}：按这个模板的官方配置（同名，找不到去掉末尾括号）里同名技能的原文解析：
     只收“召唤[N个/只/名/把][建木枝梢]【X】”（或「X」）这种写明召唤谁的句子；同一句后面以“N个…【Y】”开头的分句一起算；
     原文里有“随机 / 或 / 受到攻击时 / 每次 / 后召唤 / 如果 / 若 / 视为我方角色”、或“时召唤”（“同时召唤”除外）的不收（存疑，记进清单）；
     名字必须是 MON 里的模板名，并且在这个模板官方配置的 SummonIDList 里；同名技能几个版本原文解析结果不一致的不收。
   - 敌人卡新字段 smw（勾选“等召唤才登场”）：有召唤它的敌人卡在场时，开局不在场（gone，smwW）；
     场上的敌人施放 smn 里的技能时，按卡片顺序让还没登场（或已被消灭 / 离开）的同名卡登场，每种最多 N 张：
     满血（开了扣血时）、减益 / 弱点 / 状态清空、韧性回满、从头跑条（行动值 = 10000 ÷ 速度，和 4.7 喜剧学家重新登场一样）、出招表从第一招开始，
     触发“敌方目标进入战斗时”；日志写“××【技能】：召唤…（×× 登场）”。只有用到了这种卡才写日志（没勾的方案行动顺序表一字不差）。
   - 开了“我方伤害扣敌人生命值”时，勾了 smw 的卡和“重新登场”的敌人一样算召唤物：其余敌人都被消灭时战斗结束、它们随之消失。
C. 丰饶玄鹿（幻象）：衔枝 • 芳芷 / 荫泽原文“丰饶玄鹿的弱点被击破时，会清除场上所有的建木枝梢”：MON.m[].bcl = 1，
   被弱点击破时场上它会召唤的敌人（缃叶 / 繁花 / 肃风 / 嘉实之杪（幻象），不管勾没勾 smw）离场（不算被消灭：没有击杀回能、不触发“消灭敌人时”），日志“被清除”。

（2026-12-12 晚推不上仓库；2026-12-13 每日校对按项目文档 claude/敌人任务-2026-12-12-敌人第24批-未推送补丁.md 转录，
  在 b337455 上重跑结果和 claude.ai 页面第 472 版一致后合回。）
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 24 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
assert len(MON['m']) == 505 and len(MON['sk']) == 1438, (len(MON['m']), len(MON['sk']))
M = Mon(D); L = M.L

# ---- A：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f

# ---- B：召唤 ----
names = {m['n'] for m in MON['m']}
byname = collections.defaultdict(list)
for mid in M.MC: byname[M.name(mid)].append(mid)
cfgs = lambda m: byname.get(m['n']) or byname.get(re.sub(r'（[^（）]*）$', '', m['n'])) or []
SUMRE = re.compile(r'召唤(?![的物])')


def parse(d):
    sent = [x for x in d.split('。') if SUMRE.search(x)]
    if len(sent) != 1: return None
    x = sent[0]
    if any(b in x for b in ('随机', '或', '受到攻击时', '视为我方角色', '后召唤', '每次', '如果', '若')) or re.search(r'(?<!同)时召唤', x): return None
    cl = x[SUMRE.search(x).start():].split('，'); keep = [re.split(r'并|同时', cl[0])[0]]
    for c in cl[1:]:
        if re.match(r'\d+\s*(个|只|名|把)', c): keep.append(c)
        else: break
    out = []
    for c in keep:
        for mm in list(re.finditer(r'【([^】]+)】', c)) or list(re.finditer(r'「([^」]+)」', c)):
            cnt = re.findall(r'(\d+)\s*(个|只|名|把)', c[:mm.start()].split('和')[-1])
            out.append([mm.group(1), int(cnt[-1][0]) if cnt else 1])
    return out or None


nT = nS = 0
for m in MON['m']:
    C = cfgs(m)
    SL = {M.name(x) for mid in C for x in (M.MC[mid].get('SummonIDList') or []) if x in M.MC}
    o = {}
    for i in m.get('k', []):
        e = MON['sk'][i]
        Ds = {M.desc(M.MS[sid]) for mid in C for sid in M.MC[mid].get('SkillList', []) if sid in M.MS and M.T(M.MS[sid].get('SkillName')) == e['n']}
        Ds = {d for d in Ds if SUMRE.search(d)}
        if not Ds: continue
        R = [parse(d) for d in Ds]
        if any(r is None for r in R) or len({json.dumps(r) for r in R}) != 1: continue
        r = R[0]
        if any(n not in names or n not in SL for n, c in r): continue
        o[str(i)] = r
    if o: m['smn'] = o; nT += 1; nS += len(o)
assert (nT, nS) == (60, 79), (nT, nS)
chk = {m['n']: m.get('smn') for m in MON['m']}
assert chk['丰饶玄鹿（完整）']['258'] == [['缃叶之杪', 2], ['肃风之杪', 1], ['繁花之杪', 1]]
assert chk['严格的彦卿师父']['233'] == [['飞剑', 4]] and chk['末日歧途的盗火者']['421'] == [['残破容器', 4]]
assert chk['正阳狮鹫']['769'] == [['流星铁鹰', 1]] and chk['可可利亚']['311'] == [['冰锋', 1]]
# C：丰饶玄鹿（幻象）被弱点击破时清除场上所有的建木枝梢（衔枝 • 芳芷 / 荫泽原文）
for m in MON['m']:
    if m['n'] == '丰饶玄鹿（幻象）':
        for i in ('262', '263'): assert '丰饶玄鹿的弱点被击破时，会清除场上所有的建木枝梢' in M.desc(next(M.MS[sid] for mid in cfgs(m) for sid in M.MC[mid]['SkillList'] if sid in M.MS and M.T(M.MS[sid].get('SkillName')) == MON['sk'][int(i)]['n'])), i
        assert sorted({a[0] for L in m['smn'].values() for a in L}) == sorted(['缃叶之杪（幻象）', '繁花之杪（幻象）', '肃风之杪（幻象）', '嘉实之杪（幻象）'])
        m['bcl'] = 1
assert chk.get('史瓦罗') is None and chk.get('布洛妮娅') is None and chk.get('「石心十人」诡弈砂金') is None
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(old, new, n=1):
    global s
    assert s.count(old) == n, (s.count(old), old[:80]); s = s.replace(old, new)


# 开局：勾了“等召唤才登场”、场上有召唤它的敌人 → 不在场
rep('    if (eHpOn) for (const z of U) if (z.kind === "enemy" && num(z.rev) > 0 && (z.rv0 ?? true)) { z.gone = true; z.rv0Q = true; }',
    '    const smnOf = y => (m => (m && m.smn) || null)(monOf(y)), smnBy = z => U.some(y => y !== z && y.kind === "enemy" && (o => !!o && Object.values(o).some(L => L.some(a => a[0] === z.mon)))(smnOf(y)));   // MON.m.smn：召唤类技能召唤谁（敌人第 24 批）\n'
    '    for (const z of U) if (z.kind === "enemy" && z.smw && z.mon && smnBy(z)) { z.gone = true; z.smwW = true; }   // 敌人卡 smw“等召唤才登场”：开局不在场，召唤它的技能施放时才登场\n'
    '    if (eHpOn) for (const z of U) if (z.kind === "enemy" && num(z.rev) > 0 && (z.rv0 ?? true) && !z.smwW) { z.gone = true; z.rv0Q = true; }')

# 登场 / 召唤
rep('      fireAll("eIn", en);   // 敌方目标进入战斗时（登场 / 重新登场；银枝慷慨）\n    };\n',
    '      fireAll("eIn", en);   // 敌方目标进入战斗时（登场 / 重新登场；银枝慷慨）\n    };\n'
    '    const smnIn = en => {   // 被召唤登场（敌人第 24 批）：满血、减益清空、韧性回满、从头跑条（同重新登场）、出招表从第一招开始\n'
    '      en.gone = false; en.dist = 10000; if (en.phs) { en.ph = 0; en.ehx = en.phs[0]; } if (en.ehx > 0) en.ehc = aha6 ? en.ehx * 0.8 : en.ehx; en.debt = 0; en.debtP = 0; en.zcS = null;\n'
    '      en.buffs = []; en.dots = []; en.wk = []; en.st = {}; en.frozen = false; en.cmz = null; en.cmzUsed = false; en.yh = 0; en.broken = false; en.tcur = toughMax(en); en.sqo = -num(en.turns); syncAw();\n'
    '      marks.push({ t, uid: en.id, label: "登场", color: "var(--enemy)", from: "召唤" });\n'
    '      if (HT) { en.jd = 0; jdAdd(en, 1); }\n'
    '      fireAll("eIn", en);\n'
    '    };\n'
    '    const smnDo = (actor, skI, sk) => {   // MON.m.smn：施放召唤类技能，让勾了 smw 的同名敌人卡登场（每种最多 N 张，按卡片顺序）\n'
    '      const o = smnOf(actor), L = o && o[skI]; if (!L || !U.some(z => z.smwW && L.some(a => a[0] === z.mon))) return;\n'
    '      const got = []; for (const [nm, n] of L) { let k = 0; for (const z of U) { if (k >= n) break; if (z.kind === "enemy" && z.smwW && z.gone && z.mon === nm) { smnIn(z); got.push(z); k++; } } }\n'
    '      addLog(`${actor.name}【${sk.n}】：召唤${L.map(([nm, n]) => (n > 1 ? n + " 个" : "") + "【" + nm + "】").join("、")}${got.length ? `（${got.map(z => z.name).join("、")} 登场，从头跑条）` : "（勾了“等召唤才登场”的这些敌人都已在场，没有新的登场）"}`, false, "var(--enemy)");\n'
    '    };\n')

rep('          enemyDebuff(actor, tgs, (actor.skx || {})[skIdx], "sk" + skIdx);\n',
    '          enemyDebuff(actor, tgs, (actor.skx || {})[skIdx], "sk" + skIdx);\n'
    '          if (!FG) smnDo(actor, skIdx, sk);   // 召唤（敌人第 24 批）\n')

# 战斗结束：勾了 smw 的和“重新登场”的一样算召唤物
rep('if (eHpOn && U.some(z => z.kind === "enemy") && !U.some(z => z.kind === "enemy" && !z.gone && !(num(z.rev) > 0 && U.some(y => y.kind === "enemy" && !(num(y.rev) > 0))))) {',
    'if (eHpOn && U.some(z => z.kind === "enemy") && !U.some(z => z.kind === "enemy" && !z.gone && !((num(z.rev) > 0 || z.smwW) && U.some(y => y.kind === "enemy" && !(num(y.rev) > 0) && !y.smwW)))) {')

# 敌人卡：勾选框（只在有召唤它的敌人卡时显示）
rep('data-u="${i}" data-f="tough" style="width:60px"></label>',
    'data-u="${i}" data-f="tough" style="width:60px"></label>'
    '${(B => B.length ? `<label for="smw-${u.id}" title="勾上 = 开局不在场，${esc(B.join("、"))}时登场（满血、减益清空、从头跑条：行动值 = 10000 ÷ 速度，和 4.7 喜剧学家重新登场一样；不按开局延迟）。一次召唤 N 个就让还没登场的 N 张同名卡登场（按卡片顺序），被消灭后再次施放会再召唤。开了“我方伤害扣敌人生命值”时，其余敌人都被消灭就结束战斗、它们随之消失。官方原文：召唤谁、几个（随机 / 二选一的召唤没做）"><input type="checkbox" id="smw-${u.id}" ${u.smw ? "checked" : ""} data-u="${i}" data-f="smw">等召唤才登场</label>` : "")(S.units.filter(y => y !== u && y.kind === "enemy" && y.mon).flatMap(y => (m => Object.entries((m && m.smn) || {}).filter(([k, L]) => L.some(a => a[0] === u.mon)).map(([k]) => y.name + "施放【" + (MON.sk[+k] || {}).n + "】"))(MON.m.find(m => m.n === y.mon))))}')

# 被弱点击破时清除自己召唤的（MON.m.bcl）
rep('      { const k = (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.lb === "brk"); if (k) leaveEn(en, k); }   // MON.sk.lb "brk"：被弱点击破时离开战斗（桶的信条，敌人第 21 批）\n',
    '      { const k = (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.lb === "brk"); if (k) leaveEn(en, k); }   // MON.sk.lb "brk"：被弱点击破时离开战斗（桶的信条，敌人第 21 批）\n'
    '      if (m && m.bcl && m.smn) { const L = U.filter(z => z.kind === "enemy" && z !== en && !z.gone && Object.values(m.smn).some(A => A.some(a => a[0] === z.mon)));   // MON.m.bcl：被弱点击破时清除场上所有自己会召唤的（丰饶玄鹿（幻象）的建木枝梢；敌人第 24 批）\n'
    '        for (const z of L) { z.gone = true; marks.push({ t, uid: z.id, label: "被清除", color: "var(--enemy)", from: en.name }); }\n'
    '        if (L.length) { addLog(`${en.name} 被弱点击破：清除场上所有的建木枝梢（${L.map(z => z.name).join("、")} 离场，不算被消灭）`, false, "var(--enemy)"); syncAw(); } }\n')

# 同一次攻击里被清除离场的敌人不再削韧
rep('      const EO = ENo(); EO.forEach((en, i) => {\n',
    '      const EO = ENo(); EO.forEach((en, i) => { if (en.gone) return;   // 同一次攻击里先被清除离场的（丰饶玄鹿（幻象）被击破清除建木枝梢，敌人第 24 批）不再削韧\n')

# 更新日志
li = open(LOGF, encoding='utf-8').read().strip()
rep('          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n',
    '          <ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n' + li + '\n')

out = s.replace('\n', '\r\n') if crlf else s
open(P, 'w', encoding='utf-8', newline='').write(out)
print('ok', nT, nS)
