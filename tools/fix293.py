"""tv 293（2026-12-06）：用户定夺 D1 / D4 / D7 / E1。
D1 寒鸦天赋：“对【承负】目标施放普攻、战技、终结技时伤害提高 30%，持续 2 回合”——按挂在攻击者身上理解：
   ① 这次攻击：对【承负】目标的普攻 / 战技 / 终结技 +30%（新作用范围 sc "bsu"，追加攻击不再吃到）；
   ② 攻击后攻击者获得“造成的伤害 +30%，持续 2 回合”（按攻击者自己的回合），对非【承负】目标也生效（新出手条件 ec.nest + 作用范围 nbsu，免得对【承负】目标的普攻 / 战技 / 终结技和 ① 重复算）。
D4 飞霄 E2：飞霄自己的终结技（视为追加攻击）不计入（新字段 nsa → e.nsAs：队友触发里，行动者就是持有者自己且这次是“视为追加攻击”时跳过，不占每回合次数）。
D7 符玄 E2：同一次敌人行动（同一个回合）里所有受到致命伤害的目标都救下（新字段 fa → e.firstAct：first 的“每场一次”按回合记，同一回合内可再触发）。
E1：tv 116 / 117 / 119 / 122 / 125 / 130 / 132 迁移表 off0 写成了新说明，老存档里这些“默认关改默认开”的效果仍关着：这次替老存档打开（用户定 ①）。
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 293
F = Fix(sys.argv[1], TV, sys.argv[2])
# ---- D1 寒鸦 ----
C = F.C[1215]
old = [dict(e) for e in C['eff']]
t = F.eff(1215, '天赋：我方对【承负】的敌人施放普攻、战技、终结技时伤害 +30%')
O1 = t['n']
new = []
for e in old:
    if e['n'] == O1:
        a = dict(e); a['sc'] = 'bsu'; a['n'] = '天赋：我方对【承负】的敌人施放普攻、战技、终结技时，这次伤害 +30%（5 魂 33%；追加攻击不算）'
        new.append(a)
        new.append({"y": "dbuf", "t": "atk", "aw": "all", "aa": ["basic", "ebasic", "skill", "fskill", "ult"], "ns": "承负", "tg": "evt", "m": "dmg", "v": 30, "lv": [5, 33], "d": 2, "cnt": "own", "bk": "fe2", "ec": {"nest": "承负"},
                    "n": "天赋：对【承负】的敌人施放普攻、战技、终结技后，攻击者造成的伤害 +30%（5 魂 33%），持续 2 回合（按攻击者自己的回合；对【承负】目标由上一条算，不重复）"})
        new.append({"y": "dbuf", "t": "atk", "aw": "all", "aa": ["basic", "ebasic", "skill", "fskill", "ult"], "ns": "承负", "tg": "evt", "m": "dmg", "v": 30, "lv": [5, 33], "d": 2, "cnt": "own", "bk": "fe3", "ec": {"est": "承负"}, "sc": "nbsu",
                    "n": "天赋：上一条的 2 回合增伤，打【承负】目标的追加攻击等其他伤害也吃到（普攻 / 战技 / 终结技由第一条算，不重复）"})
    else: new.append(e)
F.rebuild(1215, new, rename={O1: new[[x['n'] for x in new].index('天赋：我方对【承负】的敌人施放普攻、战技、终结技时，这次伤害 +30%（5 魂 33%；追加攻击不算）')]['n']})
F.rep('(x[1] === "sb" && key === "sb")) ? num(x[2]) : 0), 0);', '(x[1] === "sb" && key === "sb") || (x[1] === "bsu" && /^(b|b2|s|s2|s3|s4|u|u2)$/.test(key)) || (x[1] === "nbsu" && !/^(b|b2|s|s2|s3|s4|u|u2)$/.test(key))) ? num(x[2]) : 0), 0);')
F.rep('c.brk == null && c.est == null &&', 'c.brk == null && c.est == null && c.nest == null &&')
F.rep('      if (c.est && !hasSt(en, c.est)) return 0;', '      if (c.est && !hasSt(en, c.est)) return 0;\n      if (c.nest && hasSt(en, c.nest)) return 0;   // 目标没有这个状态（寒鸦天赋攻击后的 2 回合增伤，tv 293）')
# ---- D4 飞霄 E2 ----
e2 = F.eid(1220, 2)['eff'][0]; assert e2['n'].startswith('E2：我方每施放 1 次追加攻击 +1 飞黄')
e2['nsa'] = 1; e2['n'] = 'E2：我方每施放 1 次追加攻击 +1 飞黄（每回合最多 6 次；飞霄自己的终结技“视为追加攻击”不算）'
F.rep('if (x.rfu) e.realFua = 1;', 'if (x.rfu) e.realFua = 1; if (x.nsa) e.nsAs = 1; if (x.fa) e.firstAct = 1;')
F.rep('（tv 264）\n          if (lim > 0 && (teamCnt[k] || 0) >= lim) continue;\n',
      '（tv 264）\n          if (e.nsAs && fuaAs && who === u) continue;   // 自己的“视为追加攻击”不算（飞霄 E2，tv 293）\n          if (lim > 0 && (teamCnt[k] || 0) >= lim) continue;\n')
F.rep('      try { teamFire("aFua", u); if (!as) atkAct(u, true); } finally { u.lastAct = la; }',
      '      const pAs2 = fuaAs; fuaAs = !!as;\n      try { teamFire("aFua", u); fuaAs = pAs2; if (!as) atkAct(u, true); } finally { u.lastAct = la; fuaAs = pAs2; }')
# ---- D7 符玄 E2 ----
f2 = F.eid(1208, 2)['eff'][0]; assert f2['n'].startswith('E2 柔兆') and f2.get('first')
f2['fa'] = 1; f2['n'] = 'E2 柔兆：【穷观阵】开启时，受到致命伤害的我方目标不倒下，回复其 70% 生命上限（每场 1 次；同一次敌人行动里受到致命伤害的都救下）'
F.rep('      if (eff.first) { const k = (src ? src.id : "ev") + ":first:" + eff.id; if (firedMap[k]) return; firedMap[k] = 1; }',
      '      if (eff.first) { const k = (src ? src.id : "ev") + ":first:" + eff.id; if (firedMap[k] && !(eff.firstAct && firedMap[k] === "t" + turnSeq)) return; firedMap[k] = eff.firstAct ? "t" + turnSeq : 1; }   // firstAct：同一个回合（同一次敌人行动）内可再触发（符玄 E2，tv 293）')
log = """<li><b>2026-12-06（用户定夺 D1 / D4 / D7 / E1）：tv 293（tools/fix293.py）</b>。① <b>寒鸦天赋</b>：只算普攻 / 战技 / 终结技（以前追加攻击也吃到）；攻击后攻击者获得“造成的伤害 +30%，持续 2 回合”（按攻击者自己的回合，打非【承负】目标也生效；对【承负】目标不重复算）。② <b>飞霄 2 魂</b>：飞霄自己的终结技（视为追加攻击）不再 +1 飞黄。③ <b>符玄 2 魂</b>：同一次敌人行动里所有受到致命伤害的目标都救下（以前只救第一个）。④ <b>老存档</b>：tv 116～132 那几批“默认关改默认开”的效果（玲可 / 姬子 / 杰帕德 / 卡芙卡 / 素裳 / 黑塔 / 桂乃芬等 10 条），老存档迁移时没打开，这次替你打开（你手动关过的也会打开）。<b>对已有配置</b>：带寒鸦、飞霄 2 魂的队伍伤害 / 飞黄会变；E1 那几条打开后相关队伍结果可能变。</li>"""
record = "2026-12-06：tv 293（tools/fix293.py）。D1 寒鸦 sc bsu / nbsu + ec.nest；D4 飞霄 E2 nsa；D7 符玄 E2 fa；E1 老存档打开 off0 漏掉的 10 条。"
F.finish('用户定夺 D1 / D4 / D7 / E1', log, record)
# E1：自定义迁移
L = {}
for tv in (116, 117, 119, 122, 125, 130, 132):
    d = json.loads(re.search(r'const TPLFIX%d = (\{.*?\});\r?\n' % tv, F.s).group(1))
    for cid, f in d.items():
        for o in f.get('off0', []): L.setdefault(cid, []).append(o)
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
o = 'function fixTpl293(s) { const keep = S; S = s; try { fixTpl(s, TPLFIX293); }'
assert s.count(o) == 1
s = s.replace(o, 'const ON293 = ' + json.dumps(L, ensure_ascii=False) + ';\n  function fixTpl293(s) { const keep = S; S = s; try { fixTpl(s, TPLFIX293); for (const u of s.units) { const L = ON293[String(u.tplId)]; if (L) for (const e of u.effects || []) if (e.off && L.includes(e.note)) delete e.off; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV, sum(len(v) for v in L.values()))
