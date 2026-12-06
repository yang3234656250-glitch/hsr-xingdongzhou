"""敌人第 18 批（2026-12-06 晚，每日敌人任务，没改 tv：只加 MON.sk 新字段 + 引擎读它，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy18.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条，
   MonsterConfig 里 MON 没有的名字仍只有 灵魂（3012033）、命运的大手 /（紧握）（等用户定，见差异清单「二」）。
B1. 蓄力招“获得韧性保护”（官方 MonsterSkillConfig 原文）：
     酬宾喷泉 300302004 / 300302104 / 300302204（MON.sk 732 / 735 / 738）“进入蓄力状态，获得韧性保护，下次行动时施放【无限畅饮】/【疯狂畅饮】”
     筑巢育卵 802501107（MON.sk 140）“进入蓄力状态，获得韧性保护……持续直到下次行动”
     值日准备中… 501402505（MON.sk 1390，帕姆王（承露天人））“进入【摩拳擦掌】状态，获得【韧性保护】效果，下次行动时施放……”
   新字段 MON.sk[].tp = 1：施放后到这个敌人下一次行动开始前，韧性无法被削减（toughHit / tfix 跳过，没有削韧、不会被击破、没有超击破）。
   注意：值日准备中…其他版本写的是【弱点无效】（MON.sk 331 / 1229），含义和韧性保护是不是一样官方没写，没改（存疑，记进清单）。
B2. 于痛苦的芬芳中死去（MON.sk 293，玻吕刻斯 /（污染），官方 401403005 / 401403205 / 401403505）
   “在二阶段，还会使自身下次行动前，韧性无法被削减并免疫来自我方目标造成的行动延后效果”：
   tp 1 + tpp [2]（只在第二阶段：按阶段出招生效 = 开了“我方伤害扣敌人生命值”、敌人卡填了 2 条分阶段生命值，和纷争意志 phl 同一个判断）+ nd 1
   （新字段：保护期间我方造成的行动延后（推条效果 delay 正数）不生效，日志写“免疫行动延后”）。
   （完整）版 297 的原文是三阶段另一套，不改；遐蝶首领 475 / 练度不够的遐蝶 509 原文没有这句，不改。
"""
import sys, json, os, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 18 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D)
T = M.T

# 官方原文 → MON.sk 下标（按名字 + 原文逐字对上）
WANT = {  # 官方 SkillID: (MON.sk 下标, 要求原文里有的句子)
    300302004: (732, '进入蓄力状态，获得韧性保护，下次行动时施放【无限畅饮】'),
    300302104: (735, '进入蓄力状态，获得韧性保护，下次行动时施放【无限畅饮】'),
    300302204: (738, '进入蓄力状态，获得韧性保护，下次行动时施放【疯狂畅饮】'),
    802501107: (140, '进入蓄力状态，获得韧性保护，并获得一定数量的【虫卵】，持续直到下次行动'),
    501402505: (1390, '获得【韧性保护】效果，下次行动时施放【饱和式大扫除！】'),
    401403005: (293, '在二阶段，还会使自身下次行动前，韧性无法被削减并免疫来自我方目标造成的行动延后效果'),
}
for sid, (j, txt) in WANT.items():
    ok = M.desc(M.MS[sid])
    assert txt in ok, (sid, ok)
    assert SK[j]['n'] == T(M.MS[sid]['SkillName']) and txt in SK[j]['d'], (j, SK[j])
for sid in (401403205, 401403505): assert WANT[401403005][1] in M.desc(M.MS[sid])
# 没改的同名招：原文确实不同
assert '韧性保护' not in SK[331]['d'] and '弱点无效' in SK[331]['d'] and '弱点无效' in SK[1229]['d'] and '韧性' not in SK[386]['d']
assert '二阶段' not in SK[297]['d'] and '二阶段' not in SK[475]['d']
for j in (732, 735, 738, 140, 1390): assert 'tp' not in SK[j]; SK[j]['tp'] = 1
assert 'tp' not in SK[293]; SK[293].update({'tp': 1, 'tpp': [2], 'nd': 1})
# 玻吕刻斯 /（污染）的 ph：293 在第二阶段的出招表里（[] = 全部阶段）
for nm in ('冥魂渡者，死龙残躯，玻吕刻斯', '冥魂渡者，死龙残躯，玻吕刻斯（污染）'):
    m = [x for x in MON['m'] if x['n'] == nm]; assert len(m) == 1
    m = m[0]; i = m['k'].index(293); assert m['ph']['2'][i] in ([], [2], [1, 2])
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


# 1. 敌方回合开始：韧性保护结束
rep('        actor.dlC = {};   // 每回合推条次数清零（瓦尔特【失重】受击推条最多 8 次）\n',
    '        actor.dlC = {};   // 每回合推条次数清零（瓦尔特【失重】受击推条最多 8 次）\n'
    '        if (actor.tpr) { actor.tpr = null; actor.ndl = null; marks.push({ t, uid: actor.id, label: "韧性保护结束", color: "var(--enemy)", from: "" }); }   // MON.sk.tp：韧性保护到它下一次行动开始（敌人第 18 批）\n')
# 2. 施放时获得
rep('          if (sk.ag && !FG) actor.again = true;',
    '          if (sk.tp && !FG && (!sk.tpp || (phV && sk.tpp.includes(Math.min(num(actor.ph), phV.nb - 1) + 1)))) {   // MON.sk.tp：蓄力招“获得韧性保护”，到下一次行动前韧性无法被削减；tpp = 只在这些阶段；nd = 同时免疫我方造成的行动延后（敌人第 18 批）\n'
    '            actor.tpr = true; if (sk.nd) actor.ndl = true; marks.push({ t, uid: actor.id, label: "韧性保护", color: "var(--enemy)", from: "" });\n'
    '            addLog(`${actor.name}【${sk.n}】：获得韧性保护（下次行动前韧性无法被削减${sk.nd ? "，并免疫我方造成的行动延后" : ""}）`, false, "var(--enemy)"); }\n'
    '          if (sk.ag && !FG) actor.again = true;')
# 3. 削韧：攻击
rep('        const was = !!en.broken;\n        const amt = base * cUp',
    '        const was = !!en.broken;\n        if (en.tpr && !was) return;   // 韧性保护：韧性无法被削减（敌人第 18 批）\n        const amt = base * cUp')
# 4. 削韧：直接削韧效果
rep('          if (tg.broken) continue;\n          const key = own.id + ":" + (eff.bk || eff.id);',
    '          if (tg.broken) continue;\n          if (tg.tpr) { addLog(`${tg.name} 处于韧性保护：${src.name} 没有削韧`, false, srcColor); continue; }   // 敌人第 18 批\n          const key = own.id + ":" + (eff.bk || eff.id);')
# 5. 行动延后
rep('        else if (eff.type === "delay") { if (num(eff.turnCap) > 0) {',
    '        else if (eff.type === "delay") { if (v > 0 && tg.ndl && tg.kind === "enemy" && src && (ownerOf(src) || src).kind === "ally") { addLog(`${tg.name} 免疫行动延后（${src.name} 的 ${fmt(v, 1)}%）`, false, srcColor); continue; }   // MON.sk.nd（玻吕刻斯第二阶段；敌人第 18 批）\n'
    '          if (num(eff.turnCap) > 0) {')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 18 批')
