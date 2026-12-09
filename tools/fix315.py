"""tv 315（2026-12-09）：差异清单第 185 批
- 三月七（巡猎）：战技【师父】为「同谐」「虚无」「存护」「丰饶」时，普攻 / 强化普攻“本次伤害的削韧值提高 100%”；
  行迹玲珑“能够削减具有【师父】属性弱点的敌方目标的韧性”（击破时仍触发虚数弱点击破效果）。
  模板 x.mstr：toughHit 里按她战技最新的目标（skPickTarget，没离场）取【师父】的命途 / 属性。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 315
F = Fix(sys.argv[1], TV, sys.argv[2])
F.C[1224].setdefault('x', {})['mstr'] = 1
F.rep('      let addM = 0; for (const z of Array.isArray(X.tghAdd)',
      '      let mUp = 1, mEl = "";   // 三月七（巡猎）【师父】：同谐 / 虚无 / 存护 / 丰饶时普攻削韧 ×2；玲珑：【师父】属性的弱点也能削（tv 315）\n'
      '      if (X.mstr && (key === "b" || key === "b2") && num(o.skN) > 0) { const pk = byId[skPickTarget(o, num(o.skN), U)]; if (pk && !pk.gone) { const pt = tplOf(pk) || {}; if (["同谐", "虚无", "存护", "丰饶"].includes(pt.path)) mUp = 2; mEl = ELW[pt.elem] || ""; } }\n'
      '      let addM = 0; for (const z of Array.isArray(X.tghAdd)')
F.rep('        const m = monOf(en), weak = !el || !m || !m.w || m.w.includes(el) || hasWk(en, el);',
      '        const m = monOf(en), weak = !el || !m || !m.w || m.w.includes(el) || hasWk(en, el) || (!!mEl && (m.w.includes(mEl) || hasWk(en, mEl)));')
F.rep('        const amt = base * cUp * (1 + (bef', '        const amt = base * cUp * mUp * (1 + (bef')
log = """<li><b>2026-12-09（差异清单第 185 批）：tv 315（tools/fix315.py）</b>。三月七（巡猎）：【师父】是同谐 / 虚无 / 存护 / 丰饶时，普攻 / 强化普攻的削韧值 ×2；行迹玲珑：敌人有【师父】属性的弱点时也能被她削韧（击破时仍是虚数击破效果）。【师父】= 卡片上“每次战技目标”里她最新一次战技的目标。<b>对已有配置</b>：带三月七（巡猎）的队伍击破可能提前。</li>"""
record = "2026-12-09（差异清单第 185 批）：tv 315（tools/fix315.py）。三月七（巡猎）x.mstr 师父削韧 / 玲珑。"
F.finish('差异清单第 185 批（三月七（巡猎）师父削韧）', log, record)
print('done', TV)
