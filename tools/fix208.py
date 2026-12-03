"""tv 208（2026-12-03）：差异清单第 82 批
花火【强化版】终结技【谜诡】（1130603）“触发花火天赋造成的敌方受到伤害提高效果每层额外提高6%”：以前固定按 3 层（敌方全体 +18%）。
新伤害条件 ec.lyr = "键"：数值 × 持有者（敌人）身上同一施放者这组增益（施放者id:键）的层数 n（没有 = 0）。
谜诡那条改成 v 6（5 魂 6.48）、ec {lyr: "hx:dvuln"}：跟着敌人身上【幻相】实际层数走。

用法：python3 tools/fix208.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 208
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '敌方受到伤害提高效果每层额外提高#3[f2]%' in S['1130603']['desc'] and S['1130603']['params'][9][2] == 0.06 and abs(S['1130603']['params'][11][2] - 0.0648) < 1e-9
c = F.C[1306]; L = c['eff']
OLD = '【强化版】终结技：【谜诡】期间幻相每层额外 +6%（按 3 层算 +18%），持续 3 回合'
i = [k for k, e in enumerate(L) if e['n'] == OLD]; assert len(i) == 1; i = i[0]
NEW = '【强化版】终结技：【谜诡】期间【幻相】每层额外 +6%（5 魂 6.48%，跟着敌人身上【幻相】实际层数），持续 3 回合'
assert L[i]['v'] == 18 and L[i]['lv'] == [5, 19.44]
L[i] = dict(L[i], v=6, lv=[5, 6.48], ec={'lyr': 'hx:dvuln'}, n=NEW)
F.touch(1306)
fx = F.FIX['1306']; fx['drop'].append(OLD); fx['trig'][OLD] = 'ult'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('      if (c.enN != null) { const n = U.filter(z => z.kind === "enemy" && !z.gone).length || 1; f0 *= Math.min(num(c.enN), n); }',
      '      if (c.lyr) { const z = (u.buffs || []).find(x => x.kind === "d" && x.key === b.src + ":" + c.lyr); f0 *= z ? Math.max(0, num(z.n)) : 0; if (!(f0 > 0)) return 0; }   // 按持有者身上同一施放者另一组增益的层数（花火【谜诡】×【幻相】，tv 208）\n'
      '      if (c.enN != null) { const n = U.filter(z => z.kind === "enemy" && !z.gone).length || 1; f0 *= Math.min(num(c.enN), n); }')
F.rep('c.dkSt == null && c.ebk == null) return f0;', 'c.dkSt == null && c.ebk == null) return f0;', 1)
log = """<li><b>2026-12-03（差异清单第 82 批）：tv 208（tools/fix208.py）</b>。花火【强化版】终结技【谜诡】“【幻相】每层额外提高 6%”跟着敌人身上【幻相】的实际层数算（0～3 层），以前固定按 3 层 +18%。新伤害条件“按另一组增益的层数倍乘”。<b>对已有配置</b>：只影响伤害显示；【幻相】没叠满时伤害比以前低。</li>"""
record = """2026-12-03（差异清单第 82 批）：tv 208（tools/fix208.py）。ec.lyr；花火谜诡按幻相层数。"""
F.finish('差异清单第 82 批（花火谜诡按幻相层数）', log, record)
print('done tv', TV)
