"""tv 233（2026-12-03）：差异清单第 107 批
“为当前生命值百分比最低的我方目标回复”以前按指定队友 $ally：真珠战技 / 强化普攻的额外回复、光锥惊魂夜（23017）深度深呼吸。
改成目标 lowhp（tv 43 起有：按当前生命值百分比最低的我方目标，含忆灵）。
光锥纵然山河万程【新鳞】原文是“当前生命值最低的角色”（数值最低、只算角色），lowhp 按百分比，没改（存疑）。

用法：python3 tools/fix233.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 233
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1503]; fx = None
for e in c['eff']:
    if e['y'] == 'heal' and e['tg'] == '$ally' and '最低' in e['n']:
        OLD = e['n']; NEW = OLD.replace('（这里按指定队友，可改）', '（按当前生命值百分比自动选）'); assert NEW != OLD
        e['tg'] = 'lowhp'; e['n'] = NEW
        F.touch(1503); fx = F.FIX['1503']; fx['drop'].append(OLD); fx['trig'][OLD] = e['t']; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23017]['eff'] if x['y'] == 'heal' and x['tg'] == '$ally'][0]
e['tg'] = 'lowhp'; e['n'] = '深度深呼吸：我方目标施放终结技时，为生命值百分比最低的我方目标回复其生命上限的一部分（按当前生命值百分比自动选）'
log = """<li><b>2026-12-03（差异清单第 107 批）：tv 233（tools/fix233.py）</b>。“为当前生命值百分比最低的我方目标回复”按实际生命值自动选目标：真珠战技 / 强化普攻的额外回复、光锥惊魂夜的深度深呼吸（以前按指定队友）。<b>对已有配置</b>：这几次额外治疗的目标可能变。</li>"""
record = """2026-12-03（差异清单第 107 批）：tv 233（tools/fix233.py）。真珠 / 惊魂夜 $ally → lowhp。"""
F.finish('差异清单第 107 批（生命值最低目标）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23017) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
