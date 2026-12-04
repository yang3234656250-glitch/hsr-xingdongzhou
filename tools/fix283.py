"""tv 283（2026-12-04）：差异清单第 157 批（光锥 4 条）
- 过往未来（21025）“当装备者施放战技后，使下一个行动的我方其他目标造成的伤害提高 #1%，持续 #2 回合”：以前 tg others（全体队友），改 tg nxt（同但战斗还未结束 tv 252）。
- 我们是地火（21023）“战斗开始时，使我方全体受到的伤害降低 #2%，持续 #3 回合”：以前没有，加 dbuf start allies dr d 5（tg allies：drOf 只看单位自己身上的增益，TEAM0 的不算；写法同砂金秘技）。
- 朗道的选择（21009）“使装备者受到攻击的概率提高，同时受到的伤害降低 #2%”：以前没有，加 dbuf start self dr（受到攻击的概率提高仍没做，见二类）。
- 唯有沉默（21003）“当场上的敌方目标数量小于等于 2 时，装备者的暴击率提高 #2%”：以前常驻（敌人多时让用户自己关），
  加伤害增益条件 ec.enLe = 出手时场上在场的敌人数 ≤ N 才生效（没放敌人卡按 1 个）。

用法：python3 tools/fix283.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 283
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
pc = lambda lid, k: [round(R[lid]['params'][i][k] * 100, 2) for i in range(5)]
assert '使下一个行动的我方其他目标造成的伤害提高#1[i]%，持续#2[i]回合' in R['21025']['desc'] and R['21025']['params'][0][1] == 1
assert '战斗开始时，使我方全体受到的伤害降低#2[i]%，持续#3[i]回合' in R['21023']['desc'] and all(p[2] == 5 for p in R['21023']['params'])
assert '使装备者受到攻击的概率提高，同时受到的伤害降低#2[i]%' in R['21009']['desc']
assert '当场上的敌方目标数量小于等于2时，装备者的暴击率提高#2[i]%' in R['21003']['desc']
L = {l['id']: l for l in F.DB['lcs']}

# 过往未来
e = [x for x in L[21025]['eff'] if x['y'] == 'dbuf'][0]
assert e['tg'] == 'others' and e['v'] == pc('21025', 0)
e['tg'] = 'nxt'; e['n'] = '光锥：施放战技后下一个行动的我方其他目标伤害提高，持续 1 回合（按施放时行动序列上最先行动的队友）'

# 我们是地火
L[21023]['eff'].append({'y': 'dbuf', 't': 'start', 'tg': 'allies', 'm': 'dr', 'v': pc('21023', 1), 'd': 5, 'bk': 'lcdr',
                        'n': '泪中人：战斗开始时我方全体受到的伤害降低，持续 5 回合（开了敌人伤害时影响我方生命值）'})

# 朗道的选择
assert not L[21009]['eff']
L[21009]['eff'].append({'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'dr', 'v': pc('21009', 1), 'd': 0, 'bk': 'lc',
                        'n': '时光如梭：装备者受到的伤害降低（“受到攻击的概率提高”没做）'})

# 唯有沉默
e = [x for x in L[21003]['eff'] if x['y'] == 'dbuf' and x['m'] == 'cr'][0]
assert e['v'] == pc('21003', 1)
e['ec'] = {'enLe': 2}; e['n'] = '光锥：场上敌方目标 ≤2 个时暴击率提高（出手时按场上在场的敌人数，没放敌人卡按 1 个）'

F.rep('      if (c.enN != null) { const n = U.filter(z => z.kind === "enemy" && !z.gone).length || 1; f0 *= Math.min(num(c.enN), n); }',
      '      if (c.enN != null) { const n = U.filter(z => z.kind === "enemy" && !z.gone).length || 1; f0 *= Math.min(num(c.enN), n); }\n'
      '      if (c.enLe != null && (U.filter(z => z.kind === "enemy" && !z.gone).length || 1) > num(c.enLe)) return 0;   // 场上敌人数 ≤N 才生效（唯有沉默，tv 283）')
F.rep('    if (c.enN != null) L.push(`按场上敌人数（最多 ${c.enN} 个）`);',
      '    if (c.enN != null) L.push(`按场上敌人数（最多 ${c.enN} 个）`);\n    if (c.enLe != null) L.push(`场上敌人 ≤${c.enLe} 个时`);')

log = """<li><b>2026-12-04（差异清单第 157 批）：tv 283（tools/fix283.py）</b>。光锥按官方原文：① 过往未来“施放战技后，下一个行动的我方其他目标伤害提高 16%～32%，持续 1 回合”：只给施放时行动序列上最先行动的队友（以前给所有队友）；② 我们是地火“战斗开始时我方全体受到的伤害降低 8%～16%，持续 5 回合”（以前没有）；③ 朗道的选择“受到的伤害降低 16%～24%”（以前没有；受到攻击的概率提高仍没做）；④ 唯有沉默“场上敌方目标数量 ≤2 时暴击率提高 12%～24%”：出手时按场上在场的敌人数自动判断（新伤害增益条件“场上敌人 ≤N 个时”，以前常驻、要自己关）。<b>对已有配置</b>：行动顺序不变；装备过往未来的队伍伤害变低、唯有沉默在 3 个以上敌人时不再加暴击率；我们是地火 / 朗道的选择只在开了敌人伤害时影响我方生命值。</li>"""
record = """2026-12-04（差异清单第 157 批）：tv 283（tools/fix283.py）。过往未来 nxt；我们是地火 / 朗道的选择减伤；唯有沉默 ec.enLe。"""
F.finish('差异清单第 157 批（过往未来、我们是地火、朗道的选择、唯有沉默）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [21025, 21023, 21009, 21003].includes(+u.lc)) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
