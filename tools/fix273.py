"""tv 273（2026-12-03）：差异清单第 147 批
让告别，更美一些（23040）“装备者或装备者的忆灵在自身回合内损失生命值时，装备者获得【冥花】”：以前不区分是谁的回合。
新字段 otn（e.ownTurn）：事件对象（损失生命值的）就是当前行动记录的行动者（curRec.uid）时才生效。两条【冥花】加 otn。

用法：python3 tools/fix273.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 273
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23040']
assert '在自身回合内损失生命值时' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
for e in L[23040]['eff']:
    if e.get('bk') == 'ming':
        e['otn'] = 1; e['n'] = e['n'].replace('（原文“在自身回合内”，这里不区分）', '（在自己的回合内）')
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.otn) e.ownTurn = 1;')
F.rep('      if (eff.fromE && !hlE) return;', '      if (eff.ownTurn && !(evTarget && curRec && curRec.uid === evTarget.id)) return;   // 事件对象在自己的回合内（让告别，更美一些，tv 273）\n      if (eff.fromE && !hlE) return;')
log = """<li><b>2026-12-03（差异清单第 147 批）：tv 273（tools/fix273.py）</b>。光锥让告别，更美一些【冥花】：只在装备者或其忆灵自己的回合内损失生命值时获得（以前敌人攻击、队友消耗生命值也给）。<b>对已有配置</b>：开了敌人伤害、或队友会消耗装备者生命值的队伍，【冥花】少一些。</li>"""
record = """2026-12-03（差异清单第 147 批）：tv 273（tools/fix273.py）。字段 otn（ownTurn）；让告别，更美一些。"""
F.finish('差异清单第 147 批（让告别，更美一些）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23040) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
