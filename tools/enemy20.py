"""敌人第 20 批（2026-12-08 晚，每日敌人任务，没改 tv：只改 MON 数据 + 一个新的技能字段，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy20.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。
   这次不只按名字，按“技能名集合 + 速度 + 弱点 + 韧性”把深渊（Challenge）、历战余响 / 花萼（Cocoon）、差分宇宙（VerseSimulation）
   和模拟宇宙（RogueMonster.EventID → StageConfig，193 种敌人）用到的每个官方配置和 MON 全部模板比了一遍：
   技能集合对不上任何模板的只有 助手涂鸦•赶稿 / •催稿 的 5012051 / 5012061（同一个敌人少了天赋，不另加），其余只是速度 / 弱点 / 韧性不同
   （STG 波次的 s / w / tn 已经按关卡写了）。名字仍只差 灵魂、命运的大手 /（紧握）（等用户定）。
B1. 出招表：原文“下次行动（时）对其施放 / 释放 / 施放【X】”但标签不是「蓄力」「锁定」的招，第 5 批的规则（模板默认出招里点名招紧接在后面）漏了：
    「星核猎手」萨姆（完整）BHF-轰炎推进（锁定版，302402010）→ DHGDR-流火飞烬（原来隔了 4 招，锁定 lk 也就用不上）；
    芒寒色正的银骑士 授勋之力 → 不可抵挡的命运（原来中间隔着灵魂回收）；
    云骑幻象 / 虚数织叶者 颂歌震荡 → 颂歌爆发（原来震荡是最后一招，下一招绕回颂歌光束）。
    只改模板默认出招 q（MON.m[].ph 按 k 对齐，不受影响）；已经放上去的敌人卡出招表存在卡上，不变（敌人卡上“重置”出招表就是新顺序），和第 5 批一样。
B2. 破竹之势（无望冽风的幻灭者 100401410、无望冽风的幻灭者•虚妄之母 100501413、芒寒色正的银骑士 302401322，原文相同）
    “在被弱点击破后……同时使我方全体恢复战技点并激活终结技”：以前被击破时什么都没有。新字段 MON.sk[].bu：
    带这个天赋的敌人被弱点击破时我方全体角色（不含召唤物 / 忆灵、不含银狼LV.999 的隐藏分）能量回满到能开大
    （“激活终结技” = 回满，按用户 2026-10-25 对昔涟同一说法的确认）。“恢复战技点”没写恢复几个（官方参数 [0.5, 1, 1.5] 不像点数），没做，等用户确认。
    “行动额外延后”“受到的伤害大幅降低 / 额外提高”没写数值，没做。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 20 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D)
T = M.T
SN = lambda r: T(r.get('SkillName'))

# ---- A：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    d = M.L(f); assert max(x.get(k, x.get('GroupID', x.get('ID', 0))) for x in d) == v, f


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def official(nm, X):   # 官方原文里有“下次行动……【X】”
    ds = {M.desc(r) for r in M.MS.values() if SN(r) == nm}
    assert any(re.search(r'下次行动[^。【]{0,12}【' + re.escape(X) + '】', d) for d in ds), (nm, X, ds)


# ---- B1 ----
QF = [('「星核猎手」萨姆（完整）', 189, 190, [182, 189, 183, 184, 185, 186, 190], [182, 189, 190, 183, 184, 185, 186]),
      ('芒寒色正的银骑士', 518, 521, [501, 502, 505, 513, 514, 515, 516, 517, 518, 519, 521], [501, 502, 505, 513, 514, 515, 516, 517, 518, 521, 519]),
      ('云骑幻象', 624, 623, [622, 623, 624], [622, 624, 623]),
      ('虚数织叶者', 624, 623, [622, 623, 624], [622, 624, 623])]
for nm, a, b, q0, q1 in QF:
    m = tpl(nm); assert m['q'] == q0, (nm, m['q'])
    assert sorted(q0) == sorted(q1) and q1[q1.index(a) + 1] == b
    official(SK[a]['n'], SK[b]['n'])
    assert f'【{SK[b]["n"]}】' in SK[a]['d'] and SK[a]['t'] not in ('蓄力', '锁定'), SK[a]
    m['q'] = q1
assert SK[189].get('lk') == 'DHGDR-流火飞烬'
# 银骑士：授勋之力 / 不可抵挡的命运 同在第二阶段（ph 按 k 对齐）
m = tpl('芒寒色正的银骑士'); P2 = m['ph']['2']
assert P2[m['k'].index(518)] == [2] and P2[m['k'].index(521)] == [2]
m = tpl('「星核猎手」萨姆（完整）'); P3 = m['ph']['3']
assert P3[m['k'].index(189)] == [2, 3] and P3[m['k'].index(190)] == [2, 3]

# ---- B2 ----
D0 = '受到的伤害大幅降低，但在被弱点击破后，行动额外延后，受到的伤害额外提高，同时使我方全体恢复战技点并激活终结技。'
for j, sid, nm in ((412, 100401410, '无望冽风的幻灭者'), (122, 100501413, '无望冽风的幻灭者•虚妄之母'), (522, 302401322, '芒寒色正的银骑士')):
    r = M.MS[sid]; assert SN(r) == '破竹之势' and M.desc(r) == nm + D0, M.desc(r)
    k = SK[j]; assert k['n'] == '破竹之势' and k['t'] == '天赋' and k['d'] == nm + D0 and 'bu' not in k, k
    assert j in tpl(nm)['p']
    k['bu'] = 1
assert [i for i, k in enumerate(SK) if k['n'] == '破竹之势'] == [122, 412, 522]
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


rep('      negAdd(o, "brk");   // 击破附带的',
    '      { const m = monOf(en); for (const i of (m && m.p) || []) { const k = MON.sk[i]; if (!k || !k.bu) continue; const L = U.filter(z => hasEnergy(z) && !z.gone); for (const z of L) { curWhy = `${en.name}【${k.n}】激活终结技`; addEnergy(z, Math.max(0, eCfg(z).maxE - z.e), false); }\n'
    '        addLog(`${en.name}【${k.n}】：被弱点击破，我方全体激活终结技（能量回满${L.length ? "：" + L.map(z => z.name).join("、") : ""}；“恢复战技点”没写个数，没算）`, false, "var(--enemy)"); } }   // MON.sk.bu：破竹之势（敌人第 20 批 tools/enemy20.py）\n'
    '      negAdd(o, "brk");   // 击破附带的')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 20 批')
