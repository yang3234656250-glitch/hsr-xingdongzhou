"""tv 278（2026-12-03）：差异清单第 152 批
梦应归于何处（23025）“当装备者对敌方目标造成击破伤害时，使敌方陷入【溃败】状态”：以前只在装备者击破弱点时（t break + bby），
装备者用 brkd 造成的击破伤害（波提欧天赋对已破韧目标、阮•梅天赋……）不施加 / 刷新【溃败】。
新字段 bkd1（e.brkDmg）：装备者造成 brkd 击破伤害时，也对这个敌人（事件对象）触发一次这条 break 效果（brkBy = 装备者）。光锥两条加 bkd1。

用法：python3 tools/fix278.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 278
F = Fix(sys.argv[1], TV, sys.argv[2])
L = {l['id']: l for l in F.DB['lcs']}
for e in L[23025]['eff']:
    assert e['t'] == 'break'
    e['bkd1'] = 1
L[23025]['eff'][0]['n'] = '光锥【溃败】：装备者击破弱点或造成击破伤害时目标速度降低 20%，持续 2 回合'
F.rep('if (x.bby) e.brkSelf = 1;', 'if (x.bby) e.brkSelf = 1; if (x.bkd1) e.brkDmg = 1;')
F.rep('          addLog(`${src.name} 对 ${tg.name} 造成 ${fmt(vv, 1)}% ${wl}属性击破伤害的击破伤害`, false, srcColor); log[log.length - 1].dd = [r];\n',
      '          addLog(`${src.name} 对 ${tg.name} 造成 ${fmt(vv, 1)}% ${wl}属性击破伤害的击破伤害`, false, srcColor); log[log.length - 1].dd = [r];\n'
      '          { const ev0 = evTarget, pb = brkBy; evTarget = tg; brkBy = own.id; try { for (const e2 of fx(own, "break")) if (e2.brkDmg) apply(e2, own, own.color); } finally { evTarget = ev0; brkBy = pb; } }   // 造成击破伤害时也触发（梦应归于何处，tv 278）\n')
log = """<li><b>2026-12-03（差异清单第 152 批）：tv 278（tools/fix278.py）</b>。光锥梦应归于何处【溃败】：装备者造成击破伤害时（波提欧天赋、阮•梅天赋等对已破韧目标的击破伤害）也施加 / 刷新【溃败】（减速 20%），以前只在击破弱点时。<b>对已有配置</b>：装备这把光锥的超击破 / 击破伤害角色，敌人减速更久（影响行动轴）。</li>"""
record = """2026-12-03（差异清单第 152 批）：tv 278（tools/fix278.py）。字段 bkd1；梦应归于何处。"""
F.finish('差异清单第 152 批（梦应归于何处）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23025) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
