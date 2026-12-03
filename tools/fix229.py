"""tv 229（2026-12-03）：差异清单第 103 批
Archer E1（101501）“单个回合内施放3次战技后，为我方恢复2个战技点”：以前默认关（按每回合第 3 次战技近似，开了每次战技都给）。
改成 t aSk aw self + tsp 6（这个回合里我方已消耗 ≥6 个战技点 = 第 3 次战技，Archer 战技耗 2 点；“回合”按正常回合 ntSeq，之后的额外回合算同一回合）+ ac 1（每个回合 1 次）、默认开。

用法：python3 tools/fix229.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 229
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert R['101501']['desc'] == '单个回合内施放3次战技后，为我方恢复2个战技点。'
c = F.C[1015]; e1 = [x for x in c['eid'] if x['r'] == 1][0]['eff'][0]
e1.pop('off', None); e1['tsp'] = 6; e1['ac'] = 1
e1['n'] = 'E1：单个回合内施放 3 次战技后恢复 2 个战技点（这个回合我方已消耗 ≥6 个战技点时，每回合 1 次）'
F.touch(1015)
log = """<li><b>2026-12-03（差异清单第 103 批）：tv 229（tools/fix229.py）</b>。Archer 1 魂“单个回合内施放 3 次战技后恢复 2 个战技点”按这个回合已消耗的战技点（≥6，Archer 战技每次 2 点）判断、每回合 1 次、默认开（以前默认关）。<b>对已有配置</b>：1 魂以上的 Archer 连续施放 3 次战技时多 2 个战技点，回路连接能多放（行动轴会变）。</li>"""
record = """2026-12-03（差异清单第 103 批）：tv 229（tools/fix229.py）。Archer E1 tsp 6 + ac 1。"""
F.finish('差异清单第 103 批（Archer 1 魂）', log, record)
print('done tv', TV)
