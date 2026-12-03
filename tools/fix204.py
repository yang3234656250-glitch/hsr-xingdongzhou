"""tv 204（2026-12-03）：差异清单第 78 批
素裳战技（120602）“若目标处于弱点击破状态，【剑势】必定发动”：XR js 以前一律按 33% 期望。
新 XR 字段 pbk（触发概率）：这次行动时主目标处于弱点击破状态（rec.ebk）就把期望值除以概率（= 必定发动）。js 加 pbk 0.33。

用法：python3 tools/fix204.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 204
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '若目标处于弱点击破状态，【剑势】必定发动' in S['120602']['desc'] or '弱点击破状态' in S['120602']['desc'], S['120602']['desc']
js = [r for r in F.XR['1206'] if r['k'] == 'js'][0]; assert js['v'] == [0.33, 0.363] and 'pbk' not in js
js['pbk'] = 0.33
js['n'] = '战技【剑势】：33% 概率附加 100% 攻击力的伤害（按期望 0.33；这次主目标处于弱点击破状态时必定发动，按 100%）'
F.rep('        if (r.e4add && num(o.eid) >= 4) v += r.e4add;',
      '        if (r.pbk && rec && rec.ebk) v /= num(r.pbk);   // 主目标处于弱点击破状态时必定发动（素裳【剑势】，tv 204）\n'
      '        if (r.e4add && num(o.eid) >= 4) v += r.e4add;')
log = """<li><b>2026-12-03（差异清单第 78 批）：tv 204（tools/fix204.py）</b>。素裳战技【剑势】“目标处于弱点击破状态时必定发动”：这次战技的主目标已破韧时按 100% 算，没破韧仍按 33% 期望。<b>对已有配置</b>：只影响伤害显示（要放带韧性的敌人）。</li>"""
record = """2026-12-03（差异清单第 78 批）：tv 204（tools/fix204.py）。XR pbk；素裳 js pbk 0.33。"""
F.finish('差异清单第 78 批（素裳剑势破韧必定发动）', log, record)
print('done tv', TV)
