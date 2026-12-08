"""tv 300（2026-12-09）：差异清单第 170 批（只影响伤害）
- 那无数个春天（23029）：【穷寇】期间装备者无法对其施加【卸甲】：新字段 xbk → e.notBk（目标身上有施放者这组增益（键后缀，如 "lc2:dvuln"）时不挂）。
- 戏梦点星的伶人（133）4 件：欢愉度两条改 skpick / ultpick + sat（只在对我方单体施放时）；全体暴伤 12% 也加 sat，并补终结技那条（仍默认关：好活当赏 ≥10 点页面模拟里判断不了）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 300
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
a = L[23029]['eff'][0]; assert a['bk'] == 'lc' and a['m'] == 'vuln'
a['xbk'] = 'lc2:dvuln'; a['n'] = '光锥【卸甲】：施放普攻 / 战技 / 终结技攻击后 60% 基础概率使敌人受到的伤害提高，持续 2 回合（目标处于装备者施加的【穷寇】时不施加；按命中算）'
R = {r['id']: r for r in F.DB['relics']}
E = R[133]['p4']['eff']; assert len(E) == 3
E[0].update(tg='skpick', sat=1, n='4件：对我方其他单体施放战技时，战技目标欢愉度提高 16%，持续 3 回合（目标 = 卡片“每次战技目标”；不对我方单体施放时不生效）')
E[1].update(sat=1, n='4件：对我方其他单体施放终结技时同样（不对我方单体施放时不生效）')
E[2].update(sat=1, n='4件：好活当赏 ≥10 点时，对我方单体施放战技后我方全体暴击伤害提高 12%，持续 3 回合（好活当赏页面判断不了，满足时启用）')
E.append(dict(E[2], t='ult', n='4件：同上，对我方单体施放终结技时（满足时启用）'))
F.rep('if (x.ael) e.aEl = x.ael; if (x.tel) e.tEl = x.tel; if (x.nrf) e.noRf = 1;', 'if (x.ael) e.aEl = x.ael; if (x.tel) e.tEl = x.tel; if (x.nrf) e.noRf = 1;\n      if (x.xbk) e.notBk = x.xbk;   // 目标身上有施放者这组增益时不挂（那无数个春天【穷寇】，tv 300）')
F.rep('      if (eff.noRf && !teamT) tgs = tgs.filter(z => !(z.buffs || []).some(b => b.key === key));',
      '      if (eff.noRf && !teamT) tgs = tgs.filter(z => !(z.buffs || []).some(b => b.key === key));\n      if (eff.notBk && src && !teamT) tgs = tgs.filter(z => !(z.buffs || []).some(b => b.key === src.id + ":" + eff.notBk && num(b.v) > 0));')
log = """<li><b>2026-12-09（差异清单第 170 批）：tv 300（tools/fix300.py）</b>。只影响伤害：① <b>那无数个春天</b>：敌人处于装备者施加的【穷寇】期间不再施加【卸甲】（原文“装备者无法对其施加【卸甲】”）。② <b>戏梦点星的伶人</b> 4 件：欢愉度 +16% 改成只在对我方其他单体施放战技 / 终结技时、给卡片上选的技能目标（以前战技固定给模板里的第一个队友，攻击敌人的战技也给）；全体暴伤 12% 同样只在对我方单体施放时，并补上施放终结技那条（仍默认关：好活当赏 ≥10 点页面判断不了，满足时手动开）。<b>对已有配置</b>：装备这两样的伤害可能变；伶人原来战技目标是模板第一个队友的，迁移时记成卡片的“每次战技目标”。</li>"""
record = "2026-12-09（差异清单第 170 批）：tv 300（tools/fix300.py）。那无数个春天 xbk；伶人 4 件 skpick / ultpick + sat。"
F.finish('差异清单第 170 批（那无数个春天 / 伶人）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) {{ if (!(u.kind === "ally" && !u.sm)) continue; const r133 = u.r4 && +u.rA === 133; if (!(+u.lc === 23029 || r133)) continue; const offs = r133 ? (u.effects || []).filter(e => e.eq === "rA").map(e => [e.note, !!e.off]) : []; const pick = r133 ? (u.effects || []).find(e => e.eq === "rA" && e.trigger === "skill" && s.units.some(x => x.id === e.target && x !== u)) : null; applyEquip(u); if (pick && !(u.skTargets && u.skTargets.length)) u.skTargets = [pick.target]; if (r133) {{ for (const e of u.effects || []) if (e.eq === "rA") {{ if (e.note.includes("全体暴击伤害") || e.note.includes("同上")) {{ const o2 = offs.find(x => x[0].includes("全体暴击伤害")); if (o2) {{ if (o2[1]) e.off = true; else delete e.off; }} }} }} }} }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
