"""tv 301（2026-12-09）：差异清单第 171 批（位面饰品 2 件，只影响伤害；没有引擎改动）
- 繁星竞技场（309）：“当装备者的当前暴击率大于等于70%时，普攻和战技造成的伤害提高20%” → 两条加 ec.pcr 70（tv 299 的出手时暴击率）。
- 苍穹战线格拉默（311）：“当装备者的速度大于等于135/160时，使装备者造成的伤害提高12%/18%” → 两条加 dy（按出手时的速度，同 301 / 302 / 307）。
- 梦想之地匹诺康尼（312）：“使队伍中与装备者属性相同的我方其他角色造成的伤害提高10%” → tel "self"，默认开（以前给所有队友、默认关）。
- 无主荒星茨冈尼亚（313）：“当敌方目标被消灭时，装备者暴击伤害提高4%，最多叠加10层” → ew any（任意单位消灭敌人都叠层，以前只算装备者自己消灭的）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 301
F = Fix(sys.argv[1], TV, sys.argv[2])
RL = {r['id']: r for r in F.DB['relics']}
KEEP = {}   # (eq, 旧说明) → [新说明]：旧效果关着的，新效果也关着

E = RL[309]['p2']['eff']; assert [(e['sc'], e['v'], e.get('ec')) for e in E] == [('b', 20, None), ('s', 20, None)]
for e, nn in zip(E, ('2件：当前暴击率 ≥70% 时普攻伤害提高 20%（按出手时的暴击率：卡片 + 不带条件的暴击率增益）', '2件：同上，战技伤害提高 20%')):
    o = e['n']; e['ec'] = {'pcr': 70}; e['n'] = nn; KEEP[('rP', o)] = [nn]

E = RL[311]['p2']['eff']; assert [(e['ms'], e['v'], e.get('dy')) for e in E] == [(135, 12, None), (160, 6, None)]
for e, nn in zip(E, ('2件：速度 ≥135 时伤害提高 12%（按出手时的速度）', '2件：速度 ≥160 时改为 18%（再 +6%，按出手时的速度）')):
    o = e['n']; e['dy'] = 1; e['n'] = nn; KEEP[('rP', o)] = [nn]

E = RL[312]['p2']['eff']; assert len(E) == 1 and E[0]['tg'] == 'others' and E[0].get('off') and not E[0].get('tel')
E[0].pop('off'); E[0]['tel'] = 'self'
E[0]['n'] = '2件：队伍中与装备者属性相同的其他角色伤害提高 10%（按攻击者属性自动判断，召唤物按主人）'   # 旧的默认关，不保留关闭

E = RL[313]['p2']['eff']; assert len(E) == 1 and E[0]['t'] == 'kill' and not E[0].get('ew')
o = E[0]['n']; E[0]['ew'] = 'any'
E[0]['n'] = '2件：敌方目标被消灭时（不限谁消灭）暴击伤害提高 4%，最多 10 层（开了“我方伤害扣敌人生命值”才会有消灭）'
KEEP[('rP', o)] = [E[0]['n']]

log = """<li><b>2026-12-09（差异清单第 171 批）：tv 301（tools/fix301.py）</b>。位面饰品 2 件按官方原文（只影响伤害，行动顺序不变）：① <b>繁星竞技场</b>“当前暴击率 ≥70% 时普攻和战技伤害提高 20%”以前没有条件，现在按出手时的暴击率（卡片 + 不带条件的暴击率增益）判断。② <b>苍穹战线格拉默</b>“速度 ≥135 / 160 时伤害提高 12% / 18%”以前按战斗开始时的速度，改成按出手时的速度。③ <b>梦想之地匹诺康尼</b>“与装备者属性相同的我方其他角色伤害提高 10%”以前给所有队友、默认关，改成只对和装备者相同属性的攻击生效、默认开。④ <b>无主荒星茨冈尼亚</b>“敌方目标被消灭时暴击伤害 +4%（最多 10 层）”以前只算装备者自己消灭的，改成任何人消灭都算。<b>对已有配置</b>：穿这几套的角色（匹诺康尼是队友）伤害可能变；竞技场 / 格拉默 / 茨冈尼亚旧效果关着的新效果也关着，匹诺康尼按属性自动判断、默认开。</li>"""
record = "2026-12-09（差异清单第 171 批）：tv 301（tools/fix301.py）。309 ec.pcr 70；311 dy；312 tel self 默认开；313 ew any。"
F.finish('差异清单第 171 批（竞技场 / 格拉默 / 匹诺康尼 / 茨冈尼亚）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
K = [[k[0], k[1], v] for k, v in KEEP.items()]
s = s.replace(a0, a0[:-1] + (' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; '
    'if (![309, 311, 312, 313].includes(+u.rP)) continue; '
    f'const K = {json.dumps(K, ensure_ascii=False)}, off = K.filter(([q, n]) => (u.effects || []).some(e => e.eq === q && e.note === n && e.off)); '
    'applyEquip(u); for (const [q, n, M] of off) for (const m of M) { const z = u.effects.find(e => e.eq === q && e.note === m); if (z) z.off = true; } } }'))
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
