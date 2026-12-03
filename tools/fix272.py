"""tv 272（2026-12-03）：差异清单第 146 批
驶向第二次生命（23027）“当装备者在战斗中击破特攻大于等于150%时，速度提高”：以前只在战斗开始判断一次（mbe 的判断本身已经按卡片 + 战斗中的击破特攻增益 beOf + beTeam）。
改成战斗开始和每个回合开始都判断（另加一条 t turn，bk lc 同组刷新，不重复叠）：战斗中击破特攻增益到 150% 以后的回合也能加上速度。
（唯有香如故是终结技时判断，本来就按当时的击破特攻；只改说明。）近似：之后击破特攻掉回 150% 以下时速度不会撤掉。

用法：python3 tools/fix272.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 272
F = Fix(sys.argv[1], TV, sys.argv[2])
assert 'if (eff.mBe != null && beOf(H) + beTeam() < num(eff.mBe) - 1e-9) return false;' in F.s
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23027]['eff'] if x['y'] == 'spd'][0]
e.update({'bk': 'lc', 'n': '苦航：战斗中击破特攻 ≥150% 时速度提高（战斗开始时按当时的击破特攻判断）'})
L[23027]['eff'].insert(L[23027]['eff'].index(e) + 1, dict(e, t='turn', n='苦航：之后每个回合开始时再按当时的击破特攻判断（同组刷新，不重复叠）'))
e2 = [x for x in L[23032]['eff'] if x.get('bk') == 'lc2'][0]
e2['n'] = '光锥【忘忧】：施放终结技时装备者击破特攻 ≥150%（含战斗中的增益）时受到的伤害额外提高'
log = """<li><b>2026-12-03（差异清单第 146 批）：tv 272（tools/fix272.py）</b>。光锥驶向第二次生命“战斗中击破特攻 ≥150% 时速度提高”：战斗开始和每个回合开始时都按当时的击破特攻（卡片 + 战斗中的增益）判断（以前只在战斗开始判断一次）。唯有香如故本来就是终结技时按当时的击破特攻判断，只改了说明。<b>对已有配置</b>：开局不到 150%、战斗中被队友加到 150% 的会在之后加速。</li>"""
record = """2026-12-03（差异清单第 146 批）：tv 272（tools/fix272.py）。驶向第二次生命每回合判断击破特攻。"""
F.finish('差异清单第 146 批（驶向第二次生命）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [23027, 23032].includes(+u.lc)) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
