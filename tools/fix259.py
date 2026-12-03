"""tv 259（2026-12-03）：差异清单第 133 批
万敌行迹血祥罩衫“万敌受到来自敌方目标伤害造成的充能比例提高2.5%（生命上限超过 4000 后每 100 点，最多计入 4000 点）”：以前没做。
新字段 fe（e.fromE）：只算敌人攻击造成的生命值降低（takeHit 里发 hpLoss 时 hlE = true）；hov（e.hpOv = [门槛, 每多少, 最多几档]）：数值 × 档数，档数按卡片面板生命（没填按当前生命上限）。
万敌加一条 count t hpLoss ew self ba bh fe，每档 v 2.5（= 每 1% 损失多 0.025 点充能），最多 40 档（+100%）。

用法：python3 tools/fix259.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 259
F = Fix(sys.argv[1], TV, sys.argv[2])
assert any(t[0] == '血祥罩衫' and '受到来自敌方目标伤害造成的充能比例提高2.5%' in t[1] for t in json.loads(F._m('TRACE').group(1))['1404']['m'])
c = F.C[1404]; L = c['eff']
b = [e for e in L if e['y'] == 'count' and e['t'] == 'hpLoss'][0]
N = '行迹血祥罩衫：受到敌人伤害造成的充能比例提高（生命上限超过 4000 后每 100 点 +2.5%，最多计入 4000 点 = +100%；按卡片面板生命）'
L.insert(L.index(b) + 1, dict(b, v=2.5, fe=1, hov=[4000, 100, 40], n=N))
F.touch(1404); F.FIX['1404']['add'].append(N)
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.fe) e.fromE = 1; if (x.hov) e.hpOv = x.hov;')
F.rep('      if (eff.perBas && src) {', '      if (eff.fromE && !hlE) return;   // 只算敌人攻击造成的生命值降低（tv 259）\n      if (Array.isArray(eff.hpOv) && src) { const H0 = num(src.hp) > 0 ? num(src.hp) : num(hpNow(src)); val *= Math.min(num(eff.hpOv[2]), Math.max(0, Math.floor((H0 - num(eff.hpOv[0])) / num(eff.hpOv[1]) + 1e-9))); if (!(val > 1e-9)) return; }   // 按生命上限超出门槛的档数（万敌血祥罩衫，tv 259）\n      if (eff.perBas && src) {')
F.rep('    let hitSrc = null;', '    let hlE = false;   // 正在发的 hpLoss 是敌人攻击造成的（tv 259）\n    let hitSrc = null;')
F.rep('        else { fireEv("hpLoss", z, l); syncMirror(z, true); }', '        else { const k0 = hlE; hlE = !!(src && src.kind === "enemy"); try { fireEv("hpLoss", z, l); } finally { hlE = k0; } syncMirror(z, true); }')
log = """<li><b>2026-12-03（差异清单第 133 批）：tv 259（tools/fix259.py）</b>。万敌行迹血祥罩衫“受到来自敌方目标伤害造成的充能比例提高”：生命上限超过 4000 后每 100 点 +2.5%，最多 +100%（按卡片面板生命）。只算敌人攻击造成的掉血。<b>对已有配置</b>：开了敌人伤害时万敌充能更快。</li>"""
record = """2026-12-03（差异清单第 133 批）：tv 259（tools/fix259.py）。字段 fe / hov；万敌血祥罩衫充能。"""
F.finish('差异清单第 133 批（万敌血祥罩衫充能）', log, record)
print('done tv', TV)
