"""敌人第 10 批（2026-11-28 晚，每日敌人任务，没改 tv：只加 MON.sk 的新字段和引擎里“没有就是旧行为”的分支，敌人卡不用迁移）。
用法：python3 -I tools/enemy10.py index.html <更新日志 li 文件>

新敌人 0 个：官方 ChallengeGroupConfig / ChallengeStoryGroupConfig / ChallengeBossGroupConfig 最新仍是 1037 / 2028 / 3023、
ChallengePeakGroupConfig 最新 11（都已在 STG）；MonsterConfig 2781 条按名字扫，MON 没有的名字仍只有 灵魂、小队生命刺客、命运的大手 /（紧握）。

C1. 枯茎朽骨的引路人【苦涩送来迟到的死讯】（MON.sk 445，官方 MonsterSkillConfig + TextMapCHS 原文）：
      「使所有处于弱点击破状态下的【哀悯长臂】解除弱点击破状态，恢复所有韧性，并立即行动。」
    以前：标签「辅助」不打人，什么都不做。
    现在：新字段 MON.sk[].ub = "哀悯长臂"（名字前缀）：施放时场上所有处于弱点击破状态的这类敌人 broken = false、韧性回满、行动提前 100%（pull 10000）。
          没有处于弱点击破状态的就只写一行日志。冻结 / 禁锢 / 纠缠这类击破附带的控制不清（原文只写“解除弱点击破状态”，存疑记在清单）。
C2. 枯茎朽骨的引路人【淹没光彩的深渊】（MON.sk 452，天赋）：
      「【枯茎朽骨的引路人】没有弱点。当【哀悯长臂】处于弱点击破状态时，其初始弱点会被添加到其他所有敌方目标，直到其从弱点击破状态恢复。」
    新字段 MON.sk[].bwk = "哀悯长臂"（写在天赋上）：拥有这个天赋的敌人在场时，syncAw() 把每个处于弱点击破状态的这类敌人的弱点（monOf().w，含按关卡的 stw）
          作为 en.wk 里带 aw 的一条（left Infinity）加给其他所有在场敌人；它恢复韧性（敌方回合开始）、被【苦涩送来迟到的死讯】解除、被消灭、
          转阶段 / 重新登场后重新计算。带 aw 的弱点不算负面效果（negOf、转阶段的减益个数都跳过）。
          “引路人没有弱点”：官方 MonsterConfig 401403601～604 的 StanceWeakList 是 冰风量虚（= 两组哀悯长臂弱点的并集），和天赋原文矛盾，没改，等用户确认。
（推不上仓库，2026-11-29 每日校对按项目文档转录合回。）
"""
import sys, json, re, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import page, grab

P, LOGF = sys.argv[1], sys.argv[2]
s, crlf = page(P)
assert '敌人第 10 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
SK = MON['sk']
users = {}
for m in MON['m']:
    for i in m.get('k', []) + m.get('p', []): users.setdefault(i, []).append(m['n'])

UB = '使所有处于弱点击破状态下的【哀悯长臂】解除弱点击破状态，恢复所有韧性，并立即行动。'
BWK = '当【哀悯长臂】处于弱点击破状态时，其初始弱点会被添加到其他所有敌方目标，直到其从弱点击破状态恢复。'
ub = [i for i, k in enumerate(SK) if k['d'] == UB]
bw = [i for i, k in enumerate(SK) if BWK in k['d']]
assert ub == [445] and bw == [452], (ub, bw)
assert SK[445]['n'] == '苦涩送来迟到的死讯' and SK[445]['t'] == '辅助' and users[445] == ['枯茎朽骨的引路人']
assert SK[452]['n'] == '淹没光彩的深渊' and SK[452]['t'] == '天赋' and users[452] == ['枯茎朽骨的引路人']
assert any(m['n'] == '哀悯长臂' for m in MON['m'])
assert 'ub' not in SK[445] and 'bwk' not in SK[452]
SK[445]['ub'] = '哀悯长臂'
SK[452]['bwk'] = '哀悯长臂'
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]

def rep(a, b, n=1):
    global s
    assert s.count(a) == n, (s.count(a), a[:80]); s = s.replace(a, b)

# syncAw：定义在 doBreak 前面
rep('    const doBreak = (en, o, el, mx) => {\n',
    '    let awPrev = "";\n'
    '    const syncAw = () => {   // MON.sk.bwk：【淹没光彩的深渊】处于弱点击破状态的【哀悯长臂】的初始弱点添加给其他所有敌方目标，直到它恢复（敌人第 10 批 tools/enemy10.py）\n'
    '      let src = null, hold = null;\n'
    '      for (const z of U) if (z.kind === "enemy" && !z.gone) { const m = monOf(z); for (const i of (m && m.p) || []) { const k = MON.sk[i]; if (k && k.bwk) { (src ||= new Set()).add(String(k.bwk)); hold ||= z; } } }\n'
    '      if (!src && !awPrev) return;\n'
    '      for (const z of U) if (z.kind === "enemy" && z.wk && z.wk.some(q => q.aw)) z.wk = z.wk.filter(q => !q.aw);\n'
    '      const on = [];\n'
    '      if (src) for (const a of U) { if (a.kind !== "enemy" || a.gone || !a.broken || ![...src].some(p => String(a.mon || "").startsWith(p))) continue; const w = String((monOf(a) || {}).w || ""); if (!w) continue; on.push(a.name + "（" + w + "）");\n'
    '        for (const z of U) if (z.kind === "enemy" && z !== a && !z.gone) (z.wk ||= []).push({ key: "aw:" + a.id, el: w, left: Infinity, own: "", aw: a.id }); }\n'
    '      const sig = on.join("、"); if (sig !== awPrev) { addLog(hold ? `${hold.name}【${MON.sk[(monOf(hold).p || []).find(i => MON.sk[i] && MON.sk[i].bwk)].n}】：${sig ? sig + " 处于弱点击破状态，弱点添加给其他所有敌方目标" : "哀悯长臂都已恢复，添加的弱点移除"}` : "添加的弱点移除", false, "var(--enemy)"); awPrev = sig; }\n'
    '    };\n'
    '    const doBreak = (en, o, el, mx) => {\n')
rep('      addLog(`${o.name} 击破 ${en.name} 的弱点（${el}属性）：行动延后 25%${extra}`, false, o.color); log[log.length - 1].dd = [r];\n',
    '      addLog(`${o.name} 击破 ${en.name} 的弱点（${el}属性）：行动延后 25%${extra}`, false, o.color); log[log.length - 1].dd = [r];\n'
    '      syncAw();\n')
# 不算负面效果
rep('      for (const w of en.wk || []) k.add("w:" + (w.own || "") + (w.el || ""));\n',
    '      for (const w of en.wk || []) if (!w.aw) k.add("w:" + (w.own || "") + (w.el || ""));   // aw：【淹没光彩的深渊】添加的弱点不是负面效果\n')
rep('(en.dots || []).length + (en.wk || []).length + Object.keys(en.st || {}).length; en.ph++;',
    '(en.dots || []).length + (en.wk || []).filter(q => !q.aw).length + Object.keys(en.st || {}).length; en.ph++;')
# 恢复 / 消灭 / 转阶段 / 重新登场
a = 'if (actor.broken) { actor.broken = false; actor.yh = 0; actor.cmzUsed = false; actor.cmz = null; actor.tcur = toughMax(actor); marks.push({ t, uid: actor.id, label: "韧性恢复", color: actor.color, from: actor.name }); }'
rep(a, a[:-1] + 'syncAw(); }')
a = '      en.broken = false; en.tcur = toughMax(en); }   // 韧性回满'
rep(a, '      en.broken = false; en.tcur = toughMax(en); } syncAw();   // 韧性回满')
a = '      en.buffs = []; en.dots = []; en.wk = []; en.st = {}; en.frozen = false; en.cmz = null; en.cmzUsed = false; en.yh = 0; en.broken = false; en.tcur = toughMax(en);\n      const first = en.rv0F;'
rep(a, a.replace('en.tcur = toughMax(en);\n', 'en.tcur = toughMax(en); syncAw();\n'))
a = '      fireAll("ekill", en);   // 敌人被消灭时（事件对象 = 这个敌人）\n'
rep(a, '      syncAw();   // 被消灭的哀悯长臂 / 引路人：添加的弱点重新计算（敌人第 10 批）\n' + a)
# ub
a = '          if (sk.ag && !FG) actor.again = true;'
rep(a,
    '          if (sk.ub) { const L2 = U.filter(z => z.kind === "enemy" && z !== actor && !z.gone && z.broken && String(z.mon || "").startsWith(String(sk.ub)));   // MON.sk.ub：【苦涩送来迟到的死讯】（敌人第 10 批 tools/enemy10.py）\n'
    '            for (const z of L2) { z.broken = false; z.yh = 0; z.cmzUsed = false; z.cmz = null; z.tcur = toughMax(z); pull(z, 10000); marks.push({ t, uid: z.id, label: "韧性恢复", color: z.color, from: actor.name }); }\n'
    '            if (L2.length || U.some(z => z.kind === "enemy" && !z.gone && String(z.mon || "").startsWith(String(sk.ub)))) addLog(`${actor.name}【${sk.n}】：${L2.length ? L2.map(z => z.name).join("、") + " 解除弱点击破状态、恢复全部韧性并立即行动（行动提前 100%）" : "没有处于弱点击破状态的" + sk.ub}`, false, "var(--enemy)"); if (L2.length) syncAw(); }\n'
    + a)

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok ub', SK[445]['n'], 'bwk', SK[452]['n'])
