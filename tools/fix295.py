"""tv 295（2026-12-06）：差异清单第 165 批（光锥，只影响伤害）
- 齐颂（20005）“我方全体的攻击力提高。同类技能无法重复生效”：加 gk（键不带施放者），队里两人都装只算一份。
- 残泪（20024）“当拥有的笑点大于等于 10 时，装备者的暴击伤害提高”：新出手条件 ec.pl（出手时队伍持有的笑点 ≥ N），改成默认开。
- 溯忆（20022）“忆灵消失时移除装备者和忆灵的【缅怀】”：补上清忆灵身上那组（bk lc2）。
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 295
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
q = L[20005]['eff'][0]; assert q['m'] == 'atkP' and q['tg'] == 'team'
q['gk'] = 1; q['bk'] = 'qs'; q['n'] = '光锥：进入战斗后我方全体攻击力提高（同类技能无法重复生效：两人都装只算一份）'
c = L[20024]['eff'][0]; assert c['m'] == 'cd' and c.get('off')
del c['off']; c['ec'] = {'pl': 10}; c['n'] = '光锥：笑点 ≥10 时暴击伤害提高（按出手时我方持有的笑点）'
r = L[20022]['eff']; assert len(r) == 3 and r[2]['t'] == 'smEnd'
r.append({"y": "dbuf", "t": "smEnd", "tg": "sm", "m": "dmg", "v": 0, "d": 0, "bk": "lc2", "n": "光锥【缅怀】：忆灵消失时忆灵身上的也移除"})
F.rep('c.brk == null && c.est == null && c.nest == null &&', 'c.brk == null && c.est == null && c.nest == null && c.pl == null &&')
F.rep('      if (c.nest && hasSt(en, c.nest)) return 0;', '      if (c.nest && hasSt(en, c.nest)) return 0;\n      if (c.pl != null && !(pool >= num(c.pl))) return 0;   // 出手时我方持有的笑点 ≥ N（残泪，tv 295）')
log = """<li><b>2026-12-06（差异清单第 165 批）：tv 295（tools/fix295.py）</b>。光锥按原文补三处（只影响伤害）：① <b>齐颂</b>“同类技能无法重复生效”：两人都装只算一份攻击力。② <b>残泪</b>“笑点 ≥10 时暴击伤害提高”：改成按出手时我方持有的笑点自动判断，默认开（以前默认关、要手动开）。③ <b>溯忆</b>：忆灵消失时忆灵身上的【缅怀】也移除（以前只移除装备者的，忆灵再登场会带着旧层数）。<b>对已有配置</b>：装了这三把光锥的伤害可能变。</li>"""
record = "2026-12-06（差异清单第 165 批）：tv 295（tools/fix295.py）。齐颂 gk、残泪 ec.pl、溯忆清 lc2。"
F.finish('差异清单第 165 批（齐颂 / 残泪 / 溯忆）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [20005, 20022, 20024].includes(+u.lc)) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
