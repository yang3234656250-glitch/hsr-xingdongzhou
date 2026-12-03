"""tv 244（2026-12-03）：差异清单第 118 批
符玄 E6（120806）“【穷观阵】开启时，会累计我方全体本场战斗中的已损失生命值。符玄施放终结技造成的伤害提高，提高数值等同于累计已损失生命值的200%……最高不超过符玄生命上限的120%，施放终结技后会清空”：
以前 XR e6 默认关、按满额 240%。模板新字段 x.tAcc = [状态, 上限占自己生命上限 %]：持有者有这个状态时，我方任意目标生命值降低（fireEv hpLoss 带数值）都累计到 u.tacc（封顶）；
开大时记到这次开大记录 um.tacc / um.hpm 并清零。XR 新字段 tacc：v × tacc / 生命上限（没有累计就不算）。e6 改 v 2、tacc、默认开。
（敌人打我方的伤害要开“敌人伤害扣我方生命值”才有数值。）

用法：python3 tools/fix244.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 244
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'character_ranks.json'), encoding='utf-8'))
assert '累计已损失生命值最高不超过符玄生命上限的120%' in R['120806']['desc']
c = F.C[1208]; c['x']['tAcc'] = ['穷观阵', 120]; F.touch(1208)
e6 = [r for r in F.XR['1208'] if r['k'] == 'e6'][0]
e6.pop('off', None); e6['v'] = [2.0]; e6['tacc'] = 1
e6['n'] = 'E6：终结技伤害 + 【穷观阵】期间累计我方已损失生命值的 200%（最多符玄生命上限 120%，开大后清空；开了敌人伤害或有烧血时才有数值）'
F.rep('      if (kind === "hpLoss" && tg && amt > 0) addLost(tg, amt);',
      '      if (kind === "hpLoss" && tg && amt > 0) addLost(tg, amt);\n'
      '      if (kind === "hpLoss" && tg && amt > 0) for (const z of U) { const A = z.kind === "ally" && !z.sm ? tx(z).tAcc : null; if (A && z.st && z.st[A[0]]) { const H = hpNow(z); z.tacc = Math.min(H != null ? H * num(A[1]) / 100 : Infinity, num(z.tacc) + amt); } }   // 符玄 6 魂：穷观阵期间累计我方已损失生命值（tv 244）')
F.rep('      { const L = tx(u).lossAcc, um = ultMarks[ultMarks.length - 1];',
      '      { const A = tx(u).tAcc, um = ultMarks[ultMarks.length - 1]; if (A && um && um.uid === u.id) { um.tacc = num(u.tacc); um.thm = hpNow(u); u.tacc = 0; } }   // 符玄 6 魂：这次开大用的累计值，开大后清空（tv 244）\n'
      '      { const L = tx(u).lossAcc, um = ultMarks[ultMarks.length - 1];')
F.rep('        if (r.e4add && num(o.eid) >= 4) v += r.e4add;', '        if (r.tacc) { const ta = num(rec.tacc), hm = num(rec.thm); if (!(ta > 0 && hm > 0)) continue; v *= ta / hm; }   // 按累计已损失生命值（符玄 6 魂，tv 244）\n        if (r.e4add && num(o.eid) >= 4) v += r.e4add;')
log = """<li><b>2026-12-03（差异清单第 118 批）：tv 244（tools/fix244.py）</b>。符玄 6 魂“【穷观阵】开启时累计我方全体已损失生命值，终结技伤害 + 累计值的 200%（最多符玄生命上限 120%，开大后清空）”按实际累计算、默认开（以前默认关、按满额）。敌人打我方的伤害要开“敌人伤害扣我方生命值”才有数值，烧血类的消耗也算。<b>对已有配置</b>：只影响伤害显示。</li>"""
record = """2026-12-03（差异清单第 118 批）：tv 244（tools/fix244.py）。x.tAcc、um.tacc、XR tacc；符玄 E6。"""
F.finish('差异清单第 118 批（符玄 6 魂累计）', log, record)
print('done tv', TV)
