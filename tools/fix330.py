"""tv 330（2026-12-11）：差异清单第 198 批（位面饰品 2 件 / 按能量上限超出部分）
- 亚空异容所（330）“当装备者的速度大于等于145时，进入战斗后使我方全体击破特攻提高18%，该效果无法叠加”：加 gk（键不带施放者，两人都穿只算一份）。
- 奇想蕉乐园（318）“当存在装备者召唤的目标时，暴击伤害额外提高32%”：以前只在 smOn（召唤物登场）给，开局就在场的账账 / 神君不走 summonOn，
  所以托帕 / 景元穿时从来没有；任一召唤物离场就清掉。改成 t start 或 smOn + 新的 smIn 值 "ain"（装备者有任一召唤物在场，不限忆灵，
  不算倒计时），离场那条改 smIn "aout"（装备者的召唤物都不在场才清）。
- 寰宇生研院（328）等按“能量上限超出部分”的增益（ove → ovE）：模拟两处用 eCfg(tg).maxE（开大所需）改成 eTop(tg)（原文的“能量上限”，
  tv 326 起绯英 480）。受影响：328、邂逅于下一个花季（23058，充能效率，影响行动轴）、片刻，留在眼底（23018）、今日亦是和平的一日（21034）、
  吉尔伽美什王霸的竞逐；只有带 eTop 的卡（目前只有绯英）结果会变。
用法：python3 tools/fix330.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 330
F = Fix(sys.argv[1], TV, sys.argv[2])
RS = json.load(open(os.path.join(sys.argv[2], 'relic_sets.json'), encoding='utf-8'))
assert RS['318']['desc'][0] == '使装备者的暴击伤害提高16%，当存在装备者召唤的目标时，暴击伤害额外提高32%。'
assert RS['328']['desc'][0] == '进入战斗时，若装备者能量上限大于等于200点，每超过1点使装备者造成的伤害提高0.2%，最多提高32%。'
assert RS['330']['desc'][0] == '使装备者的速度提高6%，当装备者的速度大于等于145时，进入战斗后使我方全体击破特攻提高18%，该效果无法叠加。'
LR = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
assert '装备者的能量上限大于#5[i]时，每超出10点能量上限' in LR['23058']['desc']
assert '根据装备者的能量上限' in LR['23018']['desc'] and '根据装备者的能量上限' in LR['21034']['desc']

RL = {r['id']: r for r in F.DB['relics']}
KEEP = {}

E = RL[330]['p2']['eff']; assert len(E) == 1 and E[0]['bk'] == 'r330' and E[0]['tg'] == 'team' and not E[0].get('gk')
o = E[0]['n']; E[0]['gk'] = 1
E[0]['n'] = '2件：装备者速度 ≥145 时，进入战斗后我方全体击破特攻提高 18%（无法叠加：几个人穿也只算一份）'
KEEP[('rP', o)] = [E[0]['n']]
assert not any(r['id'] != 330 and any(e.get('bk') == 'r330' for e in (r.get('p2') or {}).get('eff', []) + (r.get('p4') or {}).get('eff', [])) for r in F.DB['relics'])

E = RL[318]['p2']['eff']; assert [(e['t'], e['v']) for e in E] == [('smOn', 32), ('smEnd', 0)]
o0, o1 = E[0]['n'], E[1]['n']
E[0].update(t='start', o='smOn', si='ain', n='2件：存在装备者召唤的目标时暴击伤害额外提高 32%（战斗开始时已在场或之后登场都算；倒计时不算）')
E[1].update(si='aout', n='2件：装备者召唤的目标都离场时，额外暴伤取消')
KEEP[('rP', o0)] = [E[0]['n']]; KEEP[('rP', o1)] = [E[1]['n']]

# ---- 引擎 ----
F.rep('      if (eff.smIn && src) { const has = U.some(u => u.sm && u.sm.owner === src.id && u.sm.mem && !u.gone); if ((eff.smIn === "in") !== has) return; }   // 自己的忆灵在场 / 都不在场\n',
      '      if (eff.smIn && src) { const aS = eff.smIn === "ain" || eff.smIn === "aout", has = U.some(u => u.sm && u.sm.owner === src.id && (aS ? !u.sm.cd : u.sm.mem) && !u.gone); if ((eff.smIn === "in" || eff.smIn === "ain") !== has) return; }   // 自己的忆灵在场 / 都不在场；ain / aout = 任一召唤物（不限忆灵、不算倒计时，tv 330）\n')
F.rep('${opt([["", "不限"], ["in", "在场"], ["out", "都不在场"]], e.smIn || "")}',
      '${opt([["", "不限"], ["in", "在场"], ["out", "都不在场"], ["ain", "任一召唤物在场"], ["aout", "召唤物都不在场"]], e.smIn || "")}')
F.rep('Math.max(0, eCfg(tg).maxE - num(eff.ovE[0]))', 'Math.max(0, eTop(tg) - num(eff.ovE[0]))', 4)

log = """<li><b>2026-12-11（差异清单第 198 批）：tv 330（tools/fix330.py）</b>。按官方原文：① <b>亚空异容所</b> 2 件“进入战斗后使我方全体击破特攻提高 18%，该效果无法叠加”：以前两人都穿叠成 36%，现在只算一份（只影响击破伤害显示）。② <b>奇想蕉乐园</b> 2 件“当存在装备者召唤的目标时，暴击伤害额外提高 32%”：以前只在召唤物登场时给，开局就在场的账账 / 神君不算登场，托帕 / 景元穿时 32% 从来没有；任一召唤物离场就清掉。现在战斗开始时和召唤物登场时都按“装备者有召唤物在场”判断（不限忆灵，倒计时不算），召唤物全部离场才取消；效果条件“自己的忆灵”下拉多了“任一召唤物在场 / 召唤物都不在场”（只影响伤害）。③ <b>按“能量上限超出部分”算的增益</b>（寰宇生研院 2 件、邂逅于下一个花季、片刻，留在眼底、今日亦是和平的一日、吉尔伽美什王霸的竞逐）以前按开大所需能量算，现在按原文的“能量上限”（tv 326 的绯英：上限 480、开大 240）：绯英穿寰宇生研院增伤 8% → 32%、穿邂逅于下一个花季额外充能效率 3.6% → 10.8%（<b>会影响绯英的能量和开大时机</b>）。其他角色能量上限等于开大所需，不变。<b>对已有配置</b>：穿这两套遗器的卡重建遗器效果，旧效果关着的新效果也关着；行动顺序只有绯英穿邂逅于下一个花季时会变。</li>"""
record = "2026-12-11（差异清单第 198 批）：tv 330（tools/fix330.py）。330 gk；318 start|smOn + smIn ain / smEnd aout；ove 用 eTop。"
F.finish('差异清单第 198 批（亚空异容所 / 奇想蕉乐园 / 能量上限超出部分按 eTop）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
K = [[k[0], k[1], v] for k, v in KEEP.items()]
s = s.replace(a0, a0[:-1] + (' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; '
    'if (![318, 330].includes(+u.rP)) continue; '
    f'const K = {json.dumps(K, ensure_ascii=False)}, off = K.filter(([q, n]) => (u.effects || []).some(e => e.eq === q && e.note === n && e.off)); '
    'applyEquip(u); for (const [q, n, M] of off) for (const m of M) { const z = u.effects.find(e => e.eq === q && e.note === m); if (z) z.off = true; } } }'))
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
