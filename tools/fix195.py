"""tv 195（2026-11-30）：差异清单第 69 批（光锥 比阳光更明亮的 / 惊魂夜 / 命运从未公平 / 孤独的疗愈；引擎 killDot 修正）
官方原文和参数：Mar-7th StarRailRes index_new/cn/light_cone_ranks.json（参数 params[叠影-1]）。

0. 新发现（引擎 bug）：消灭事件 fireEv("kill", 击杀者) 的事件对象是击杀者（我方角色），而 killDot（模板字段 kd，“只算身上有这种持续伤害的敌人被消灭”）
   检查的是事件对象身上的持续伤害 —— 我方角色身上没有，所以 tv 194 把 kd 真正写到卡片上以后，卡芙卡行迹掠夺、桑博 E2 一次都不会触发
   （实测：卡芙卡 + 黑天鹅打 5 个带【触电】的敌人，4 个被消灭，掠夺 0 次）。改成看被消灭的那个敌人（killEnemy 里记 killEn）；
   手动“消灭敌人”事件没有具体敌人，killDot 的效果不触发（和这两条说明“需要开「我方伤害扣敌人生命值」”一致）。
   killDot 新写法 "own" = 被消灭的敌人身上有效果持有者（含其召唤物）施加的任意持续伤害（孤独的疗愈）。
1. 比阳光更明亮的 23015“当装备者施放普攻时，获得1层【龙吟】，持续#2回合。每层【龙吟】使装备者的攻击力提高#4%，能量恢复效率提高#5%。【龙吟】最多叠加#3层”：
   页面只有攻击力那条，充能效率只在 notes 里。新加一条 erbuff t basic、st 2、d 2、bk lc（和攻击力那条同时机、同持续），v = #5 [6, 7, 8, 9, 10]；notes 删掉。
   影响能量 / 开大时机（丹恒•饮月专武；强化普攻也算施放普攻，和攻击力那条一样）。
2. 惊魂夜 23017“当装备者为我方目标提供治疗时，使该目标的攻击力提高#3%，该效果最多叠加#4层，持续#5回合”：
   页面是 t hgive、tg evt，hgive 的事件对象是治疗者的主人，攻击力加到了装备者自己身上，只治疗自己时不触发，群体治疗一次只叠 1 层。
   改成 t aHeal aw all + hme（只算装备者 / 自己忆灵提供的治疗）、tg evt：每个被治疗的目标各叠 1 层（只影响伤害）。
3. 命运从未公平 23023“当装备者为我方目标提供护盾时，使装备者的暴击伤害提高#2%，持续#3回合”：
   页面是 t shield（装备者自己受到护盾时）。改成 t aGive aw self + 新条件 gsh（字段 gvSh：aGive 只在提供护盾时触发，提供治疗不算）。只影响伤害。
5. 桑博 E1 / E2 带着 xe 6（6 魂起不生效）却没有 6 魂替换版本：6 魂桑博的 E1（战技额外 1 层风化）、E2（风化敌人被消灭时全体叠 1 层）整条失效。
   去掉 xe，加 v6 72.2（6 魂时挂的风化倍率和 6 魂版本一致）。存疑没改：E6“伤害倍率提高15%”是 +15 个百分点（6 魂版本 72.2 = 57.2 + 15）还是 ×1.15
   （基础效果的 v6 [59.8, 65.78]，6 魂时被 xe 关掉、用不到），原文看不出，按现在的 72.2。
4. 孤独的疗愈 24003“陷入装备者施加的持续伤害效果的敌方目标被消灭时，装备者恢复#4点能量”：以前默认关（kill ew any，不看持续伤害），
   改成 kd "own"、默认开（开了“我方伤害扣敌人生命值”才会有敌人被消灭）。#4 [4, 4.5, 5, 5.5, 6]，吃充能效率（原文没写“固定”）。
老存档：装了这 4 把光锥的卡片、桑博的卡片 applyEquip；惊魂夜 / 命运从未公平旧条目关着的，新条目也关着；孤独的疗愈旧条目原来就是默认关，新条目一律开。
用法：python3 tools/fix195.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 195
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
L = {l['id']: l for l in F.DB['lcs']}
col = lambda lid, k: [p[k] for p in LR[str(lid)]['params']]
r4 = lambda v: round(v * 100, 4)

# ---------- 1. 比阳光更明亮的 ----------
d = LR['23015']['desc']
assert '当装备者施放普攻时，获得1层【龙吟】，持续#2[i]回合。每层【龙吟】使装备者的攻击力提高#4[i]%，能量恢复效率提高#5[f1]%。【龙吟】最多叠加#3[i]层' in d, d
assert col(23015, 1) == [2] * 5 and col(23015, 2) == [2] * 5 and [r4(x) for x in col(23015, 3)] == [18, 21, 24, 27, 30] and [r4(x) for x in col(23015, 4)] == [6, 7, 8, 9, 10]
E = L[23015]['eff']; assert len(E) == 1
a = E[0]; assert a['y'] == 'dbuf' and a['t'] == 'basic' and a['m'] == 'atkP' and a['st'] == 2 and a['d'] == 2 and a['bk'] == 'lc' and a['v'] == [18, 21, 24, 27, 30]
N15 = '光锥【龙吟】：施放普攻时能量恢复效率提高，最多 2 层，持续 2 回合'
E.append({'y': 'erbuff', 't': 'basic', 'tg': 'self', 'v': [6, 7, 8, 9, 10], 'st': 2, 'd': 2, 'bk': 'lc', 'n': N15})
assert L[23015]['notes'] == ['抵死：每层【龙吟】使装备者的攻击力提高18%，能量恢复效率提高6%'], L[23015]['notes']
L[23015]['notes'] = []

# ---------- 2. 惊魂夜 ----------
d = LR['23017']['desc']; assert '当装备者为我方目标提供治疗时，使该目标的攻击力提高#3[f1]%，该效果最多叠加#4[i]层，持续#5[i]回合' in d, d
assert [r4(x) for x in col(23017, 2)] == [2.4, 2.8, 3.2, 3.6, 4] and col(23017, 3) == [5] * 5 and col(23017, 4) == [2] * 5
q = [x for x in L[23017]['eff'] if x['y'] == 'dbuf']; assert len(q) == 1; q = q[0]
assert q['t'] == 'hgive' and q['tg'] == 'evt' and q['m'] == 'atkP' and q['st'] == 5 and q['d'] == 2 and 'aw' not in q
OLD17 = q['n']; N17 = '光锥：为我方目标提供治疗时（含自己、持续治疗）被治疗的目标攻击力提高，最多 5 层，持续 2 回合'
q['t'] = 'aHeal'; q['aw'] = 'all'; q['hme'] = 1; q['n'] = N17

# ---------- 3. 命运从未公平 ----------
d = LR['23023']['desc']; assert '当装备者为我方目标提供护盾时，使装备者的暴击伤害提高#2[i]%，持续#3[i]回合' in d, d
assert [r4(x) for x in col(23023, 1)] == [40, 46, 52, 58, 64] and col(23023, 2) == [2] * 5
q = [x for x in L[23023]['eff'] if x.get('m') == 'cd']; assert len(q) == 1; q = q[0]
assert q['t'] == 'shield' and q['tg'] == 'self' and q['d'] == 2
OLD23 = q['n']; N23 = '光锥：为我方目标提供护盾时（含给自己）暴击伤害提高，持续 2 回合'
q['t'] = 'aGive'; q['aw'] = 'self'; q['gsh'] = 1; q['n'] = N23

# ---------- 4. 孤独的疗愈 ----------
d = LR['24003']['desc']; assert '陷入装备者施加的持续伤害效果的敌方目标被消灭时，装备者恢复#4[f1]点能量' in d, d
assert col(24003, 3) == [4, 4.5, 5, 5.5, 6]
q = [x for x in L[24003]['eff'] if x['y'] == 'energy']; assert len(q) == 1; q = q[0]
assert q['t'] == 'kill' and q.get('ew') == 'any' and q.get('off') == 1 and q['v'] == [4, 4.5, 5, 5.5, 6] and 'kd' not in q
del q['off']; q['kd'] = 'own'
N03 = '光锥：陷入装备者施加的持续伤害的敌方目标被消灭时恢复能量（开了“我方伤害扣敌人生命值”时自动触发）'
q['n'] = N03

# ---------- 5. 桑博 E1 / E2 在 6 魂时失效 ----------
# 风化的写法（tv 66）：基础效果带 xe 6（6 魂起不生效），星魂 6 里放同 bk 的 6 魂版本（每层 72.2%）。
# 但 E1（战技额外 1 层）和 E2（风化敌人被消灭时全体叠 1 层）也带了 xe 6，6 魂里却没有替换的版本：6 魂桑博的 E1 / E2 整条失效。
# 去掉这两条的 xe，加 v6 72.2（6 魂时这两条挂的风化倍率和 6 魂版本一致；v6 是 tv 194 起真正写到卡片上的字段）。
C = {c['id']: c for c in F.DB['chars']}[1108]
assert F.RK['110801']['desc'] == '施放战技时，对敌方随机单体额外造成1次伤害。' and F.RK['110802']['desc'].startswith('风化状态下的敌方目标被消灭时，使敌方全体有100%的基础概率叠加1层等同于天赋的风化状态')
assert F.RK['110806']['desc'] == '天赋施加的风化状态的伤害倍率提高15%。'
e6 = [e for r in C['eid'] if r['r'] == 6 for e in r['eff'] if e['y'] == 'dot']; assert len(e6) == 3 and all(e['v'] == 72.2 and 'xe' not in e for e in e6)
n5 = 0
for r in C['eid']:
    if r['r'] in (1, 2):
        for e in r['eff']:
            if e['y'] == 'dot' and e.get('bk') == 'fh':
                assert e.get('xe') == 6 and 'v6' not in e, e
                del e['xe']; e['v6'] = 72.2; n5 += 1
assert n5 == 2

# ---------- 引擎 ----------
F.rep('      if (x.mxe) e.minMaxE = x.mxe;   //',
      '      if (x.gsh) e.gvSh = 1;   // “我方提供治疗或护盾时”只算提供护盾（命运从未公平，tv 195）\n      if (x.mxe) e.minMaxE = x.mxe;   //')
F.rep('      if (tgs.some(Boolean)) { hgDepth++; try { teamFire("aGive", H); }',
      '      if (tgs.some(Boolean)) { hgDepth++; try { teamFire("aGive", H, e => !e.gvSh); }')   # 治疗：gvSh 的效果不算（tv 195）
F.rep('    let killK = null;   //', '    let killEn = null;   // 正在被消灭的敌人（killDot 看它身上的持续伤害，tv 195）\n    let killK = null;   //')
F.rep('          if (kind === "kill" && e.killDot && !(tg && (tg.dots || []).some(d => !d.gone && dkIs(d.k, e.killDot)))) continue;',
      '          if (kind === "kill" && e.killDot && !(killEn && (killEn.dots || []).some(d => !d.gone && (e.killDot === "own" ? (z => !!z && (ownerOf(z) || z) === (ownerOf(u) || u))(byId[d.src]) : dkIs(d.k, e.killDot))))) continue;   // 看被消灭的敌人（以前看的是击杀者，从来不成立，tv 195）；own = 持有者施加的任意持续伤害（孤独的疗愈）')
F.rep('      if (killer && killer.kind === "ally") fireEv("kill", killer);',
      '      if (killer && killer.kind === "ally") { const k0 = killEn; killEn = en; try { fireEv("kill", killer); } finally { killEn = k0; } }')

log = """<li><b>2026-11-30（差异清单第 69 批）：tv 195（tools/fix195.py）</b>。按官方光锥原文和 5 档参数（Mar-7th StarRailRes light_cone_ranks）：① <b>比阳光更明亮的</b>“施放普攻时获得 1 层【龙吟】，持续 2 回合，每层攻击力提高 18%～30%、<b>能量恢复效率提高 6%～10%</b>，最多 2 层”：以前只有攻击力，充能效率只写在说明里，现在加上（和攻击力同时机、同持续、同叠层）。② <b>惊魂夜</b>“为我方目标提供治疗时，使<b>该目标</b>的攻击力提高 2.4%～4%，最多 5 层，持续 2 回合”：以前加到了装备者自己身上、只治疗自己时不触发、群体治疗只叠 1 层；现在每个被治疗的目标各叠 1 层（只算装备者和自己忆灵的治疗，含持续治疗）。③ <b>命运从未公平</b>“<b>为我方目标提供护盾时</b>，装备者暴击伤害提高 40%～64%，持续 2 回合”：以前是装备者自己受到护盾时，现在按装备者提供护盾（含给自己）。④ <b>孤独的疗愈</b>“陷入装备者施加的持续伤害效果的敌方目标被消灭时，装备者恢复 4～6 点能量”：以前默认关、不看持续伤害，现在按被消灭的敌人身上有没有装备者的持续伤害自动判断、默认开（要开“我方伤害扣敌人生命值”才会有敌人被消灭）。⑤ <b>桑博</b> 6 魂时 E1（战技额外 1 层风化）和 E2（风化状态的敌人被消灭时全体叠 1 层）以前整条失效（写 6 魂替换版本时一起被关掉了），现在 6 魂也生效，挂的风化按 6 魂倍率。⑥ <b>修正</b>：“消灭敌人时”的效果里“只算身上有某种持续伤害的敌人”（卡芙卡行迹掠夺、桑博 E2）以前检查的是击杀者身上的持续伤害，所以一次都不会触发，现在看被消灭的敌人；手动“消灭敌人”事件没有具体敌人，这两条不触发。<b>对已有配置</b>：装了比阳光更明亮的的角色每次普攻后充能效率 +6%～20%，能量更快、开大可能提前；开了“我方伤害扣敌人生命值”的卡芙卡 / 桑博 / 孤独的疗愈装备者在敌人被消灭时多回能（桑博 E2 多叠风化）；6 魂桑博战技多 1 层风化；惊魂夜、命运从未公平只影响伤害显示。老存档自动迁移：惊魂夜 / 命运从未公平旧条目关着的新条目也关着。</li>"""
record = """2026-11-30（差异清单第 69 批）：tv 195（tools/fix195.py）。光锥 23015 加充能效率 erbuff；23017 hgive → aHeal aw all hme；23023 shield → aGive aw self gsh；24003 kd own 默认开；桑博 E1 / E2 去 xe 加 v6 72.2；引擎 killDot 看被消灭的敌人（killEn）。"""
F.finish('差异清单第 69 批（比阳光更明亮的充能效率、惊魂夜 / 命运从未公平触发、孤独的疗愈、killDot 修正）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
body = ('const LCS = [23015, 23017, 23023, 24003]; '
        'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && (LCS.includes(+u.lc) || (tplOf(u) || {}).id === 1108))) continue; '
        'const ef = u.effects || [], was = n => ef.find(e => e.eq === "lc" && e.note === n); '
        f'const o17 = was({J(OLD17)}), o23 = was({J(OLD23)}); '
        'applyEquip(u); '
        f'if (o17 && o17.off) for (const e of u.effects) if (e.eq === "lc" && e.note === {J(N17)}) e.off = true; '
        f'if (o23 && o23.off) for (const e of u.effects) if (e.eq === "lc" && e.note === {J(N23)}) e.off = true; '
        '} ')
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); {body}}} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
