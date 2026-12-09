"""tv 308（2026-12-09）：差异清单第 178 批
- 绯英天赋“获得【好活当赏】时同步获得等值能量（单次不超过 100）”：模拟里以前只在阿哈时刻按计入的笑点同步（bangSync）。补上
  ① 欢愉技“额外获得 5 点【好活当赏】”→ t aha 固定 +5 能量；② E1 欢愉技再 +10 → t aha 固定 +10；③ E1“狐狸老师攻击后额外触发 1 次欢愉技”→ t fua 固定 +5（E1 再 +10）。
  行迹瞰众乐 / 开不败（E2 额外 50% / 100%）转来的好活当赏仍没换成能量。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 308
F = Fix(sys.argv[1], TV, sys.argv[2])
C = F.C[1505]; new = [dict(e) for e in C['eff']]
i = next(k for k, e in enumerate(new) if e['t'] == 'aha' and e['y'] == 'info')
new.insert(i + 1, {"y": "energy", "t": "aha", "tg": "self", "v": 5, "m": "fixed", "n": "欢愉技：额外获得 5 点【好活当赏】，天赋同步获得等值能量 +5"})
F.rebuild(1505, new)
E1 = F.eid(1505, 1)['eff']
E1.append({"y": "energy", "t": "aha", "tg": "self", "v": 10, "m": "fixed", "n": "E1：欢愉技额外获得 10 点【好活当赏】，同步能量 +10"})
E1.append({"y": "energy", "t": "fua", "tg": "self", "v": 15, "m": "fixed", "n": "E1：狐狸老师攻击后额外触发的欢愉技获得 5 + 10 点【好活当赏】，同步能量 +15"})
log = """<li><b>2026-12-09（差异清单第 178 批）：tv 308（tools/fix308.py）</b>。绯英天赋“获得【好活当赏】时同步获得等值能量”：补上欢愉技的 +5（E1 再 +10）、E1 狐狸老师攻击后额外欢愉技的 +15 换成的能量（以前只同步阿哈时刻计入的笑点）。行迹瞰众乐 / 开不败转来的好活当赏还没换。<b>对已有配置</b>：绯英能量更多，开大和狐狸老师（每累计 240 能量）会提前。</li>"""
record = "2026-12-09（差异清单第 178 批）：tv 308（tools/fix308.py）。绯英欢愉技 / E1 好活当赏同步能量。"
F.finish('差异清单第 178 批（绯英好活当赏同步能量）', log, record)
print('done', TV)
