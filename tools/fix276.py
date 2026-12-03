"""tv 276（2026-12-03）：差异清单第 150 批
胜利只在朝夕间（21050）“当装备者的忆灵对我方目标施放技能时，使我方全体目标造成的伤害提高”：以前按忆灵每次行动（smTurn）都算，只攻击敌人的忆灵也触发。
smOnly（sk）支持列表；新字段 skx（e.smX）：只在忆灵的额外回合里算的忆灵（德谬歌开大给的额外回合 = 对我方施放此诗）。
光锥改 sk ["ika"]（小伊卡的忆灵技为我方治疗）+ skx ["demiurge"]。其他只攻击敌人的忆灵（衣匠、迷迷、晴空乐手、长夜、死龙）不再触发。

用法：python3 tools/fix276.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 276
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
e = L[21050]['eff'][0]; assert e['t'] == 'smTurn'
e.update({'sk': ['ika'], 'skx': ['demiurge'], 'n': '光锥：忆灵对我方施放技能时我方全体伤害提高，持续 3 回合（小伊卡的忆灵技、德谬歌开大额外回合的此诗）'})
for a, b in (('if ((!e.smOnly || e.smOnly === u.sm.key)) apply(e, o, o.color); } finally { evTarget = prev; } }', 'if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key))) apply(e, o, o.color); } finally { evTarget = prev; } }'),
             ('try { for (const e of fx(o, "smEnd")) if ((!e.smOnly || e.smOnly === u.sm.key))', 'try { for (const e of fx(o, "smEnd")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key)))'),
             ('try { for (const e of fx(o, "smTurn")) if ((!e.smOnly || e.smOnly === u.sm.key))', 'try { for (const e of fx(o, "smTurn")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key) || (e.smX && [].concat(e.smX).includes(u.sm.key))))'),
             ('try { for (const e of fx(o, "smTurn")) if ((!e.smOnly || e.smOnly === actor.sm.key))', 'try { for (const e of fx(o, "smTurn")) if ((!e.smOnly || [].concat(e.smOnly).includes(actor.sm.key)))')):
    F.rep(a, b)
F.rep('if (x.sk) e.smOnly = x.sk;', 'if (x.sk) e.smOnly = x.sk; if (x.skx) e.smX = x.skx;   // 只在忆灵额外回合里算的忆灵（tv 276）')
log = """<li><b>2026-12-03（差异清单第 150 批）：tv 276（tools/fix276.py）</b>。光锥胜利只在朝夕间“忆灵对我方目标施放技能时我方全体伤害提高”：只算小伊卡的忆灵技（治疗）和德谬歌开大给的额外回合（对我方施放此诗），只攻击敌人的忆灵（衣匠、迷迷、晴空乐手、长夜、死龙）不再触发。<b>对已有配置</b>：这些忆灵角色装备这把光锥时增伤没了。</li>"""
record = """2026-12-03（差异清单第 150 批）：tv 276（tools/fix276.py）。sk 支持列表、skx；胜利只在朝夕间。"""
F.finish('差异清单第 150 批（胜利只在朝夕间）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 21050) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
