"""tv 239（2026-12-03）：差异清单第 113 批
不死途行迹罪途后半（1504101）“不死途追加攻击过程中每有1个敌人受到致命攻击时，不死途获得1层【婪酣】”：以前没有。
settleDmg 结算追击标记时 killK = "f"；新条件 kf（字段 killF）= kill 触发只在结算追加攻击伤害打空敌人时（同终结技的 ku）。
不死途加一条 t kill + kf：【婪酣】 +1 层（同 bk lh）。开了“我方伤害扣敌人生命值”才会有消灭。

用法：python3 tools/fix239.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 239
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert T['1504101']['params'] == [[1, 2, 1, 1]]
c = F.C[1504]; L = c['eff']
base = [e for e in L if e.get('bk') == 'lh' and e['t'] == 'skill'][0]
NA = '行迹罪途：不死途追加攻击过程中每有 1 个敌人受到致命攻击时获得 1 层【婪酣】（开了“我方伤害扣敌人生命值”时自动触发）'
L.insert(L.index(base) + 1, dict(base, t='kill', kf=1, sa=1, n=NA))
F.touch(1504); F.FIX['1504']['add'].append(NA)
F.rep('if (m.key && /追击/.test(m.label)) go(one(m, () => fuaDmgOf(m, w)), m.uid);', 'if (m.key && /追击/.test(m.label)) { killK = "f"; try { go(one(m, () => fuaDmgOf(m, w)), m.uid); } finally { killK = "a"; } }')
F.rep('          if (kind === "kill" && e.killU && killK != null && killK !== "u") continue;',
      '          if (kind === "kill" && e.killU && killK != null && killK !== "u") continue;\n'
      '          if (kind === "kill" && e.killF && killK !== "f") continue;   // 只算追加攻击造成的消灭（不死途罪途，tv 239）')
F.rep('if (x.sbt) e.srcBt = 1;', 'if (x.sbt) e.srcBt = 1;\n      if (x.kf) e.killF = 1;')
log = """<li><b>2026-12-03（差异清单第 113 批）：tv 239（tools/fix239.py）</b>。不死途行迹罪途后半“追加攻击过程中每有 1 个敌人受到致命攻击时获得 1 层【婪酣】”：开了“我方伤害扣敌人生命值”时，不死途的追加攻击打空一个敌人就 +1 层。新条件“只算追加攻击造成的消灭”。<b>对已有配置</b>：只影响开了扣敌人生命值的伤害显示。</li>"""
record = """2026-12-03（差异清单第 113 批）：tv 239（tools/fix239.py）。killK f + 条件 kf；不死途罪途后半。"""
F.finish('差异清单第 113 批（不死途罪途后半）', log, record)
print('done tv', TV)
