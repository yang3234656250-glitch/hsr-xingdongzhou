"""tv 247（2026-12-03）：差异清单第 121 批
希儿【强化版】E6【乱蝶】：“施放终结技后使目标陷入【乱蝶】状态，持续 3 回合。【乱蝶】状态下的敌方目标受到攻击后，额外受到 1 次等同于希儿本次终结技伤害 30% 的真实伤害”（数值按差异清单 2026-11-21 晚查的强化版）。
XR 新 kind "ultP"：v × 持有者最近一次终结技的伤害（ultDmgOf），终结技之后到主目标（第一个敌人）行动 3 次为止，我方任何单位的攻击都触发（终结技那一下本身不算）。
没做：乱蝶状态下的敌人被消灭也触发天赋。

用法：python3 tools/fix247.py index.html <官方 json 目录>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 247
F = Fix(sys.argv[1], TV, sys.argv[2])
F.XR.setdefault('1102', [])
F.XR['1102'] = [r for r in F.XR['1102'] if r['k'] != 'e6'] + [
    {'k': 'e6', 'n': 'E6【乱蝶】：终结技后 3 回合（主目标行动 3 次）内，目标受到我方攻击后额外受到希儿那次终结技伤害 30% 的真实伤害', 'who': 'ally', 'kind': 'ultP', 'v': [0.3], 'e': 6, 'ut': 3}]
F.rep('        if (r.kind === "true") amt = c.mainDmg * v;',
      '''        if (r.kind === "true") amt = c.mainDmg * v;
        else if (r.kind === "ultP") {   // 按持有者最近一次终结技的伤害（希儿 E6【乱蝶】，tv 247）
          if (!R_REF || !rec) continue;
          let mU = null; for (const m of R_REF.ultMarks || []) if (m.uid === o.id && m !== rec && (m.t < rec.t - 1e-9 || (Math.abs(m.t - rec.t) < 1e-9 && rec.act && m.seq != null && rec.seq != null && m.seq < rec.seq)) && (!mU || m.t >= mU.t)) mU = m;   // 同一时刻：只算排在终结技之后的行动
          if (!mU) continue;
          const en = allUnits().find(z => z.kind === "enemy" && !z.gone);
          if (en && (R_REF.actions || []).filter(a => a.uid === en.id && a.t > mU.t + 1e-9 && a.t < rec.t - 1e-9).length >= num(r.ut || 1)) continue;
          if (mU.__ud === undefined) { mU.__ud = null; mU.__ud = ultDmgOf(mU, o); }
          const d0 = mU.__ud; if (!(d0 && d0.total > 0)) continue;
          amt = d0.total * v;
        }''')
log = """<li><b>2026-12-03（差异清单第 121 批）：tv 247（tools/fix247.py）</b>。希儿（强化版）6 魂【乱蝶】：终结技后 3 回合内，目标每受到一次我方攻击，额外受到希儿那次终结技伤害 30% 的真实伤害（按主目标行动 3 次为止；乱蝶下被消灭也触发天赋还没做）。<b>对已有配置</b>：6 魂希儿的队伍伤害变高。</li>"""
record = """2026-12-03（差异清单第 121 批）：tv 247（tools/fix247.py）。XR kind ultP；希儿 E6 乱蝶。"""
F.finish('差异清单第 121 批（希儿 6 魂乱蝶）', log, record)
print('done tv', TV)
