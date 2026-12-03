"""tv 213（2026-12-03）：差异清单第 87 批
灵砂行迹朱燎“治疗量提高，等同于击破特攻的10%，最多20%”、加拉赫行迹崭新配方“治疗量提高，等同于击破特攻的50%，最多75%”：
以前 hbup 不支持按属性换算，写成固定 20% / 75%（默认关）。hbup 现在认 srcS（按施放者属性 × v% + flat，dcap 上限，同伤害增益的 dbAmt；
srcBt 时按战斗中的击破特攻）。两条改成 ss be + sbt + cap，仍默认关（面板治疗加成里如果已经算进去就别开）。

用法：python3 tools/fix213.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 213
F = Fix(sys.argv[1], TV, sys.argv[2])
for cid, v, cap, nm, NEW in [(1222, 10, 20, '朱燎', '行迹朱燎：治疗量提高，等同于击破特攻的 10%，最多 20%（按战斗中的击破特攻；面板的治疗加成里如果已经算进去就别开）'),
                             (1301, 50, 75, '崭新配方', '行迹崭新配方：治疗量提高，等同于击破特攻的 50%，最多 75%（按战斗中的击破特攻；面板的治疗加成里如果已经算进去就别开）')]:
    c = F.C[cid]; e = [x for x in c['eff'] if x['y'] == 'hbup' and nm in x['n']][0]; assert e['v'] == cap and e.get('off') == 1
    OLD = e['n']; e.update({'v': v, 'ss': 'be', 'sbt': 1, 'cap': cap, 'n': NEW})
    F.touch(cid); fx = F.FIX[str(cid)]; fx['drop'].append(OLD); fx['trig'][OLD] = 'start'; fx['map'][OLD] = NEW; fx['add'].append(NEW); fx['keep'] = 1
F.rep('      if (eff.type === "hbup") { doHbUp(eff, src, srcColor, val); return; }',
      '      if (eff.type === "hbup") { doHbUp(eff, src, srcColor, eff.srcS ? dbAmt(eff, src, val) : val); return; }   // srcS：按施放者属性换算（朱燎、崭新配方，tv 213）')
log = """<li><b>2026-12-03（差异清单第 87 批）：tv 213（tools/fix213.py）</b>。灵砂行迹朱燎、加拉赫行迹崭新配方的治疗量加成按战斗中的击破特攻换算（10% / 50% × 击破特攻，最多 20% / 75%）；以前写成固定最大值。仍默认关（面板治疗加成里如果已经算进去就别开）。<b>对已有配置</b>：开着这两条、击破特攻没到上限的，治疗量变少到按击破特攻算的值。</li>"""
record = """2026-12-03（差异清单第 87 批）：tv 213（tools/fix213.py）。hbup 认 srcS；朱燎、崭新配方按击破特攻。"""
F.finish('差异清单第 87 批（朱燎 / 崭新配方治疗加成按击破特攻）', log, record)
print('done tv', TV)
