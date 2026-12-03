"""tv 198（2026-12-03）：差异清单第 72 批
官方原文和参数：Mar-7th StarRailRes index_new/cn/light_cone_ranks.json、character_skill_trees.json。

1. tv 196 引入的回归：DB 缩写 stp 被用了两次——dbEffects 里 `if (x.stp) e.stp = x.stp`（属性按每 N 点分档，tv 165 起）之外，
   tv 196 又加了 `if (x.stp) e.selfTpl = x.stp`（飞向粉色的明天“开拓者•记忆装备时”）。结果所有按每 N 点分档的效果都带上
   selfTpl = 10 / 100 / 200，applyIn 判断“持有者模板 id 在 [100] 里”永远不成立，整条不生效：阮•梅落烛照水燃、砂金杠杆、
   刻律德菈来者、火花甜蜜！笑点签售会、开拓者•欢愉快哉快哉、光锥于夜色中三条。
   改：selfTpl 的 DB 缩写换成 stpl（飞向粉色的明天两条改写法），stp 只表示分档。
   迁移：所有卡片上 selfTpl 和 stp 相同的效果——是数组（飞向粉色的明天）就删 stp，是数字就删 selfTpl。
2. 刻律德菈行迹来者 1412101“攻击力大于#1(2000)时，每超过#2(100)点攻击力可使自身暴击伤害提高#3(18)%，最多提高#4(360)%”：
   dbAmt = 属性（按 stp 取整）× v / 100 + flat，v 应写 18（原来 0.18，4000 攻击力算出 7.2 − 360 < 0 → 恒为 0）。迁移把卡片上 v 0.18 改 18。
3. 织造命运之线 21039“装备者每有#2(100)点防御力，造成的伤害提高#3%”：加 stp 100（按整 100 点分档，原来按防御力连续算）。只影响伤害。
4. 在火的远处 21038 爆燃“……立即回复 15% 生命上限，同时使装备者造成的伤害提高#2%，持续 2 回合。该效果每 3 回合只能触发 1 次”：
   伤害提高原来默认关、没有冷却判断（开了以后冷却期间每次都刷新）；现在和回复同样的条件（hpLoss 自己、单次 ≥25%、没有【爆燃冷却】），
   默认开，并排到挂冷却之前（顺序：回复 → 伤害提高 → 挂冷却）。只影响伤害。
5. 银河沦陷日 21040“装备者施放攻击后，若有不少于 2 个被攻击的敌方目标具有对应属性弱点，暴击伤害提高#2%”：
   原来按场上所有敌人数；新字段 ewh（字段 eWh）= ewl / ewn 只数这次攻击击中的敌人（hitEns()，按 atkCtx 和削韧表 [主, 全体, 相邻]）。只影响伤害。
老存档：装了 21038 / 21039 / 21040 / 22006 的卡片 applyEquip（21039 / 21040 旧条目关着的新条目也关着；21038 伤害提高旧条目默认关，新条目一律开）。
用法：python3 tools/fix198.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 198
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
L = {l['id']: l for l in F.DB['lcs']}
col = lambda lid, k: [p[k] for p in LR[str(lid)]['params']]
r4 = lambda v: round(v * 100, 4)
CARRY = []

# ---------- 1. stp / selfTpl 撞名 ----------
n = 0
for e in L[22006]['eff']:
    assert e.get('stp') == [8007, 8008] and 'stpl' not in e
    del e['stp']; e['stpl'] = [8007, 8008]; n += 1
assert n == 2
def walk(effs):
    for e in effs or []: assert not isinstance(e.get('stp'), list), e
for c in F.DB['chars']:
    walk(c['eff'])
    for r in c.get('eid') or []: walk(r.get('eff'))
for l in F.DB['lcs']: walk(l['eff'])
for r in F.DB['relics']:
    for k in ('p2', 'p4'): walk((r.get(k) or {}).get('eff'))
F.rep('      if (x.stp) e.selfTpl = x.stp;   // 效果持有者（召唤物按主人）是这几个模板时才生效（飞向粉色的明天：开拓者•记忆装备时，tv 196）',
      '      if (x.stpl) e.selfTpl = x.stpl;   // 效果持有者（召唤物按主人）是这几个模板时才生效（飞向粉色的明天：开拓者•记忆装备时，tv 196；DB 缩写 tv 198 起 stpl，stp 是“按每 N 点分档”）')

# ---------- 2. 刻律德菈 来者 ----------
F.hast(1412, '来者', '刻律德菈的攻击力大于#1[i]时，每超过#2[i]点攻击力可使自身暴击伤害提高#3[i]%，最多提高#4[i]%')
tr = [v for k, v in F.TR.items() if k.startswith('1412') and v.get('name') == '来者'][0]
assert tr['params'] == [[2000, 100, 0.18, 3.6]], tr['params']
q = F.eff(1412, '行迹来者')
assert q['v'] == 0.18 and q['hf'] == -360 and q['cap'] == 360 and q['stp'] == 100 and q['ss'] == 'atk'
q['v'] = 18
NOTE_LZ = q['n']

# ---------- 3. 织造命运之线 ----------
d = LR['21039']['desc']
assert '装备者每有#2[i]点防御力，使装备者造成的伤害提高#3[f1]%，最多使造成的伤害提高#4[i]%' in d, d
assert col(21039, 1) == [100] * 5 and [r4(x) for x in col(21039, 2)] == [0.8, 0.9, 1.0, 1.1, 1.2] and [r4(x) for x in col(21039, 3)] == [32, 36, 40, 44, 48]
q = [x for x in L[21039]['eff'] if x['y'] == 'dbuf']; assert len(q) == 1; q = q[0]
assert q['ss'] == 'def' and 'stp' not in q and q['v'] == [0.8, 0.9, 1.0, 1.1, 1.2]
o = q['n']; q['stp'] = 100
q['n'] = '光锥：每 100 点防御力伤害提高（按卡片面板防御力，按整 100 点分档）'
CARRY.append((o, q['n']))

# ---------- 4. 在火的远处 ----------
d = LR['21038']['desc']
assert '则立即回复等同于装备者生命上限#3[i]%的生命值，同时使装备者造成的伤害提高#2[i]%，持续#4[i]回合。该效果每#5[i]回合只能触发1次' in d, d
assert [r4(x) for x in col(21038, 1)] == [25, 31.25, 37.5, 43.75, 50] and col(21038, 3) == [2] * 5 and col(21038, 4) == [3] * 5
E = L[21038]['eff']
assert [x['y'] for x in E] == ['heal', 'state', 'dbuf'], [x['y'] for x in E]
hl, st, db = E
assert hl['age'] == 25 and hl['ns'] == '!爆燃冷却' and st['sn'] == '爆燃冷却' and db.get('off') == 1 and 'age' not in db and 'ns' not in db
del db['off']; db['age'] = 25; db['ns'] = '!爆燃冷却'
db['n'] = '爆燃：同时伤害提高，持续 2 回合（和回复同一条件，每 3 回合 1 次）'
L[21038]['eff'] = [hl, db, st]

# ---------- 5. 银河沦陷日 ----------
d = LR['21040']['desc']
assert '装备者施放攻击后，若有不少于2个被攻击的敌方目标具有对应属性弱点，装备者的暴击伤害提高#2[i]%，持续#3[i]回合' in d, d
q = [x for x in L[21040]['eff'] if x['y'] == 'dbuf']; assert len(q) == 1; q = q[0]
assert q['ewl'] == 'self' and q['ewn'] == 2 and q['t'] == 'atk' and 'ewh' not in q
o = q['n']; q['ewh'] = 1
q['n'] = '光锥：施放攻击后，若这次被攻击的敌人里至少 2 个具有装备者属性的弱点，暴击伤害提高，持续 2 回合'
CARRY.append((o, q['n']))
F.rep('if (x.ewl) e.eWl = x.ewl; if (x.ewn) e.eWn = x.ewn;',
      'if (x.ewl) e.eWl = x.ewl; if (x.ewn) e.eWn = x.ewn; if (x.ewh) e.eWh = 1;')
F.rep('        if (num(eff.eWn) > 1 ? ens.filter(ok).length < num(eff.eWn) : !ok(en)) return false; }',
      '        if (num(eff.eWn) > 1 ? (eff.eWh ? hitEns() : ens).filter(ok).length < num(eff.eWn) : !ok(en)) return false; }   // eWh：只数这次攻击击中的敌人（银河沦陷日，tv 198）')
F.rep('    if (e.eWl) h.push(`${num(e.eWn) > 1 ? `至少 ${e.eWn} 个敌人` : "主目标"}',
      '    if (e.eWl) h.push(`${num(e.eWn) > 1 ? `${e.eWh ? "这次击中的敌人里" : ""}至少 ${e.eWn} 个敌人` : "主目标"}')

log = """<li><b>2026-12-03（差异清单第 72 批）：tv 198（tools/fix198.py）</b>。① <b>修 tv 196 的回归</b>：tv 196 给飞向粉色的明天加“持有者是开拓者•记忆时才生效”时，用了和“属性按每 N 点分档”相同的模板缩写，结果所有按每 N 点分档的效果都被当成“持有者是 id 10 / 100 / 200 的角色时才生效”，<b>整条不生效</b>：阮•梅落烛照水燃、砂金杠杆、刻律德菈来者、火花甜蜜！笑点签售会、开拓者•欢愉快哉快哉、光锥于夜色中（tv 196 之后套模板 / 换光锥的卡片才受影响）。现在两者分开，已有卡片自动去掉错加的条件。② <b>刻律德菈行迹来者</b>（官方 1412101“攻击力大于 2000 时，每超过 100 点攻击力暴击伤害提高 18%，最多 360%”）：数值写错（每点 0.18 写成了比例，任何攻击力都算出 0），改成每 100 点 +18%。③ <b>织造命运之线</b>“每有 100 点防御力伤害提高 0.8%～1.2%”：按整 100 点分档（以前按防御力连续算）。④ <b>在火的远处</b>【爆燃】“回复 15% 生命上限，<b>同时</b>伤害提高 25%～50%，持续 2 回合，每 3 回合只能触发 1 次”：伤害提高以前默认关、没有冷却判断，现在和回复同一条件自动生效（单次损失 / 消耗 ≥25% 生命上限、不在冷却中）。⑤ <b>银河沦陷日</b>“若有不少于 2 个<b>被攻击的</b>敌方目标具有对应属性弱点”：以前按场上所有敌人数，现在只数这次攻击击中的敌人（按削韧表判断击中谁；单体攻击不会满足）。新字段 ewh。<b>对已有配置</b>：行动顺序、能量、战技点都不变（这几条只影响伤害显示）；①②让阮•梅、砂金、刻律德菈、火花、开拓者•欢愉、于夜色中的伤害 / 欢愉度回到应有的值（刻律德菈攻击力超过 2000 时暴伤明显变高）。老存档自动迁移：织造命运之线 / 银河沦陷日旧条目关着的新条目也关着；在火的远处伤害提高以前默认关，现在一律开。</li>"""
record = """2026-12-03（差异清单第 72 批）：tv 198（tools/fix198.py）。DB 缩写 selfTpl 改 stpl（修 tv 196 与 stp 撞名）；1412 来者 v 18；光锥 21039 stp 100、21038 伤害提高 age 25 + !爆燃冷却 默认开、21040 ewh（新字段 eWh）。"""
F.finish('差异清单第 72 批（stp / selfTpl 撞名、来者 v、织造命运之线分档、在火的远处、银河沦陷日）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
body = ('for (const u of s.units) for (const e of u.effects || []) { '
        'if (e.selfTpl != null && e.stp != null && JSON.stringify(e.selfTpl) === JSON.stringify(e.stp)) { if (Array.isArray(e.selfTpl)) delete e.stp; else delete e.selfTpl; } '
        'if (e.note === ' + J(NOTE_LZ) + ' && e.value === 0.18) e.value = 18; } '
        'const LCS = [21038, 21039, 21040, 22006], CARRY = ' + J(CARRY) + '; '
        'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && LCS.includes(+u.lc))) continue; '
        'const ef = u.effects || [], off = CARRY.filter(([o]) => ef.some(e => e.eq === "lc" && e.note === o && e.off)).map(([, n]) => n); '
        'applyEquip(u); '
        'for (const e of u.effects) if (e.eq === "lc" && off.includes(e.note)) e.off = true; '
        '} ')
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); {body}}} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
