"""tv 289（2026-12-06）：差异清单第 162 批（用户定夺 A1 选①）
用户：光锥 / 遗器的能量效果对黄泉【残梦】、遐蝶【新蕊】、昔涟【追忆】、白厄【火种】这类特殊资源（noStdE）不生效（角色自己技能给的不受影响）。
引擎：energy 效果来源是光锥 / 遗器（e.eq 以 lc / r 开头）且目标是 noStdE 时跳过（不加数值、也不触发 eGet），回满 / 清空（full / zero）照旧。
然后 棺的回响（23008）按原文“每击中 1 名不同的敌方目标恢复能量，每次攻击最多 3 次”：ph 1 + phr [0, 3]。

用法：python3 tools/fix289.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 289
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23008']
assert '每击中1名不同的敌方目标' in R['desc'] and R['params'][0][3] == 3, R['desc']
L = {l['id']: l for l in F.DB['lcs']}
e = [x for x in L[23008]['eff'] if x['y'] == 'energy'][0]
e.update({'ph': 1, 'phr': [0, 3], 'n': '荆棘：施放攻击后每击中 1 名不同的敌人恢复能量，每次攻击最多 3 次（按这次攻击击中的敌人数）'})
F.rep('          if (eff.mode !== "zero" && tg.kind === "ally" && src && src !== tg && (ownerOf(src) || src) !== tg && noStdE(tg)) {',
      '          if (eff.mode !== "zero" && eff.mode !== "full" && tg.kind === "ally" && noStdE(tg) && /^(lc|r)/.test(String(eff.eq || ""))) continue;   // 光锥 / 遗器的能量效果对残梦 / 新蕊 / 追忆 / 火种这类不生效（用户定，tv 289）\n'
      '          if (eff.mode !== "zero" && tg.kind === "ally" && src && src !== tg && (ownerOf(src) || src) !== tg && noStdE(tg)) {')
log = """<li><b>2026-12-06（差异清单第 162 批）：tv 289（tools/fix289.py）</b>。用户定：<b>光锥 / 遗器的能量效果对黄泉【残梦】、遐蝶【新蕊】、昔涟【追忆】、白厄【火种】这类特殊资源不生效</b>（角色自己技能给的照旧）。然后光锥棺的回响按原文改成每击中 1 名不同的敌人恢复能量、每次攻击最多 3 次（以前固定按 1 个）。<b>对已有配置</b>：这几位角色装备回能光锥 / 遗器（比如黄泉装棺的回响、遐蝶装回能遗器）时特殊资源少了这部分；棺的回响打多个敌人时回能变多（影响行动轴）。</li>"""
record = """2026-12-06（差异清单第 162 批）：tv 289（tools/fix289.py）。光锥 / 遗器能量对 noStdE 不生效（用户定）；棺的回响按击中数。"""
F.finish('差异清单第 162 批（光锥 / 遗器回能和特殊资源、棺的回响）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23008) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
