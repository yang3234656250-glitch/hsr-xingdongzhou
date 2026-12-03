"""敌人第 15 批（2026-12-03 晚，每日敌人任务，没改 tv：只加 MON.sk 的新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy15.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。

B1. 罪血眈视（官方 406401003 / 103 / 203 / 303 / 403，MON.sk 390）“锁定指定我方角色……并在数个回合内对该目标施放【罪血嚼齿】和【罪血锯刑】。施放该技能后再行动1次”：
    以前锁定不生效，再行动的那一招【罪血锯刑】按“轮流”打下一个角色。现在 sk.lk = "罪血锯刑"（沿用敌人第 9 批的锁定写法：下一次行动是点名招式就打锁定的角色）。
    4 个用到它的模板（弗兰肯Official、迷惘之渊的裁定者、金血忆灵•裁定忘却之形 /（完整））默认出招表里眈视后面紧接锯刑，所以再行动的锯刑打锁定的角色。
    “数个回合内”（官方参数 [0.5, 0, 3] 的 3 可能是回合数，原文没写）之后的嚼齿 / 锯刑仍按轮流（存疑，记在差异清单）。
B2. 使者带锁链（MON.sk 596 / 598，官方 300303003 / 103 / 203 / 303）“锁定一个目标……下次行动施放【笼中传福音】。蓄力期间如果受到其他单位攻击，将会同时锁定发动攻击的我方单位”
    + 笼中传福音（MON.sk 597）“对被锁定的我方目标造成大量物理属性伤害，伤害由目标平均分摊”：
    以前锁定不生效，笼中传福音（标签分摊）打我方全体 4 人。现在 596 / 598 加 lk "笼中传福音" + lka 1（蓄力期间攻击它的我方角色也被锁定，atkAct 里按 hitEns() 记下），
    597 加 lo 1（有锁定时只打被锁定的角色）。召唤物 / 忆灵攻击它时不锁定（敌人攻击页面只打角色），写日志。没有锁定（用户自己改了出招）时和以前一样打全体。
    散装英雄王的使者带锁链（753，“进入蓄力状态”没有锁定）和它的笼中传福音（754，群攻“对我方全体”）不动。
B3. 标签「分摊」、原文“伤害由目标 / 我方全体单位平均分摊”的 14 招加 sh 1：开“敌人伤害扣我方生命值”时每个目标的伤害 = 倍率 ÷ 目标人数（以前每人都按全额）。
    摇滚时刻！（标签分摊，原文“对我方全体目标造成大量虚数属性伤害”，没写分摊）不加。
（2026-12-03 每日校对：push 被拒的那次按项目文档「敌人任务-2026-12-03-敌人第15批-未推送补丁」转录合回。）
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 15 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
M = Mon(D)

# ---- 官方原文核对 ----
def offi(name):
    return [(sid, M.desc(x)) for sid, x in M.MS.items() if M.T(x.get('SkillName')) == name]

dd = offi('罪血眈视'); assert dd and all('在数个回合内对该目标施放【罪血嚼齿】和【罪血锯刑】。施放该技能后再行动1次' in d for _, d in dd), dd
lk = offi('使者带锁链'); assert {sid for sid, d in lk if '将会同时锁定发动攻击的我方单位' in d or '锁定发动攻击的我方单位' in d} >= {300303003, 300303103, 300303203, 300303303}, lk

# B1
k = SK[390]; assert k['n'] == '罪血眈视' and k.get('ag') == 1 and 'lk' not in k and k['t'] == '锁定', k
k['lk'] = '罪血锯刑'
users = [m for m in MON['m'] if 390 in m.get('k', [])]
assert sorted(m['n'] for m in users) == sorted(['弗兰肯Official', '迷惘之渊的裁定者', '金血忆灵•裁定忘却之形', '金血忆灵•裁定忘却之形（完整）']), [m['n'] for m in users]
for m in users:
    q = m['q']; i = q.index(390); assert SK[q[(i + 1) % len(q)]]['n'] == '罪血锯刑', m['n']

# B2
for i in (596, 598):
    k = SK[i]; assert k['n'] == '使者带锁链' and k['t'] == '蓄力' and '锁定发动攻击的我方单位' in k['d'] and 'lk' not in k, k
    k['lk'] = '笼中传福音'; k['lka'] = 1
k = SK[597]; assert k['n'] == '笼中传福音' and k['t'] == '分摊' and k['d'].startswith('对被锁定的我方目标') and 'lo' not in k, k
k['lo'] = 1
assert SK[753]['n'] == '使者带锁链' and '锁定' not in SK[753]['d'] and SK[754]['t'] == '群攻'
for m in MON['m']:
    q = m.get('q', [])
    for i in (596, 598):
        if i in q: assert SK[q[(q.index(i) + 1) % len(q)]]['n'] == '笼中传福音', m['n']

# B3
sh = []
for i, k in enumerate(SK):
    if k['t'] == '分摊':
        if '平均分摊' in k['d']: k['sh'] = 1; sh.append(i)
        else: assert k['n'] == '摇滚时刻！', k
assert len(sh) == 14, sh
print('B1 眈视', len(users), 'B2 锁链 2 + 597', 'B3 sh', len(sh))
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(a, b, k=1):
    global s
    assert s.count(a) == k, (s.count(a), a[:80]); s = s.replace(a, b)


# 引擎：锁定（lkS = 这次点名招式的锁定目标；lo 只打锁定的）
a = 'if (actor.lkT) { const L = actor.lkT, z = !tz && actor.xqK == null && aw !== "all" && sk.n === L.n ? pool.find(x => x.id === L.id) : null; actor.lkT = null; if (z) {'
rep(a, 'let lkS = null; if (actor.lkT) { const L = actor.lkT, lkOk = !tz && actor.xqK == null && aw !== "all" && sk.n === L.n, z = lkOk ? pool.find(x => x.id === L.id) : null; actor.lkT = null; if (lkOk && sk.lo) { lkS = pool.filter(x => x.id === L.id || (L.add || []).includes(x.id)); if (!lkS.length) lkS = null; } if (z) {')
a = '          if (num(sk.sw) && tgs.length > Math.abs(num(sk.sw))) tgs = num(sk.sw) > 0 ? pool.slice(0, num(sk.sw)) : pool.slice(num(sk.sw));'
i = s.index(a); j = s.index('\n', i) + 1
s = s[:j] + '          if (lkS) { tgs = lkS; if (!main || !tgs.includes(main)) main = tgs[0]; addLog(`${actor.name}【${sk.n}】只打被锁定的 ${tgs.map(x => x.name).join("、")}${sk.sh ? "（伤害平均分摊）" : ""}`, false, "var(--enemy)"); }   // MON.sk.lo：只打锁定的目标（笼中传福音；敌人第 15 批）\n' + s[j:]
# 分摊：倍率 ÷ 目标人数
a = 'const dmgTo = tg => !xr || !(eA > 0) ? 0 : eA * (num(xr[2]) > 1 ? num(xr[0]) * num(xr[2]) / Math.max(1, tgs.length) : tg === main || !main || HITALL.includes(tT) || sk.ha ? num(xr[0]) : num(xr[1])) * allyDefM(tg, actor);'
rep(a, 'const dmgTo = tg => !xr || !(eA > 0) ? 0 : eA * (num(xr[2]) > 1 ? num(xr[0]) * num(xr[2]) / Math.max(1, tgs.length) : tg === main || !main || HITALL.includes(tT) || sk.ha ? num(xr[0]) : num(xr[1])) / (sk.sh ? Math.max(1, tgs.length) : 1) * allyDefM(tg, actor);   // MON.sk.sh：伤害由目标平均分摊（敌人第 15 批）')
# 设锁定时带 add（lka：蓄力期间攻击它的我方角色也被锁定）
rep('if (sk.lk) actor.lkT = { id: main.id, n: sk.lk };', 'if (sk.lk) actor.lkT = sk.lka ? { id: main.id, n: sk.lk, add: [] } : { id: main.id, n: sk.lk };')
# atkAct：攻击带 add 的锁定敌人 → 记下攻击者
a = 'if (ctE && ctE.length) ctrHit(who, ctE); };'
rep(a, 'if (ctE && ctE.length) ctrHit(who, ctE); if (who && who.kind === "ally" && U.some(z => z.kind === "enemy" && z.lkT && z.lkT.add && !z.gone)) lkAdd(who); };\n'
    '    const lkAdd = who => { for (const en of hitEns()) { const L = en.lkT; if (!L || !L.add || en.gone || who.id === L.id || L.add.includes(who.id)) continue;   // MON.sk.lka：使者带锁链“蓄力期间如果受到其他单位攻击，将会同时锁定发动攻击的我方单位”（敌人第 15 批）\n'
    '      if (who.sm) { if (!L.smLog) { L.smLog = 1; addLog(`${en.name} 蓄力中：攻击者 ${who.name} 是召唤物 / 忆灵，页面的敌人攻击只打角色，没锁定`, false, "var(--enemy)"); } continue; }\n'
    '      L.add.push(who.id); addLog(`${en.name} 蓄力中受到 ${who.name} 攻击：同时锁定 ${who.name}，下次【${L.n}】也打他`, false, "var(--enemy)"); } };')
# 卡片“点技能加到末尾”按钮：分摊 / 只打锁定的
rep('${num(MON.sk[k].sw) ? (MON.sk[k].sw > 0 ? " · 左起 " : " · 右起 ") + Math.abs(MON.sk[k].sw) + " 人" : ""}',
    '${num(MON.sk[k].sw) ? (MON.sk[k].sw > 0 ? " · 左起 " : " · 右起 ") + Math.abs(MON.sk[k].sw) + " 人" : ""}${MON.sk[k].lo ? " · 只打锁定的" : ""}${MON.sk[k].sh ? " · 平均分摊" : ""}')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok')
