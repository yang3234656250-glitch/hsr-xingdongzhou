"""tv 286（2026-12-06）：差异清单第 159 批（光锥 1 条 + 遗器 3 条）
- 焚影（20021）“装备者首次召唤忆灵时，恢复 #1 点战技点，并恢复自身 #2 点能量”：以前两条 t start 默认关（假设进战就召唤），
  改 t smOn + first（每场 1 次）+ 新字段 smm（smMem：只在登场的是忆灵时触发），默认开。影响行动轴（能量、战技点）。
- 骇域漫游的信使（114）4 件“当装备者对我方目标施放终结技时，我方全体速度提高 12%，持续 1 回合，该效果无法叠加”：
  以前 spd t ult tg allies d 1（攻击敌人的终结技也给、按装备者回合计、两人穿会叠成 24%），
  改：upk（终结技有我方目标才算，同钟表匠 118）、cnt own（按各自回合）、bk r114 + gk（加速也支持 gk：增益键不带施放者，同组只有一个）。
- 重循苦旅的司铎（121）4 件“对我方单体目标施放战技或终结技时，使技能目标的暴击伤害提高 18%，持续 2 回合，该效果最多叠加 2 次”：
  战技那条 $ally → skpick，两条都加 sat（这次战技 / 终结技对我方单体施放才生效，tv 194）。只影响伤害。
- 戍卫风雪的铁卫（106）2 件“受到伤害降低 8%”：以前 p2 没有效果，加 dbuf dr 8 t start tg self（开了敌人伤害时影响我方生命值）。
新字段：DB 缩写 smm → 效果字段 smMem（smOn 只在登场的召唤物是忆灵 sm.mem 时触发；没有就是旧行为）；
spd 效果认 gk（加速增益键 = "g:" + bk，不按施放者分；没有就是旧行为）。

用法：python3 tools/fix286.py index.html <官方 json 目录>
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 286
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
RS = json.load(open(os.path.join(sys.argv[2], 'relic_sets.json'), encoding='utf-8'))
assert '装备者首次召唤忆灵时，恢复#1[i]点战技点，并恢复自身#2[i]点能量。' in R['20021']['desc']
assert [p[0] for p in R['20021']['params']] == [1] * 5
v20021 = [p[1] for p in R['20021']['params']]; assert v20021 == [12, 14, 16, 18, 20]
assert RS['114']['desc'][1] == '当装备者对我方目标施放终结技时，我方全体速度提高12%，持续1回合，该效果无法叠加。'
assert RS['121']['desc'][1] == '对我方单体目标施放战技或终结技时，使技能目标的暴击伤害提高18%，持续2回合，该效果最多叠加2次。'
assert RS['106']['desc'][0] == '受到伤害降低8%。'

L = {l['id']: l for l in F.DB['lcs']}; RL = {r['id']: r for r in F.DB['relics']}
# 新缩写没被用过
assert 'x.smm' not in F.s and 'smMem' not in F.s

old = L[20021]['eff']
assert [e['n'] for e in old] == ['美化（假设进战首次召唤忆灵）', '美化：首次召唤忆灵时 +1 战技点'] and all(e['t'] == 'start' and e.get('off') for e in old)
L[20021]['eff'] = [
    {'y': 'sp', 't': 'smOn', 'tg': 'self', 'v': 1, 'first': 1, 'smm': 1, 'n': '美化：首次召唤忆灵时恢复 1 点战技点（每场 1 次）'},
    {'y': 'energy', 'm': 'er', 't': 'smOn', 'tg': 'self', 'v': v20021, 'first': 1, 'smm': 1, 'n': '美化：首次召唤忆灵时恢复自身能量（每场 1 次）'}]

p4 = RL[114]['p4']['eff']
assert len(p4) == 1 and p4[0]['n'] == '骇域漫游的信使4件' and p4[0]['t'] == 'ult' and p4[0]['tg'] == 'allies' and p4[0]['v'] == 12 and p4[0]['d'] == 1
RL[114]['p4']['eff'] = [{'y': 'spd', 'm': 'pct', 't': 'ult', 'tg': 'allies', 'v': 12, 'd': 1, 'cnt': 'own', 'upk': 1, 'gk': 1, 'bk': 'r114',
                         'n': '4件：对我方目标施放终结技时我方全体速度提高 12%，持续 1 回合（按各自回合；终结技有我方目标的效果才算；无法叠加）'}]

p4 = RL[121]['p4']['eff']
assert [e['t'] for e in p4] == ['skill', 'ult'] and p4[0]['tg'] == '$ally' and p4[1]['tg'] == 'ultpick'
O121 = [e['n'] for e in p4]
RL[121]['p4']['eff'] = [
    {'y': 'dbuf', 't': 'skill', 'tg': 'skpick', 'sat': 1, 'm': 'cd', 'v': 18, 'st': 2, 'd': 2, 'bk': 'r',
     'n': '4件：对我方单体施放战技时，战技目标暴击伤害提高 18%，最多 2 层，持续 2 回合（目标 = 卡片“每次战技目标”；战技不对我方单体施放时不生效）'},
    {'y': 'dbuf', 't': 'ult', 'tg': 'ultpick', 'sat': 1, 'm': 'cd', 'v': 18, 'st': 2, 'd': 2, 'bk': 'r',
     'n': '4件：对我方单体施放终结技时，终结技目标同样叠加（终结技不对我方单体施放时不生效）'}]
N121 = [e['n'] for e in RL[121]['p4']['eff']]

assert RL[106]['p2']['eff'] == []
RL[106]['p2']['eff'] = [{'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'dr', 'v': 8, 'd': 0, 'bk': 'r106',
                         'n': '2件：受到的伤害降低 8%（开了敌人伤害时影响我方生命值）'}]

# 引擎：smMem、spd 的 gk
F.rep('      if (x.first) e.first = true;  // 每场战斗只生效一次（首次战技后回战技点：忘归人、同谐主 1 魂）\n',
      '      if (x.first) e.first = true;  // 每场战斗只生效一次（首次战技后回战技点：忘归人、同谐主 1 魂）\n'
      '      if (x.smm) e.smMem = 1;   // 召唤物登场时（smOn）只在登场的是忆灵时触发（焚影，tv 286）\n')
F.rep('for (const e of fx(o, "smOn")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key))) apply(e, o, o.color);',
      'for (const e of fx(o, "smOn")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key)) && (!e.smMem || u.sm.mem)) apply(e, o, o.color);')
F.rep('          const key = (kSrc ? kSrc.id : "ev") + ":" + (eff.bk || eff.id);\n          const old = tg.buffs.find(b => b.key === key), oldN = old ? old.n || 1 : 0;',
      '          const key = (eff.gk ? "g" : kSrc ? kSrc.id : "ev") + ":" + (eff.bk || eff.id);   // gk：该效果无法叠加（键不带施放者，骇域漫游的信使，tv 286）\n          const old = tg.buffs.find(b => b.key === key), oldN = old ? old.n || 1 : 0;')
F.rep('${e.first ? `<span class="hint">每场只生效一次</span>` : ""}',
      '${e.first ? `<span class="hint">每场只生效一次</span>` : ""}${e.smMem ? `<span class="hint">只算忆灵登场</span>` : ""}')

log = """<li><b>2026-12-06（差异清单第 159 批）：tv 286（tools/fix286.py）</b>。光锥 / 遗器按官方原文：① <b>焚影</b>“装备者首次召唤忆灵时，恢复 1 点战技点，并恢复自身 12～20 点能量”：以前两条都是战斗开始、默认关，改成召唤物登场时（只算忆灵，新字段 smMem）、每场 1 次、默认开；② <b>骇域漫游的信使</b> 4 件“当装备者对我方目标施放终结技时，我方全体速度提高 12%，持续 1 回合，该效果无法叠加”：以前攻击敌人的终结技也给、持续回合按装备者自己的回合算、两人穿会叠成 24%，改成终结技有我方目标才算（同机心戏梦的钟表匠）、按每个人各自的回合、同组只有一份（加速效果也支持 gk）；③ <b>重循苦旅的司铎</b> 4 件“对我方单体目标施放战技或终结技时，使技能目标的暴击伤害提高 18%”：战技那条以前给模板里的第一个队友，改成卡片“每次战技目标”，两条都要这次战技 / 终结技对我方单体施放才生效（只影响伤害）；④ <b>戍卫风雪的铁卫</b> 2 件“受到伤害降低 8%”以前没有，补上（开了敌人伤害时我方掉血少 8%）。<b>对已有配置</b>：装了焚影的角色首次召唤忆灵时多 1 个战技点和 12～20 能量（行动顺序可能变）；穿骇域漫游的信使的角色只有终结技对我方施放时才给全队加速、队友身上的加速按各自回合计；司铎原来给第一个队友的，迁移时记成“每次战技目标”的第 1 次；铁卫只影响开了敌人伤害时的生命值。</li>"""
record = """2026-12-06（差异清单第 159 批）：tv 286（tools/fix286.py）。焚影 smOn + first + smm；骇域漫游的信使 upk + cnt own + gk；重循苦旅的司铎 skpick + sat；戍卫风雪的铁卫 2 件 dr 8。"""
F.finish('差异清单第 159 批（焚影、骇域漫游的信使、重循苦旅的司铎、戍卫风雪的铁卫）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
O114 = '骇域漫游的信使4件'
js = (f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); '
      'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const R4 = u.r4 ? [u.rA] : [], RS = [u.rA, u.rB, u.rP]; '
      'if (!(+u.lc === 20021 || R4.includes(114) || R4.includes(121) || RS.includes(106))) continue; '
      'const ef = u.effects || [], was = n => ef.find(e => e.eq === "rA" && e.note === n); '
      f'const o114 = was({json.dumps(O114, ensure_ascii=False)}), o121 = {json.dumps(O121, ensure_ascii=False)}.map(was); '
      'const st0 = o121[0] && o121[0].target, pk = st0 && st0 !== "skpick" && s.units.some(x => x.id === st0 && x !== u) ? st0 : null; '
      'applyEquip(u); const now = n => u.effects.find(e => e.eq === "rA" && e.note === n); '
      f'if (o114 && o114.off) {{ const z = now({json.dumps(RL[114]["p4"]["eff"][0]["n"], ensure_ascii=False)}); if (z) z.off = true; }} '
      f'{json.dumps(N121, ensure_ascii=False)}.forEach((n, i) => {{ if (o121[i] && o121[i].off) {{ const z = now(n); if (z) z.off = true; }} }}); '
      'if (pk && R4.includes(121) && !(Array.isArray(u.skTargets) && u.skTargets[0])) u.skTargets = [pk]; } '
      '} finally { S = keep; } }')
s = s.replace(a0, js)
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
