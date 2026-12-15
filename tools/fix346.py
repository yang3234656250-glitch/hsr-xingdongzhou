"""tv 346（2026-12-15，差异清单第 208 批）
1. 虎克 E4「触发天赋时，有100%基础概率使指定敌方目标的相邻目标也陷入等同于战技的灼烧状态」：页面条件写成 ns 灼烧 so enemy
   （看敌人身上名叫【灼烧】的“状态”），虎克的灼烧是持续伤害（en.dots），从不成立。改成和天赋回能 / 行迹童真一样的 edk 灼烧。
2. 克拉拉：终结技“当任意我方目标受到攻击后史瓦罗立即施放反击”、E6“我方其他目标遭到攻击后”、天赋的反击，
   触发 hit（扣血之前）→ hit2（受到攻击后，伤害结算后）；【反击标记】那条仍是 hit。
3. 卢卡 E4「每获得1层【斗志】，攻击力提高5%，该效果最多叠加4层」：以前只在普攻 / 战技 / 终结技 ×2 时叠，
   秘技、E2 获得的不叠，已满 4 层没获得也叠，普攻那条 ltc 2 在计数之后判断（强普时 −2 后反而叠）。
   全部改成 pri 1（在【斗志】增减之前判断）+ 按实际能获得的层数 ltc，补 E2 和秘技（默认关，同秘技）。
4. 托帕【负债证明】「我方目标回合开始或行动时，若场上不存在陷入【负债证明】状态的敌方目标，托帕使随机敌方目标陷入」：
   新字段 nbe（noBkE）= 场上任意敌人（含没放敌人卡时的 EV0）持有施放者这组增益（数值 > 0）时不挂；
   加一条 t aTurn o ally aw all tg efirst（随机 → 主目标）。
5. 修 dbEffects 里被 // 注释吞掉的 `if (x.dmn) e.dmn = x.dmn;`（tv 300 起）：桑博 E4“击中风化 ≥5 层的目标”以前不看层数。

用法：python3 tools/fix346.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 346
F = Fix(sys.argv[1], TV, sys.argv[2])
KEEP = {}   # 星魂效果：cid -> {旧说明: [新说明]}，旧的开关状态带到新的上


def mig(cid, pairs):
    fx = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})
    for old, new, trig in pairs:
        fx['drop'].append(old); fx['trig'][old] = trig; fx['map'][old] = new; fx['add'].append(new)


# ---------- 1. 虎克 E4 ----------
F.has('r:110904', '触发天赋时，有#基础概率使指定敌方目标的相邻目标也陷入等同于战技的灼烧状态')
F.has('110904', '攻击处于灼烧状态的敌方目标时')
e4 = F.eid(1109, 4); assert len(e4['eff']) == 1
z = e4['eff'][0]; assert z.get('ns') == '灼烧' and z.get('so') == 'enemy' and z['tg'] == 'eadj', z
o = z['n']; z.pop('ns'); z.pop('so'); z['edk'] = '灼烧'
z['n'] = 'E4：触发天赋时（攻击处于灼烧状态的主目标后），指定敌方目标的相邻目标也陷入等同于战技的灼烧状态（持续 2 回合；按主目标有没有灼烧判断，同天赋回能）'
KEEP.setdefault(1109, {})[o] = [z['n']]

# ---------- 2. 克拉拉 ----------
F.has('110703', '当任意我方目标受到攻击后史瓦罗立即施放反击')
F.has('r:110706', '我方其他目标遭到攻击后，史瓦罗也有#的固定概率触发对攻击者的反击')
F.has('110704', '攻击克拉拉的敌方目标会被史瓦罗标上【反击标记】，并遭到史瓦罗的反击')
a = F.eff(1107, '天赋：克拉拉受到攻击后史瓦罗反击'); assert a['t'] == 'hit'
b = F.eff(1107, '终结技：有【强化反击】次数时，任意我方目标受到攻击后史瓦罗立即反击'); assert b['t'] == 'hit'
oa, ob = a['n'], b['n']
a['t'] = b['t'] = 'hit2'
a['n'] = '天赋：克拉拉受到攻击后（伤害结算后）史瓦罗反击（有【强化反击】次数时改由下面的强化反击代替）'
b['n'] = '终结技：有【强化反击】次数时，任意我方目标受到攻击后（伤害结算后）史瓦罗立即反击（同一时刻 1 次）'
mig(1107, [(oa, a['n'], 'hit'), (ob, b['n'], 'hit')])
e6 = F.eid(1107, 6); assert len(e6['eff']) == 1
z = e6['eff'][0]; assert z['t'] == 'hit' and z.get('off'), z
o = z['n']; z['t'] = 'hit2'
z['n'] = 'E6：我方其他目标遭到攻击后（伤害结算后）50% 固定概率反击（概率，需要时启用；“终结技额外 +1 次强化反击”已写在终结技计数里）'
KEEP.setdefault(1107, {})[o] = [z['n']]

# ---------- 3. 卢卡 E4 ----------
F.has('r:111104', '每获得#层【斗志】，攻击力提高#，该效果最多叠加#层')
F.has('r:111102', '若战技击中的敌方目标弱点为物理属性，获得#层【斗志】')
F.has('111107', '随后卢卡额外获得#层【斗志】')
e4 = F.eid(1111, 4); assert len(e4['eff']) == 4 and all(x['bk'] == 'e4' for x in e4['eff'])
old = [x['n'] for x in e4['eff']]
base = {'y': 'dbuf', 'tg': 'self', 'm': 'atkP', 'v': 5, 'st': 4, 'd': 0, 'bk': 'e4', 'pri': 1}
NEW = [
    dict(base, t='basic', ltc=2, n='E4：每获得 1 层【斗志】攻击力 +5%，最多 4 层——普攻【直冲拳】获得 1 层时（强化普攻不获得）'),
    dict(base, t='skill', ltc=4, n='E4：战技【裂伤拳】获得 1 层【斗志】时（已有 4 层、没获得时不叠）'),
    dict(base, t='skill', ltc=3, ewl='物', n='E4：E2 战技击中物理弱点再获得 1 层【斗志】时（按主目标弱点，同 E2）'),
    dict(base, t='ult', ltc=4, n='E4：终结技获得 2 层【斗志】（第 1 层）'),
    dict(base, t='ult', ltc=3, n='E4：终结技获得 2 层【斗志】（第 2 层，已有 3 层以上时没获得）'),
    dict(base, t='start', off=1, n='E4：秘技进入战斗后额外获得 1 层【斗志】时（用了秘技再启用；战斗开始时持有的 1 层不算“获得”）'),
]
e4['eff'] = NEW
KEEP.setdefault(1111, {}).update({old[0]: [NEW[0]['n']], old[1]: [NEW[1]['n'], NEW[2]['n']], old[2]: [NEW[3]['n']], old[3]: [NEW[4]['n']]})

# ---------- 4. 托帕【负债证明】 ----------
TZ = [k for k in F.SK if k.startswith('1112') and '若场上不存在陷入【负债证明】状态的敌方目标' in F.SK[k]['desc']]
assert TZ, '托帕原文'
sk = F.eff(1112, '战技：【负债证明】的敌人受到的追加攻击伤害 +50%')
assert sk['bk'] == 'fz' and sk['m'] == 'vuln' and sk.get('mvd') == 1
c = F.C[1112]; i = c['eff'].index(sk)
new = {'y': 'dbuf', 't': 'aTurn', 'o': 'ally', 'aw': 'all', 'tg': 'efirst', 'm': 'vuln', 'v': 50, 'lv': [3, 55], 'sc': 'f', 'd': 0, 'bk': 'fz', 'mvd': 1, 'nbe': 'fz:dvuln',
       'n': '战技：我方目标回合开始或行动后，若场上没有【负债证明】的敌人，托帕使随机敌方目标陷入【负债证明】（随机按主目标；只在场上一个也没有时才挂）'}
c['eff'].insert(i + 1, new)
F.touch(1112); F.FIX['1112']['add'].append(new['n'])
F.rep('      if (x.xbk) e.notBk = x.xbk;   // 目标身上有施放者这组增益时不挂（那无数个春天【穷寇】，tv 300） if (x.dmn) e.dmn = x.dmn;\n',
      '      if (x.xbk) e.notBk = x.xbk;   // 目标身上有施放者这组增益时不挂（那无数个春天【穷寇】，tv 300）\n'
      '      if (x.dmn) e.dmn = x.dmn;   // 引爆只算层数 ≥N 的（桑博 E4；tv 300 起被上一行的注释吞掉了，tv 346 拆开）\n'
      '      if (x.nbe) e.noBkE = x.nbe;   // 场上任意敌人持有施放者这组增益时不挂（托帕【负债证明】，tv 346）\n')
F.rep('      if (eff.oneNew && onEnemy && !teamT) {',
      '      if (eff.noBkE && src && [...U.filter(z => z.kind === "enemy" && !z.gone), EV0].some(z => (z.buffs || []).some(b => b.key === src.id + ":" + eff.noBkE && num(b.v) > 0))) return;   // 场上已有敌人持有这组增益时不挂（托帕【负债证明】，tv 346）\n'
      '      if (eff.oneNew && onEnemy && !teamT) {')
F.rep('    if (e.oneNew) h.push("只给 1 个还没有这组增益的敌人");',
      '    if (e.oneNew) h.push("只给 1 个还没有这组增益的敌人");\n    if (e.noBkE) h.push("场上已有敌人持有这组增益时不挂");')

# ---------- 5. 桑博 E4 dmn ----------
F.has('r:110804', '风化')
z = [x for r in F.C[1108]['eid'] if r['r'] == 4 for x in r['eff'] if x.get('dmn')]; assert len(z) == 1 and z[0]['dmn'] == 5
F.touch(1108)
for cid in (1109, 1107, 1111): F.touch(cid)

log = """<li><b>2026-12-15（差异清单第 208 批）：tv 346（tools/fix346.py）</b>。依据官方原文（Mar-7th character_skills / ranks）。① <b>虎克 E4</b>“触发天赋时……使指定敌方目标的相邻目标也陷入等同于战技的灼烧状态”：以前的条件看敌人身上名叫【灼烧】的“状态”，虎克的灼烧是持续伤害，所以从来没生效；改成和天赋回能一样按主目标有没有灼烧判断。② <b>克拉拉</b>天赋 / 终结技强化反击 / E6 的反击从“受到攻击时（扣血之前）”改成“受到攻击后（伤害结算后）”（原文“受到攻击后”“遭到攻击后”）；开了敌人伤害时，反击排在这次伤害之后，克拉拉被打倒就不反击。③ <b>卢卡 E4</b>“每获得 1 层【斗志】攻击力 +5%（最多 4 层）”：以前强化普攻时（−2 层之后）会误叠、已满 4 层没获得也叠、E2 和秘技获得的不叠；现在在【斗志】增减之前按实际能获得的层数判断，补上 E2（战技击中物理弱点）和秘技（默认关）。④ <b>托帕【负债证明】</b>“我方目标回合开始或行动时，若场上不存在【负债证明】的敌人，使随机敌人陷入”：以前只有托帕战技挂；新字段 nbe（场上已有敌人持有这组增益时不挂），随机按主目标。⑤ 修代码：桑博 E4“击中风化 ≥5 层的目标”的层数条件从 tv 300 起被一行注释吞掉，一直不看层数。<b>对已有配置</b>：虎克 4 魂多敌人时相邻目标会有灼烧；克拉拉的反击在同一次敌人攻击里排到伤害（不开敌人伤害时是“生命值降低”效果）之后；托帕从第一个我方回合起就有【负债证明】（施加负面效果会触发黄泉等的“施加负面效果后”）；其余只影响伤害显示。</li>"""
record = "2026-12-15（差异清单第 208 批）：tv 346（tools/fix346.py）。虎克 E4 edk 灼烧；克拉拉反击 hit → hit2；卢卡 E4 按实际获得层数（pri 1 + ltc）、补 E2 / 秘技；托帕负债证明 nbe；桑博 E4 dmn 修注释。存疑：虎克 E4“等同于战技的灼烧”在 2 魂后是不是也 3 回合（页面 2 回合）。"
F.finish('差异清单第 208 批（虎克 E4、克拉拉反击 hit2、卢卡 E4、托帕负债证明、桑博 E4 dmn）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
a1 = a0 + ' finally { S = keep; } }'
assert s.count(a1) == 1
K = json.dumps({str(k): v for k, v in KEEP.items()}, ensure_ascii=False)
s = s.replace(a1, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ const K = {K}, ST = new Map(); '
    'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const T = tplOf(u), M = T && K[String(T.id)]; if (!M) continue; const st = {}; for (const e of u.effects || []) if (e.eq && M[e.note]) st[e.note] = !!e.off; ST.set(u, [M, st]); } '
    f'fixTpl(s, TPLFIX{TV}); '
    'for (const [u, [M, st]] of ST) { if (!Object.keys(st).length) continue; applyEquip(u); for (const [n, off] of Object.entries(st)) for (const m of M[n]) { const z = u.effects.find(e => e.eq && e.note === m); if (!z) continue; if (off) z.off = true; else delete z.off; } } '
    '} finally { S = keep; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
