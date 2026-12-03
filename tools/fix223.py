"""tv 223（2026-12-03）：差异清单第 97 批
Archer 行迹守护者（1015103）“我方获得战技点后，若战技点大于等于4点，Archer的暴击伤害提高120%，持续1回合”：
以前默认关、开了就一直有。改成 t spChg + spr（只算恢复）+ nsp 4（恢复后战技点 ≥4）、d 1、默认开。

用法：python3 tools/fix223.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 223
F = Fix(sys.argv[1], TV, sys.argv[2])
T = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert T['1015103']['params'] == [[1.2, 1, 4]]
c = F.C[1015]; L = c['eff']; i = [k for k, e in enumerate(L) if e.get('bk') == 'shz'][0]
OLD = L[i]['n']; NEW = '行迹守护者：我方获得战技点后若战技点 ≥4，暴击伤害 +120%，持续 1 回合'
L[i] = {'y': 'dbuf', 't': 'spChg', 'spr': 1, 'nsp': 4, 'tg': 'self', 'm': 'cd', 'v': 120, 'd': 1, 'bk': 'shz', 'n': NEW}
F.touch(1015); fx = F.FIX['1015']; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['off0'] = fx.get('off0', []) + [OLD]
log = """<li><b>2026-12-03（差异清单第 97 批）：tv 223（tools/fix223.py）</b>。Archer 行迹守护者“我方获得战技点后若战技点 ≥4，暴击伤害 +120%，持续 1 回合”按实际战技点触发、默认开（以前默认关、开了一直有）。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 97 批）：tv 223（tools/fix223.py）。Archer 守护者 spChg + spr + nsp 4。"""
F.finish('差异清单第 97 批（Archer 守护者）', log, record)
print('done tv', TV)
