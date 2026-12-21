"""tv 353，差异清单第 215 批。python3 tools/fix353.py index.html <StarRailRes index_new/cn>"""
import sys
from fixlib import Fix

F = Fix(sys.argv[1], 353, sys.argv[2])
F.has('r:121506', '天赋的伤害提高效果额外提高10%')
assert F.prm('121504', 12)[:2] == [0.33, 2]
# 同一增益在引擎里分成互斥的三种范围，附加值必须沿用同一组触发和持续时间。
rank = F.eid(1215, 6)
old, = rank['eff']
assert old['v'] == 10 and old['ec'] == {'est': '承负'}
base = [e for e in F.C[1215]['eff'] if e.get('bk') in ('fe', 'fe2', 'fe3')]
assert [e['bk'] for e in base] == ['fe', 'fe2', 'fe3']
rank['eff'] = []
for e, label in zip(base, ['普攻、战技、终结技攻击【承负】目标时',
                           '触发天赋后 2 回合内对无【承负】目标',
                           '触发天赋后 2 回合内对【承负】目标的追击等其他伤害']):
    bonus = dict(e, v=old['v'], bk='e6_' + e['bk'], n='E6 六正：' + label + '，天赋增伤额外 +10%')
    del bonus['lv']
    rank['eff'].append(bonus)

# MAvatar_Jiaoqiu_00_Debuff_Ultra 监听施放技能。冻结仍结算持续伤害和自定义回合事件。
F.has('121803', '结界存在期间该效果最多触发6次')
eff, = [e for e in F.C[1218]['eff'] if e.get('t') == 'eturn']
assert eff['bk'] == 'jwd' and eff['dk'] == '烬煨'
F.rep('const fireAll = (key, tgt) => {', 'const fireAll = (key, tgt, frozenSkip = false) => {')
F.rep('for (const e of fx(u, key)) apply(e, u, u.color); }\n      finally { evTarget = prev; }',
      '''for (const e of fx(u, key)) {
        if (frozenSkip && e.bk === "jwd" && e.dk === "烬煨") continue;   // tv 353：未施放技能，不消耗结界次数
        apply(e, u, u.color);
      } }
      finally { evTarget = prev; }''')
F.rep('fireAll("eturn", actor);', 'fireAll("eturn", actor, rec.frz);')
F.finish('差异清单第 215 批（寒鸦六正、椒丘结界）',
         '<li><b>2026-12-21（差异清单第 215 批）tv 353</b>。寒鸦六魂【六正】按天赋的范围和持续时间额外增伤 10%，触发后两回合内换目标也享受合计 43%，未触发天赋的追击不再单独加 10%。椒丘结界在敌人施放技能时触发，冻结跳过回合时不叠【烬煨】也不扣结界次数，已有持续伤害照常结算。旧方案自动更新寒鸦星魂。冻结队伍的负面层数和伤害可能变化。</li>',
         '2026-12-21（差异清单第 215 批）tv 353（tools/fix353.py）。寒鸦 121506 额外 10% 跟随 121504 的三段互斥范围，12 级天赋 33%，持续 2 回合。椒丘结界按施放技能触发，冻结跳过时保留次数。')
# 旧版只有一个六正开关，关闭时三项都保持关闭。
from pathlib import Path
p = Path(F.P)
anchor = b'fixTpl(s, TPLFIX353);'
data = p.read_bytes()
assert data.count(anchor) == 1
p.write_bytes(data.replace(anchor, '''const disabled = s.units.filter(u => +u.tplId === 1215 && (u.effects || []).some(e => e.eq === "e6" && e.bk === "e6" && e.off));
    fixTpl(s, TPLFIX353);
    for (const u of disabled) for (const e of u.effects) if (e.eq === "e6" && /^e6_fe[23]?$/.test(e.bk)) e.off = true;'''.replace('\n', '\r\n' if b'\r\n' in data else '\n').encode()))
