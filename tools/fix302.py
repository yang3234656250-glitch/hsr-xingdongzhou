"""tv 302（2026-12-09）：差异清单第 172 批（遗器按原文，只影响伤害）
- 劫火莲灯铸炼宫（316）2 件：加 ewh（只看这次击中的敌人有没有火弱点）。
- 沉陆海域露莎卡（317）2 件：tg a1（编队第一位角色）+ 新条件 na1 → e.notA1（装备者自己是第一位时不生效），改默认开。
- 奔狼的都蓝王朝（315）2 件：暴伤 25% 加新伤害条件 ec.lyn = [bk, N]（持有者身上同一施放者这组增益层数 ≥ N），改默认开。
- 盗匪荒漠的废土客（112）4 件：对禁锢的敌人暴伤 +20% 加新伤害条件 ec.imp（目标身上有禁锢减速：虚数击破 brkimp、瓦尔特终结技 / 秘技 bk jg），改默认开；瓦尔特两条禁锢减速加 bk jg。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 302
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
a = R[316]['p2']['eff'][0]; assert a.get('ewl') == '火'
a['ewh'] = 1; a['n'] = '2件：击中拥有火属性弱点的敌方目标时击破特攻提高 40%，持续 1 回合（按这次击中的敌人）'
b = R[317]['p2']['eff'][0]; assert b['tg'] == '$ally' and b.get('off')
b['tg'] = 'a1'; b['na1'] = 1; del b['off']; b['n'] = '2件：装备者不是编队第一位角色时，第一位角色攻击力提高 12%'
c = R[315]['p2']['eff']; assert c[0]['bk'] == 'r' and c[1].get('off')
del c[1]['off']; c[1]['ec'] = {'lyn': ['r', 5]}; c[1]['n'] = '2件：【功勋】叠满 5 层时暴击伤害提高 25%'
d = R[112]['p4']['eff'][1]; assert d.get('off') and d['m'] == 'cd'
del d['off']; d['ec'] = {'imp': 1}; d['n'] = '4件：对陷入禁锢的敌人暴击伤害提高 20%（禁锢 = 虚数弱点击破、瓦尔特终结技 / 秘技）'
W = F.C[1004]; new = [dict(e) for e in W['eff']]; n = 0
for e in new:
    if e['y'] == 'spd' and '禁锢' in e['n'] and e['tg'] == 'enemies': e['bk'] = 'jg'; n += 1
assert n == 2
F.rebuild(1004, new)
F.rep('      if (x.msl) e.msLt = x.msl;', '      if (x.msl) e.msLt = x.msl;\n      if (x.na1) e.notA1 = 1;   // 装备者是编队第一位角色时不生效（沉陆海域露莎卡，tv 302）')
F.rep('      if (eff.msLt && src && spdOf(src) >= num(eff.msLt)) return;',
      '      if (eff.msLt && src && spdOf(src) >= num(eff.msLt)) return;\n      if (eff.notA1 && src) { const a = U.find(z => z.kind === "ally" && !z.sm && !z.gone); if (a && a === (ownerOf(src) || src)) return; }')
F.rep('c.nest == null && c.pl == null &&', 'c.nest == null && c.pl == null && c.lyn == null && c.imp == null &&')
F.rep('      if (c.nest && hasSt(en, c.nest)) return 0;',
      '      if (c.nest && hasSt(en, c.nest)) return 0;\n'
      '      if (c.lyn) { const z = (u.buffs || []).find(x => x.kind === "d" && String(x.key).startsWith(b.src + ":" + c.lyn[0] + ":")); if (!(z && num(z.n) >= num(c.lyn[1]))) return 0; }   // 同一施放者这组增益叠到 N 层（都蓝，tv 302）\n'
      '      if (c.imp && !(en && (en.buffs || []).some(x => !x.kind && /:(brkimp|jg)$/.test(String(x.key))))) return 0;   // 目标处于禁锢（废土客，tv 302）')
log = """<li><b>2026-12-09（差异清单第 172 批）：tv 302（tools/fix302.py）</b>。遗器按原文（只影响伤害）：① <b>劫火莲灯铸炼宫</b> 2 件：按这次击中的敌人有没有火弱点判断（以前按主目标）。② <b>沉陆海域露莎卡</b> 2 件：给编队第一位角色，装备者自己是第一位时不生效，改默认开（以前给模板里的第一个队友、默认关）。③ <b>奔狼的都蓝王朝</b> 2 件：【功勋】叠满 5 层后才有暴伤 +25%，改默认开（以前开了就从开局有）。④ <b>盗匪荒漠的废土客</b> 4 件：对处于禁锢（虚数弱点击破、瓦尔特终结技 / 秘技）的敌人自动暴伤 +20%，改默认开。<b>对已有配置</b>：穿这几套的伤害会变。</li>"""
record = "2026-12-09（差异清单第 172 批）：tv 302（tools/fix302.py）。316 ewh；317 a1 + na1；315 ec.lyn；112 ec.imp + 瓦尔特 bk jg。"
F.finish('差异清单第 172 批（四套遗器）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && ([315, 316, 317].includes(+u.rP) || (u.r4 && +u.rA === 112))) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
