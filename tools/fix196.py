"""tv 196（2026-12-01）：差异清单第 70 批（光锥 无可取代的东西 / 银河铁道之夜 / 飞向粉色的明天）
官方原文和参数：Mar-7th StarRailRes index_new/cn/light_cone_ranks.json（参数 params[叠影-1]）。

1. 棺的回响 23008（清单里的“按击中数回能”）这次没改：试了 ph + phr [0, 3] 后，黄泉（能量 = 残梦，上限 9）装棺的回响打 3 个敌人时
   每次攻击 +9 残梦，终结技本身也是攻击 → 再满 → 同一时刻无限开大（被防卡死截住）。根子是光锥 / 遗器的“恢复能量”现在会加到
   黄泉残梦 / 遐蝶新蕊 / 昔涟追忆这类特殊资源上（施放者是自己时不拦，tv 154 只拦了别人给的）。游戏里这类角色吃不吃光锥回能
   官方数据没写，等用户确认后再一起改（记进差异清单）。
2. 无可取代的东西 23002【家人】“当装备者消灭敌方目标或受到攻击后，立即回复等同于装备者攻击力#2[i]%的生命值”
   页面回复用 t hit（敌人攻击扣血之前），开了“敌人打我方掉血”时先回血再挨打；改成 hit2（受到攻击后，伤害结算后，同娜塔莎 E1 / 白露天赋）。
   或触发 kill、每回合 1 次（ac 1）不变。伤害提高那两条只影响伤害，没改。
3. 银河铁道之夜 23000【流星群】“场上每有1个敌方目标，使装备者的攻击力提高#2[f1]%，该效果最多叠加5层”
   页面固定按 1 层；加 ec {enN: 5}（伤害增益条件：按出手时场上在场的敌人数倍乘，最多 5，没放敌人卡按 1 个）。只影响伤害。
4. 飞向粉色的明天 22006【凝望】“开拓者•记忆装备时，使我方全体目标造成的伤害提高#2[i]%，强化普攻【明天，一同写下！】造成的伤害提高#3[i]%”
   页面两条默认关、要手动启用，强普那条按 sc b（普攻也吃到）。新条件 stp（字段 selfTpl）= 效果持有者（召唤物按主人）是这几个模板时才生效，
   写 [8007, 8008]、默认开；强普那条改 sc eb（只算强化普攻，DMG 8007 / 8008 的 b2 = 明天，一同写下！）。只影响伤害。
老存档：装了这 3 把光锥的卡片 applyEquip；2、3 旧条目关着的新条目也关着；飞向粉色的明天旧条目原来就是默认关（要手动启用），新条目一律开（非开拓者•记忆装备时自动不生效）。
用法：python3 tools/fix196.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 196
F = Fix(sys.argv[1], TV, sys.argv[2])
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
L = {l['id']: l for l in F.DB['lcs']}
col = lambda lid, k: [p[k] for p in LR[str(lid)]['params']]
r4 = lambda v: round(v * 100, 4)
CARRY = []   # (旧说明, 新说明)：旧条目关着的新条目也关着

# ---------- 2. 无可取代的东西 ----------
d = LR['23002']['desc']
assert '当装备者消灭敌方目标或受到攻击后，立即回复等同于装备者攻击力#2[i]%的生命值' in d and '每回合只可触发1次' in d, d
assert [r4(x) for x in col(23002, 1)] == [8, 9, 10, 11, 12]
q = [x for x in L[23002]['eff'] if x['y'] == 'heal']; assert len(q) == 1; q = q[0]
assert q['t'] == 'hit' and q.get('o') == 'kill' and q['v'] == [8, 9, 10, 11, 12] and q.get('ac') == 1
o = q['n']; q['t'] = 'hit2'
q['n'] = '家人：消灭敌人或受到攻击后（伤害结算后）回复生命值（每回合 1 次）'
CARRY.append((o, q['n']))

# ---------- 3. 银河铁道之夜 ----------
d = LR['23000']['desc']
assert '场上每有1个敌方目标，使装备者的攻击力提高#2[f1]%，该效果最多叠加5层' in d, d
assert [r4(x) for x in col(23000, 1)] == [9, 10.5, 12, 13.5, 15]
q = [x for x in L[23000]['eff'] if x.get('m') == 'atkP']; assert len(q) == 1; q = q[0]
assert q['t'] == 'start' and q['tg'] == 'self' and q['v'] == [9, 10.5, 12, 13.5, 15] and 'ec' not in q
o = q['n']; q['ec'] = {'enN': 5}
q['n'] = '光锥：场上每有 1 个敌方目标攻击力提高，最多 5 层（按出手时场上的敌人卡数；没放敌人卡按 1 个）'
CARRY.append((o, q['n']))

# ---------- 4. 飞向粉色的明天 ----------
d = LR['22006']['desc']
assert '开拓者•记忆装备时，使我方全体目标造成的伤害提高#2[i]%，强化普攻【明天，一同写下！】造成的伤害提高#3[i]%' in d, d
assert [r4(x) for x in col(22006, 1)] == [8, 10, 12, 14, 16] and [r4(x) for x in col(22006, 2)] == [60, 70, 80, 90, 100]
for cid in (8007, 8008):
    sk = F.SK[f'{cid}08']; assert sk['name'] == '明天，一同写下！' and sk['type_text'] == '普攻', sk
    assert F.grab('DMG')[str(cid)]['b2']['n'] == '明天，一同写下！'
E = L[22006]['eff']; assert len(E) == 2
a, b = E
assert a['tg'] == 'team' and a['m'] == 'dmg' and a.get('off') == 1 and a['v'] == [8, 10, 12, 14, 16] and 'sc' not in a
assert b['tg'] == 'self' and b['m'] == 'dmg' and b.get('off') == 1 and b['v'] == [60, 70, 80, 90, 100] and b['sc'] == 'b'
for x in (a, b): del x['off']; x['stp'] = [8007, 8008]
b['sc'] = 'eb'
a['n'] = '光锥：开拓者•记忆装备时我方全体伤害提高（别人装备时不生效）'
b['n'] = '光锥：开拓者•记忆装备时强化普攻【明天，一同写下！】伤害提高（只算强化普攻）'

# ---------- 引擎：新条件 selfTpl（DB stp） ----------
F.rep('      if (x.mxe) e.minMaxE = x.mxe;   //',
      '      if (x.stp) e.selfTpl = x.stp;   // 效果持有者（召唤物按主人）是这几个模板时才生效（飞向粉色的明天：开拓者•记忆装备时，tv 196）\n      if (x.mxe) e.minMaxE = x.mxe;   //')
F.rep('      if (num(eff.minEid) > 0 && src && num((ownerOf(src) || src).eid) < num(eff.minEid)) return;   // 几魂起才生效（写在基础效果里的星魂效果）',
      '      if (num(eff.minEid) > 0 && src && num((ownerOf(src) || src).eid) < num(eff.minEid)) return;   // 几魂起才生效（写在基础效果里的星魂效果）\n'
      '      if (eff.selfTpl && !(src && [].concat(eff.selfTpl).map(Number).includes((tplOf(ownerOf(src) || src) || {}).id))) return;   // 持有者是某几个角色时才生效（tv 196）')
F.rep('    if (e.maxEl) h.push(`队伍里欢愉角色不超过 ${e.maxEl} 名才生效`);',
      '    if (e.maxEl) h.push(`队伍里欢愉角色不超过 ${e.maxEl} 名才生效`);\n    if (e.selfTpl) h.push(`持有者是${tplNames(e.selfTpl)}时才生效`);')

log = """<li><b>2026-12-01（差异清单第 70 批）：tv 196（tools/fix196.py）</b>。按官方光锥原文和 5 档参数（Mar-7th StarRailRes light_cone_ranks）：① <b>无可取代的东西</b>“消灭敌方目标或<b>受到攻击后</b>立即回复攻击力 8%～12% 的生命值”：以前在敌人攻击扣血之前回复（开了“敌人打我方掉血”时满血回复被浪费），现在在伤害结算后回复。② <b>银河铁道之夜</b>“<b>场上每有 1 个敌方目标</b>攻击力提高 9%～15%，最多 5 层”：以前固定 1 层，现在按出手时场上的敌人卡数（最多 5；没放敌人卡按 1 个）。③ <b>飞向粉色的明天</b>“<b>开拓者•记忆装备时</b>，我方全体伤害提高 8%～16%，<b>强化普攻【明天，一同写下！】</b>伤害提高 60%～100%”：以前两条默认关、要手动启用，强普那条普通普攻也吃到；现在开拓者•记忆装备时自动生效（别人装备时不生效），强普那条只算强化普攻。新条件“持有者是某几个角色时才生效”（selfTpl）。<b>棺的回响</b>“每击中 1 名敌方目标恢复能量”这次没改：按击中数回能后，黄泉（残梦）装它打 3 个敌人会每次攻击回满、无限开大——光锥回能现在会加到残梦 / 新蕊 / 追忆这类特殊资源上，游戏里吃不吃要你确认（见差异清单）。<b>对已有配置</b>：行动顺序不变；无可取代的东西只在开了“敌人打我方掉血”时回复时机变化；银河铁道之夜、飞向粉色的明天只影响伤害显示。老存档自动迁移：前两把旧条目关着的新条目也关着；飞向粉色的明天以前默认关，现在一律开（不是开拓者•记忆装备时自动不生效）。</li>"""
record = """2026-12-01（差异清单第 70 批）：tv 196（tools/fix196.py）。光锥 23002 治疗 hit → hit2；23000 atkP ec enN 5；22006 新条件 stp [8007, 8008]、默认开、强普那条 sc eb。"""
F.finish('差异清单第 70 批（无可取代的东西 hit2、银河铁道之夜按敌人数、飞向粉色的明天按装备者）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
body = ('const LCS = [23002, 23000, 22006], CARRY = ' + J(CARRY) + '; '
        'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && LCS.includes(+u.lc))) continue; '
        'const ef = u.effects || [], off = CARRY.filter(([o]) => ef.some(e => e.eq === "lc" && e.note === o && e.off)).map(([, n]) => n); '
        'applyEquip(u); '
        'for (const e of u.effects) if (e.eq === "lc" && off.includes(e.note)) e.off = true; '
        '} ')
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); {body}}} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
