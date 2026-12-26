"""tv 365（差异清单第 227 批）。python3 -B tools/fix365.py index.html <官方 json 目录>
万敌 E4 受击回复改受到攻击后、E2 / E4 增益跟着【血仇】走、秘技嘲讽；流萤天赋开局能量补到 50%。"""
import sys, json
from fixlib import Fix

F = Fix(sys.argv[1], 365, sys.argv[2])
TV = 365
KEEP = {}   # 星魂效果：cid -> {旧说明: 新说明}，旧开关带到新条目上

# ---------- 万敌 E4：受到敌方攻击后回复 ----------
F.has('r:140404', '【血仇】状态期间暴击伤害提高#，且受到来自敌方目标的攻击后回复等同于自身#生命上限的生命值')
F.has('r:140402', '【血仇】状态期间，万敌造成的伤害无视敌方目标#的防御力')
e4h = F.eff(1404, 'E4 号角惊觉缄默的狂狮', r=4)
assert e4h['t'] == 'hit' and e4h['y'] == 'heal'
o = e4h['n']; e4h['t'] = 'hit2'
e4h['n'] = 'E4 号角惊觉缄默的狂狮：【血仇】期间受到敌人攻击后（伤害结算后）回复自身 10% 生命上限'
KEEP.setdefault(1404, {})[o] = e4h['n']

# ---------- 万敌 E2 / E4：【血仇】状态期间的增益跟着状态 ----------
for r, frag, bk, new in [
    (2, 'E2：【血仇】期间无视敌方 15% 防御力', 'e2', 'E2：【血仇】期间无视敌方 15% 防御力（血仇中的回合开始时挂上，退出【血仇】时移除）'),
    (4, 'E4：【血仇】期间暴击伤害 +30%', 'e4', 'E4：【血仇】期间暴击伤害 +30%（血仇中的回合开始时挂上，退出【血仇】时移除）')]:
    e = F.eff(1404, frag, r=r)
    assert e['y'] == 'dbuf' and e['bk'] == bk and e['d'] == 0 and e['ns'] == '血仇'
    o = e['n']; e['bk'] = 'st:血仇'; e['n'] = new
    KEEP[1404][o] = new

# ---------- 万敌秘技：嘲讽 1 回合 ----------
F.has('140407', '并使目标陷入嘲讽状态，持续#回合。自身积攒#点天赋充能')
assert F.prm('140407', 1)[3] == 1 and F.prm('140407', 1)[4] == 50
c = F.C[1404]
i = c['eff'].index(F.eff(1404, '秘技折戟臣服的监牢：进入战斗后对敌方全体造成'))
tz = {'y': 'state', 't': 'start', 'tg': 'enemies', 'sn': '嘲讽', 'v': 1, 'd': 1, 'off': 1,
      'n': '秘技折戟臣服的监牢：进入战斗后使敌方全体陷入嘲讽，持续 1 回合（用了秘技再启用；被嘲讽的敌人单体攻击打万敌）'}
c['eff'].insert(i + 1, tz)
F.touch(1404)
F.FIX['1404']['add'].append(tz['n'])

# ---------- 流萤【强化版】天赋：战斗开始时能量不足 50% 补到 50% ----------
F.has('1131004', '战斗开始时若能量不足#则使其恢复至#')
assert F.prm('1131004', 10)[1] == 0.5
c = F.C[1310]
i = c['eff'].index(F.eff(1310, '【强化版】天赋：生命值越低受到的伤害越低'))
at = {'y': 'energy', 't': 'start', 'tg': 'self', 'm': 'atl', 'v': 50,
      'n': '【强化版】天赋：战斗开始时若能量不足 50% 则恢复至 50%'}
c['eff'].insert(i + 1, at)
F.touch(1310)
F.FIX['1310']['add'].append(at['n'])

F.finish('第 227 批，万敌 E2 / E4 / 秘技、流萤天赋',
 '<li><b>2026-12-26 · tv 365</b>（差异清单第 227 批，tools/fix365.py）按官方原文：① 万敌 E4“【血仇】状态期间……<b>受到来自敌方目标的攻击后</b>回复等同于自身10%生命上限的生命值”改成受到攻击后（伤害结算后，hit2；开了敌人伤害时以前先回复再扣血）；② 万敌 E2 无视防御 15%、E4 暴击伤害 30% 原文都是“【血仇】状态期间”，改成跟着【血仇】（bk st:血仇），受到致命攻击退出【血仇】时一起移除（只影响伤害显示）；③ 万敌秘技“对敌方全体造成……伤害，并使目标陷入嘲讽状态，持续1回合”补上嘲讽（默认关，用了秘技再开，和秘技伤害、50 充能两条一起）；④ 流萤【强化版】天赋“战斗开始时若能量不足50%则使其恢复至50%”补上（卡片开局能量改低时才有影响）。旧配置：这几条星魂效果原来的开关保留，新加的两条按模板默认（秘技嘲讽关、流萤天赋开）。没开敌人伤害、没开秘技的配置行动轴不变。</li>',
 '2026-12-26 tv 365（tools/fix365.py）万敌 E2 / E4 / 秘技、流萤天赋。')

# 星魂效果改了说明：迁移时把旧开关带到新条目上（写法同 fix346）
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
K = json.dumps({str(k): {o: [n] for o, n in v.items()} for k, v in KEEP.items()}, ensure_ascii=False)
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ const K = {K}, ST = new Map(); '
    'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const T = tplOf(u), M = T && K[String(T.id)]; if (!M) continue; const st = {}; for (const e of u.effects || []) if (e.eq && M[e.note]) st[e.note] = !!e.off; ST.set(u, [M, st]); } '
    f'fixTpl(s, TPLFIX{TV}); '
    'for (const [u, [M, st]] of ST) { if (!Object.keys(st).length) continue; applyEquip(u); for (const [n, off] of Object.entries(st)) for (const m of M[n]) { const z = u.effects.find(e => e.eq && e.note === m); if (!z) continue; if (off) z.off = true; else delete z.off; } } '
    '} finally { S = keep; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
