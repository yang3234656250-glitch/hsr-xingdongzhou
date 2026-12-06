"""tv 297（2026-12-06）：差异清单第 167 批（光锥按原文，只影响伤害）
- 宇宙市场趋势（21016）：受到攻击后灼烧挂在“攻击装备者的那个敌人”（目标 hsrc），以前固定挂第一个敌人。
- 与行星相会（21011）：“造成与装备者相同属性的伤害时伤害提高”：新写法 tEl "self"（挂增益时换成装备者的属性字），按攻击者属性自动判断，改成默认开。
- 决心如汗珠般闪耀（21015）：“如果该目标不处于【攻陷】状态”才挂：新字段 nrf → e.noRf（目标已有这组增益时不再挂、不刷新持续时间）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 297
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
a = L[21016]['eff'][0]; assert a['tg'] == 'efirst'
a['tg'] = 'hsrc'; a['n'] = '光锥：受到攻击后使攻击装备者的敌人陷入灼烧，每回合造成装备者防御力 40% 的持续伤害，持续 2 回合（基础概率按命中）'
b = L[21011]['eff'][0]; assert b.get('off') and b['tg'] == 'team'
del b['off']; b['tel'] = 'self'; b['n'] = '光锥：我方造成与装备者相同属性的伤害时伤害提高（按攻击者属性自动判断）'
c = L[21015]['eff'][0]; assert c['m'] == 'defRed'
c['nrf'] = 1; c['n'] = '光锥【攻陷】：击中不处于【攻陷】的目标时 60%～100% 基础概率使其防御力降低，持续 1 回合（已有【攻陷】不刷新；按命中算）'
F.rep('if (x.ael) e.aEl = x.ael; if (x.tel) e.tEl = x.tel;', 'if (x.ael) e.aEl = x.ael; if (x.tel) e.tEl = x.tel; if (x.nrf) e.noRf = 1;')
F.rep('if (eff.ec) b.ec = eff.ec; if (eff.tEl) b.tEl = eff.tEl;',
      'if (eff.ec) b.ec = eff.ec; if (eff.tEl) b.tEl = eff.tEl === "self" ? (ELW[(tplOf(src ? ownerOf(src) || src : null) || {}).elem] || "") : eff.tEl;   // self：装备者的属性（与行星相会，tv 297）\n       ')
F.rep('      if (eff.oneNew && onEnemy && !teamT) {', '      if (eff.noRf && !teamT) tgs = tgs.filter(z => !(z.buffs || []).some(b => b.key === key));   // 目标已有这组增益时不再挂、不刷新（决心如汗珠般闪耀【攻陷】，tv 297）\n      if (eff.oneNew && onEnemy && !teamT) {')
F.rep('    if (e.tEl && !/^-?\\d/.test(String(e.tEl))) h.push(', '    if (e.tEl === "self") h.push("只对和装备者相同属性的攻击生效");\n    else if (e.tEl && !/^-?\\d/.test(String(e.tEl))) h.push(')
log = """<li><b>2026-12-06（差异清单第 167 批）：tv 297（tools/fix297.py）</b>。光锥按原文改三处（只影响伤害）：① <b>宇宙市场趋势</b>：受到攻击后的灼烧挂在攻击装备者的那个敌人身上（以前固定挂第一个敌人）。② <b>与行星相会</b>：按攻击者属性自动判断是否和装备者同属性，改成默认开（以前给全队、默认关）。③ <b>决心如汗珠般闪耀</b>：目标已有【攻陷】时不再挂、不刷新持续时间。<b>对已有配置</b>：装了这三把光锥的伤害可能变。</li>"""
record = "2026-12-06（差异清单第 167 批）：tv 297（tools/fix297.py）。宇宙市场趋势 hsrc；与行星相会 tEl self；决心如汗珠般闪耀 nrf。"
F.finish('差异清单第 167 批（三把光锥）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [21016, 21011, 21015].includes(+u.lc)) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
