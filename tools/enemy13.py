"""敌人第 13 批（2026-12-01 晚，每日敌人任务，没改 tv：只加 MON 的新条目 / 新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy13.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>

A. 新敌人 1 个：小队生命刺客（MonsterConfig 403202801，模板 4032028 = 时间刺客的模板，SpeedModifyValue 不同：速度 160；
   弱点 冰雷量、韧性 360；技能 共祭•亡死的黑云 / 共祭•将尽的命数 + 天赋 为我祷咏 / 为我设奠）。官方 StageConfig 没有关卡用到它，
   按 Mon.build 原样生成（和其他条目同一算法）。官方数据里 MON 没有的名字还剩：灵魂（3012033，速度 100、没有弱点、韧性 0、
   只有一招「其他」灵魂伤害传递，看不出谁召唤、会不会行动，存疑没加）、命运的大手 /（紧握）（冰 / 火两组看不出用哪组，等用户）。

B1. 兵戈扰攘的常胜军【纷争意志】（官方 401401315，PhaseList [2]）“每回合可以行动4次”：
    新字段 MON.sk[].apt = 每回合行动几次、MON.sk[].phl = 这个天赋的官方 PhaseList（写在天赋上）。
    引擎：aptOf(en) = 按阶段出招生效（eHpOn、敌人卡填了分阶段生命值、monPhV 有这个阶段数）时，当前阶段（min(ph, nb−1)+1）在 phl 里的天赋的 apt 最大值。
    开局和转阶段（endBar 里 phTok 之后）apt > 1 → en.dblN = apt、dblI = 0，沿用 4.7 归寂已有的“每回合几招”（dblN：后几次马上接着行动，
    行动轴标“连续行动”，每次都按一个回合结算，和归寂一样）。没填分阶段生命值 / 没开扣血 = 和以前完全一样。
    原文后半句“场上每有一个【被征服者】的【百炼战甲】未被破坏，则会施放百炼攻击技能”（被征服者、百炼攻击都不在官方 MonsterConfig 的这只怪的技能里）没做。
B2. 束身天除（「飞霄」之影 / 失控的飞霄 / 业火焚心的影将军，官方 200501003 / 2035010x3 原文“强化自身获得额外行动。”）：
    加 MON.sk[].ag = 1（和罪血眈视“施放该技能后再行动1次”同一写法：施放后马上再行动 1 次）。“强化自身”没写数值、心兽合击 / 心念合一的部位共鸣没做。
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 13 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D); T = M.T
names = [m['n'] for m in MON['m']]

# A. 小队生命刺客
assert '小队生命刺客' not in names
mc = M.MC[403202801]; assert M.name(403202801) == '小队生命刺客' and mc['MonsterTemplateID'] == 4032028
o = M.build(MON, 403202801)
assert o['s'] == 160 and o['w'] == '冰雷量' and o['tn'] == 360, o
assert [SK[i]['n'] for i in o['k']] == ['共祭•亡死的黑云', '共祭•将尽的命数'] and [SK[i]['n'] for i in o.get('p', [])] == ['为我祷咏', '为我设奠'], o
MON['m'].append(o)

# B1. 纷争意志
i287 = next(i for i in MON['m'][names.index('兵戈扰攘的常胜军')]['p'] if SK[i]['n'] == '纷争意志')
ok = M.MS[401401315]; assert T(ok['SkillName']) == '纷争意志' and M.desc(ok).startswith('【兵戈扰攘的常胜军】每回合可以行动4次') and ok.get('PhaseList') == [2]
assert 'apt' not in SK[i287]
SK[i287]['apt'] = 4; SK[i287]['phl'] = [2]
assert sum(1 for x in M.MS.values() if re.search(r'每回合可以行动\d次', M.desc(x))) == 1, '官方还有别的“每回合可以行动N次”'

# B2. 束身天除
bs = [i for i, k in enumerate(SK) if k['n'] == '束身天除']
assert len(bs) == 1 and SK[bs[0]]['d'] == '强化自身获得额外行动。' and 'ag' not in SK[bs[0]], bs
for sid in (200501003, 203501003, 203501103, 203501203): assert M.desc(M.MS[sid]) == '强化自身获得额外行动。', sid
SK[bs[0]]['ag'] = 1
own = sorted(m['n'] for m in MON['m'] if bs[0] in m.get('k', []))
assert own == ['「飞霄」之影', '业火焚心的影将军', '失控的飞霄'], own

s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)


a = '    for (const z of U) if (z.kind === "enemy" && z.phs) { const a = String(z.phm ?? phmDef(z)).split("|")[0]; if (a) { z.phm ??= phmDef(z); phTok(z, a.split("+")[0].trim().split("@")); } }   // 第 1 管也按 phm\n'
rep(a, a +
    '    const aptOf = en => { const V = eHpOn && Array.isArray(en.phs) ? monPhV(en, en.phs.length) : null; if (!V) return null; const m = MON.m.find(x => x.n === en.mon), P = Math.min(num(en.ph), V.nb - 1) + 1; let r = null; for (const i of (m && m.p) || []) { const k = MON.sk[i]; if (k && num(k.apt) > 1 && (!k.phl || k.phl.includes(P)) && (!r || num(k.apt) > r.n)) r = { n: num(k.apt), k }; } return r; };   // MON.sk.apt：天赋“每回合可以行动N次”，按阶段 phl（纷争意志；敌人第 13 批）\n'
    '    const aptSet = (en, lg) => { const r = aptOf(en); if (!r) return; en.dblN = r.n; en.dblI = 0; if (lg) addLog(`${en.name}【${r.k.n}】：每回合可以行动 ${r.n} 次（后 ${r.n - 1} 次马上接着行动）`, false, "var(--enemy)"); };\n'
    '    for (const z of U) if (z.kind === "enemy") aptSet(z, false);\n')
rep('        phTok(en, fl[0]);\n', '        phTok(en, fl[0]); aptSet(en, true);   // 转阶段：每回合行动几次（敌人第 13 批）\n')
rep('if (sk.ag && !FG) actor.again = true;   // MON.sk.ag：施放后再行动 1 次（罪血眈视；敌人第 3 批）',
    'if (sk.ag && !FG) actor.again = true;   // MON.sk.ag：施放后再行动 1 次（罪血眈视；敌人第 3 批）；束身天除“获得额外行动”（敌人第 13 批）')
# 卡片提示
rep('转阶段后从新阶段的第一招开始（下面标了“第几阶段”的招）</div>` : "")',
    '转阶段后从新阶段的第一招开始（下面标了“第几阶段”的招）${(m => ((m && m.p) || []).filter(i => MON.sk[i] && num(MON.sk[i].apt) > 1).map(i => `；【${MON.sk[i].n}】${MON.sk[i].phl ? "第 " + MON.sk[i].phl.join("、") + " 阶段" : ""}每回合行动 ${MON.sk[i].apt} 次`).join(""))(MON.m.find(x => x.n === u.mon))}</div>` : "")')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok', o['n'], o['s'], o['w'], o['tn'], o.get('a'), o.get('h'), SK[i287]['n'], SK[bs[0]]['n'])
