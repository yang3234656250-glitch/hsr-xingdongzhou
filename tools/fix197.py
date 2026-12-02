"""tv 197（2026-12-02）：差异清单第 71 批（光锥 只需等待 / 雨一直下 / 假日浴场大冒险 / 但战斗还未结束）
官方原文和参数：Mar-7th StarRailRes index_new/cn/light_cone_ranks.json（参数 params[叠影-1]）。

1. 只需等待 23006【游丝】“当装备者击中敌方目标时，如果该目标不处于【游丝】状态，则有100%的基础概率使其陷入【游丝】状态”：
   页面 dot tg efirst（只给主目标）→ tg ehit（这次攻击击中的每个敌人，m new = 已有的不刷新）。只影响持续伤害显示 / 扣血。
2. 雨一直下 23007【以太编码】“装备者施放普攻、战技、终结技后，有#2[i]%的基础概率对随机1个未持有【以太编码】的受击目标施加”：
   页面 t atk aw self tg ehit（所有受击目标都挂、追加攻击也挂）→ 加 aa（普攻 / 强普 / 战技 / 终结技）+ 新字段 oneNew（DB h1）：
   只给受击敌人里第 1 个还没有这组增益（装备者给的同一组）的（随机 → 按敌人卡顺序第一个，第一类规则）；都有了就不给。只影响伤害。
3. 假日浴场大冒险 21061“受到的伤害提高#3[i]%，持续#4[i]回合。同类效果无法叠加”：易伤加 gk（键不带施放者，两人都装时不叠）；
   bk lc2 → hol（gk 的键是 "g:" + bk，lc2 会和别的 gk 光锥撞名）。只影响伤害。
4. 但战斗还未结束 23003“在对我方目标施放终结技时恢复1个战技点。该效果每施放2次终结技可触发1次”：
   页面 sp t ult 默认关 → 默认开 + upk（终结技有我方目标，同 机心戏梦的钟表匠 4 件）+ once + oe 2（第 1、3、5… 次终结技）。
   引擎修正 uPk：不再把光锥 / 遗器自己的效果算成“终结技有我方目标”（以前钟表匠 4 件那条 tg team 让任何装备者都满足），
   ehit / wken（敌方）也不算我方目标，或触发（or）是 ult 的也算。
   “下一个行动的我方其他目标伤害提高”没改（引擎没有“下一个行动的单位”这种目标，仍给所有队友，存疑）。
老存档：装了这 4 把光锥的卡片 applyEquip；1～3 旧条目关着的新条目也关着；4 的旧条目以前默认关（目标判断不了），新条目一律开。
用法：python3 tools/fix197.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 197
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
L = {l['id']: l for l in F.DB['lcs']}
col = lambda lid, k: [p[k] for p in LR[str(lid)]['params']]
r4 = lambda v: round(v * 100, 4)
CARRY = []   # (旧说明, 新说明)：旧条目关着的新条目也关着
AA = ['basic', 'ebasic', 'skill', 'fskill', 'ult']

# ---------- 1. 只需等待 ----------
d = LR['23006']['desc']
assert '当装备者击中敌方目标时，如果该目标不处于【游丝】状态，则有100%的基础概率使其陷入【游丝】状态' in d and '持续#5[i]回合' in d, d
assert [r4(x) for x in col(23006, 0)] == [60, 70, 80, 90, 100] and col(23006, 4) == [1] * 5
q = [x for x in L[23006]['eff'] if x['y'] == 'dot']; assert len(q) == 1; q = q[0]
assert q['tg'] == 'efirst' and q['m'] == 'new' and q['t'] == 'atk' and q['aw'] == 'self' and q['d'] == 1 and q['dk'] == '游丝'
o = q['n']; q['tg'] = 'ehit'
q['n'] = '光锥【游丝】：击中不处于【游丝】的敌方目标时使其陷入【游丝】（视为触电），回合开始时受到装备者攻击力 60% 的雷属性持续伤害，持续 1 回合（这次攻击击中的每个敌人）'
CARRY.append((o, q['n']))

# ---------- 2. 雨一直下 ----------
d = LR['23007']['desc']
assert '装备者施放普攻、战技、终结技后，有#2[i]%的基础概率对随机1个未持有【以太编码】的受击目标施加【以太编码】。持有【以太编码】的目标受到的伤害提高#3[i]%，持续1回合' in d, d
assert [r4(x) for x in col(23007, 2)] == [12, 14, 16, 18, 20]
q = [x for x in L[23007]['eff'] if x.get('m') == 'vuln']; assert len(q) == 1; q = q[0]
assert q['t'] == 'atk' and q['aw'] == 'self' and q['tg'] == 'ehit' and q['d'] == 1 and 'aa' not in q and 'h1' not in q
o = q['n']; q['aa'] = AA; q['h1'] = 1
q['n'] = '光锥【以太编码】：施放普攻 / 战技 / 终结技后给 1 个未持有【以太编码】的受击目标，受到的伤害提高，持续 1 回合（随机 → 按敌人卡顺序第一个）'
CARRY.append((o, q['n']))

# ---------- 3. 假日浴场大冒险 ----------
d = LR['21061']['desc']
assert '装备者攻击后，有#2[i]%基础概率使受到攻击的目标陷入易伤状态，受到的伤害提高#3[i]%，持续#4[i]回合。同类效果无法叠加' in d, d
assert [r4(x) for x in col(21061, 2)] == [10, 11.5, 13, 14.5, 16] and col(21061, 3) == [2] * 5
q = [x for x in L[21061]['eff'] if x.get('m') == 'vuln']; assert len(q) == 1; q = q[0]
assert q['bk'] == 'lc2' and 'gk' not in q and q['tg'] == 'ehit' and q['d'] == 2
o = q['n']; q['gk'] = 1; q['bk'] = 'hol'
q['n'] = '光锥：攻击后受到攻击的目标受到的伤害提高，持续 2 回合（同类效果无法叠加）'
CARRY.append((o, q['n']))
# gk 键 = "g:" + bk + ":d" + 属性：不能和别的 gk 效果撞
seen = {}
def walk(nm, effs):
    for e in effs or []:
        if e.get('gk'):
            k = (e.get('bk'), e.get('m')); assert k not in seen or seen[k] == nm, (k, nm, seen.get(k)); seen[k] = nm
for c in F.DB['chars']:
    walk(c['name'], c['eff'])
    for r in c.get('eid') or []: walk(c['name'], r.get('eff'))
for l in F.DB['lcs']: walk(l['name'], l['eff'])
for r in F.DB['relics']:
    for k in ('p2', 'p4'): walk(r['name'], (r.get(k) or {}).get('eff'))

# ---------- 4. 但战斗还未结束 ----------
d = LR['23003']['desc']
assert '并在对我方目标施放终结技时恢复1个战技点。该效果每施放2次终结技可触发1次' in d, d
q = [x for x in L[23003]['eff'] if x['y'] == 'sp']; assert len(q) == 1; q = q[0]
assert q['t'] == 'ult' and q.get('off') == 1 and q['v'] == 1 and 'upk' not in q
del q['off']; q['upk'] = 1; q['once'] = 1; q['oe'] = 2
q['n'] = '继承人：对我方目标施放终结技时 +1 战技点，每施放 2 次终结技可触发 1 次（第 1、3、5… 次；终结技有我方目标的效果才算）'
R118 = [r for r in F.DB['relics'] if r['id'] == 118][0]
assert any(e.get('upk') and e['tg'] == 'team' and e['t'] == 'ult' for e in R118['p4']['eff'])

# ---------- 引擎 ----------
F.rep('      if (eff.uPk && !H.effects.some(e => !e.off && e.trigger === "ult" && !["self", "enemies", "efirst", "eadj", "evt"].includes(String(e.target)))) return false;',
      '      if (eff.uPk && !H.effects.some(e => !e.off && !e.eq && (e.trigger === "ult" || e.or === "ult") && !["self", "enemies", "efirst", "eadj", "ehit", "wken", "evt"].includes(String(e.target)))) return false;   // 终结技有我方目标（不算光锥 / 遗器自己的效果，tv 197）')
F.rep('      if (x.stp) e.selfTpl = x.stp;   //',
      '      if (x.h1) e.oneNew = 1;   // 敌方增益只给 1 个还没有这组的受击敌人（雨一直下【以太编码】，tv 197）\n      if (x.stp) e.selfTpl = x.stp;   //')
a = 'const bk = eff.bk ? String(eff.bk) : "", key = (eff.gk ? "g" : src ? src.id : "ev") + ":" + (bk ? bk + (bk.startsWith("st:") ? "#d" + eff.mode : ":d" + eff.mode) : "d:" + eff.id);   // gk：同类效果无法叠加（键不带施放者，tv 167）\n'
F.rep(a, a + '      if (eff.oneNew && onEnemy && !teamT) { const f0 = tgs.find(z => !(z.buffs || []).some(b => b.key === key)); if (!f0) return; tgs = [f0]; }   // 只给第 1 个还没有这组增益的敌人（随机 → 按敌人卡顺序，tv 197）\n')
F.rep('    if (e.selfTpl) h.push(`持有者是${tplNames(e.selfTpl)}时才生效`);',
      '    if (e.selfTpl) h.push(`持有者是${tplNames(e.selfTpl)}时才生效`);\n    if (e.oneNew) h.push("只给 1 个还没有这组增益的敌人");')

log = """<li><b>2026-12-02（差异清单第 71 批）：tv 197（tools/fix197.py）</b>。按官方光锥原文和 5 档参数（Mar-7th StarRailRes light_cone_ranks）：① <b>只需等待</b>“击中敌方目标时，如果该目标不处于【游丝】状态，使其陷入【游丝】”：以前只给主目标，现在给这次攻击击中的每个敌人（已有的不刷新）。② <b>雨一直下</b>“装备者<b>施放普攻、战技、终结技后</b>……对<b>随机 1 个未持有</b>【以太编码】的受击目标施加”：以前每次攻击（含追加攻击）给所有受击目标都挂，现在只在普攻 / 强普 / 战技 / 终结技后、只给 1 个还没有的受击敌人（随机按第一类规则固定成敌人卡顺序第一个；都有了就不给）。新字段 oneNew。③ <b>假日浴场大冒险</b>易伤“<b>同类效果无法叠加</b>”：两人都装时不再叠成两份。④ <b>但战斗还未结束</b>“<b>对我方目标施放终结技时</b>恢复 1 个战技点，<b>每施放 2 次终结技可触发 1 次</b>”：以前默认关、开了每次终结技都给；现在默认开，终结技有我方目标（和机心戏梦的钟表匠 4 件同一判断）时第 1、3、5… 次终结技 +1 战技点。顺带修正这个判断：以前把光锥 / 遗器自己的效果也算进去（钟表匠 4 件那条“我方全体”让任何装备者都满足），敌方的“受击目标”也被当成我方目标（瓦尔特、卡芙卡、佩拉等终结技），现在都不算。“施放战技后下一个行动的我方其他目标伤害提高”没改（仍给所有队友，存疑）。<b>对已有配置</b>：装了但战斗还未结束、且终结技对我方施放的角色（布洛妮娅、停云等）每 2 次终结技多 1 个战技点，会影响战技点（以前默认关，现在一律开）；其余三把只影响伤害显示 / 持续伤害；钟表匠 4 件只影响伤害显示（终结技只打敌人的装备者不再给全队击破特攻）。老存档自动迁移：前三把旧条目关着的新条目也关着。</li>"""
record = """2026-12-02（差异清单第 71 批）：tv 197（tools/fix197.py）。光锥 23006 游丝 efirst → ehit；23007 以太编码 aa + 新字段 h1（oneNew）；21061 易伤 gk、bk hol；23003 sp 默认开 + upk + once oe 2；引擎 uPk 不算 eq 效果、ehit / wken 不算我方目标、认 or。"""
F.finish('差异清单第 71 批（只需等待 ehit、雨一直下 1 个目标、假日浴场 gk、但战斗还未结束 upk）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
body = ('const LCS = [23006, 23007, 21061, 23003], CARRY = ' + J(CARRY) + '; '
        'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && LCS.includes(+u.lc))) continue; '
        'const ef = u.effects || [], off = CARRY.filter(([o]) => ef.some(e => e.eq === "lc" && e.note === o && e.off)).map(([, n]) => n); '
        'applyEquip(u); '
        'for (const e of u.effects) if (e.eq === "lc" && off.includes(e.note)) e.off = true; '
        '} ')
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); {body}}} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
