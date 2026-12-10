"""tv 329（2026-12-10）：差异清单第 197 批（位面饰品 2 件按官方原文）
- 永恒之地翁法罗斯（323）“装备者的忆灵在场时，我方全体速度提高8%，该效果无法叠加”：新字段 DB `nsg` → 效果字段 `spNg`
  （加速增益记 b.ng = bk，spdOf 里同一组只取数值最大的一条，各个施放者的增益各自挂上 / 移除）。以前两人都穿时叠成 16%（影响行动轴）。
  另一半“之后才登场的忆灵 / 召唤物没有这个加速”没做。
- 千星荟萃之城（326）“当敌方目标被消灭时，我方全体在本场战斗中暴击伤害提高12%，该效果无法叠加”：ew any（任何人消灭都算）+ gk（两人穿只算一份），bk r2 → r326。
- 零号关卡朋克洛德（325）“战斗中欢愉度首次达到40%/80%时，使装备者暴击伤害提高20%/32%”：拆成 ≥40% 20% / ≥80% 再 +12%（共 32%）两档，
  用 mel（战斗中的欢愉度）在战斗开始、自己每回合开始、施放终结技 / 欢愉技时判断，达到后一直保留（d 0）；默认开（以前一条 32% 默认关）。
- 坠星启航地（327）“进入战斗时，若装备者与另一名队友均为开拓同行角色，使装备者的暴击伤害提高32%”：新字段 DB `pjt` → 效果字段 `trlCo`
  （装备者是开拓同行角色、队里另有一名开拓同行角色才生效；名单 = 姬子•启行助战技的 SUPCJ + SUPJP（攻略站，用户确认过）+ 姬子•启行 1510
  （官方 151022 / 1510102 原文“姬子•启行外的开拓同行角色”说明她自己也是））；默认开（以前默认关、手动开）。
用法：python3 tools/fix329.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 329
F = Fix(sys.argv[1], TV, sys.argv[2])
RS = json.load(open(os.path.join(sys.argv[2], 'relic_sets.json'), encoding='utf-8'))
assert RS['323']['desc'][0] == '使装备者的暴击率提高8%。装备者的忆灵在场时，我方全体速度提高8%，该效果无法叠加。'
assert RS['325']['desc'][0] == '使装备者的欢愉度提高8%。战斗中欢愉度首次达到40%/80%时，使装备者暴击伤害提高20%/32%。'
assert RS['326']['desc'][0] == '装备者施放追加攻击时，攻击力提高24%，持续2回合。当敌方目标被消灭时，我方全体在本场战斗中暴击伤害提高12%，该效果无法叠加。'
assert RS['327']['desc'][0] == '使装备者的暴击率提高8%。进入战斗时，若装备者与另一名队友均为开拓同行角色，使装备者的暴击伤害提高32%。'
SK = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
TR = json.load(open(os.path.join(sys.argv[2], 'character_skill_trees.json'), encoding='utf-8'))
assert '姬子•启行外的开拓同行角色' in SK['151022']['desc'] and '除姬子•启行外的开拓同行角色' in TR['1510102']['desc']

RL = {r['id']: r for r in F.DB['relics']}
KEEP = {}

E = RL[323]['p2']['eff']; assert [(e['y'], e['t'], e['bk'], e['v']) for e in E] == [('spd', 'start', 'r323', 8), ('spd', 'smEnd', 'r323', 0)]
o = E[0]['n']; E[0]['nsg'] = 1; E[0]['n'] = '2件：装备者的忆灵在场时我方全体速度 +8%（无法叠加：几个人穿也只算一份）'; KEEP[('rP', o)] = [E[0]['n']]
o = E[1]['n']; E[1]['n'] = '2件：装备者的忆灵都不在场时这个加速结束（别人穿的那份不受影响）'; KEEP[('rP', o)] = [E[1]['n']]

E = RL[326]['p2']['eff']; assert E[1]['t'] == 'kill' and E[1]['tg'] == 'team' and E[1]['bk'] == 'r2' and not E[1].get('ew')
o = E[1]['n']; E[1].update(ew='any', gk=1, bk='r326')
E[1]['n'] = '2件：敌方目标被消灭时（不限谁消灭）我方全体本场暴击伤害提高 12%，无法叠加（开了“我方伤害扣敌人生命值”才会有消灭）'
KEEP[('rP', o)] = [E[1]['n']]
assert not any(r['id'] != 326 and any(e.get('bk') == 'r326' for e in (r.get('p2') or {}).get('eff', []) + (r.get('p4') or {}).get('eff', [])) for r in F.DB['relics'])

E = RL[325]['p2']['eff']; assert len(E) == 1 and E[0]['v'] == 32 and E[0].get('off')
T = [('start', None, '战斗开始时'), ('turn', None, '自己回合开始时'), ('ult', 'aha', '施放终结技 / 欢愉技时')]
new = []
for th, v, bk, nm in ((40, 20, 'r325a', '欢愉度首次达到 40% 时暴击伤害提高 20%'), (80, 12, 'r325b', '欢愉度首次达到 80% 时暴击伤害改为 32%（再 +12%）')):
    for t, oo, when in T:
        e = {'y': 'dbuf', 't': t, 'tg': 'self', 'm': 'cd', 'v': v, 'd': 0, 'bk': bk, 'mel': th,
             'n': f'2件：{nm}（{when}按战斗中的欢愉度判断，达到后一直保留）'}
        if oo: e['o'] = oo
        new.append(e)
RL[325]['p2']['eff'] = new

E = RL[327]['p2']['eff']; assert len(E) == 1 and E[0].get('off') and E[0]['t'] == 'start'
E[0].pop('off'); E[0]['pjt'] = 1
E[0]['n'] = '2件：进入战斗时装备者和另一名队友都是开拓同行角色时暴击伤害提高 32%（按队伍自动判断，名单同姬子•启行的开拓同行角色 + 姬子•启行）'

# ---- 引擎 ----
F.rep('      if (x.na1) e.notA1 = 1;\n',
      '      if (x.na1) e.notA1 = 1;\n'
      '      if (x.nsg) e.spNg = 1;   // 加速“该效果无法叠加”：同一组只取最大的一条（永恒之地翁法罗斯，tv 329）\n'
      '      if (x.pjt) e.trlCo = 1;   // 装备者与另一名队友均为开拓同行角色（坠星启航地，tv 329）\n')
F.rep('      if (eff.mel && src && elBattle(src) < num(eff.mel)) return;   // 装备者卡片欢愉度门槛\n',
      '      if (eff.mel && src && elBattle(src) < num(eff.mel)) return;   // 装备者卡片欢愉度门槛\n'
      '      if (eff.trlCo && src) { const TL = [...SUPCJ, ...SUPJP, "1510"], tid = z => String((tplOf(ownerOf(z) || z) || {}).id || ""), me = ownerOf(src) || src;   // 开拓同行角色（tv 329）\n'
      '        if (!TL.includes(tid(me)) || !U.some(z => z !== me && z.kind === "ally" && !z.sm && TL.includes(tid(z)))) return; }\n')
F.rep('      for (const b of u.buffs) if (!b.kind && !(b.hpGE && !hpOk(u, b.hpGE))) b.mode === "pct" ? (pct += b.v) : (flat += b.v);   // hpGE：当前生命值够才算（遐蝶倒置的火炬）\n',
      '      const NG = {};   // b.ng：该效果无法叠加，同一组只取最大的（tv 329）\n'
      '      for (const b of u.buffs) if (!b.kind && !(b.hpGE && !hpOk(u, b.hpGE))) { if (b.ng) { const k = b.ng + "|" + b.mode; if (!(k in NG) || b.v > NG[k].v) NG[k] = b; continue; } b.mode === "pct" ? (pct += b.v) : (flat += b.v); }   // hpGE：当前生命值够才算（遐蝶倒置的火炬）\n'
      '      for (const b of Object.values(NG)) b.mode === "pct" ? (pct += b.v) : (flat += b.v);\n')
F.rep('          const hg = num(eff.hpGE) > 0 ? { hpGE: num(eff.hpGE) } : {};\n',
      '          const hg = num(eff.hpGE) > 0 ? { hpGE: num(eff.hpGE) } : {};\n'
      '          if (eff.spNg) hg.ng = String(eff.bk || eff.id);   // 无法叠加的加速组（tv 329）\n')
F.rep('${e.msLt ? `<span class="hint">速度＜${e.msLt}</span>` : ""}',
      '${e.msLt ? `<span class="hint">速度＜${e.msLt}</span>` : ""}${e.spNg ? `<span class="hint">无法叠加</span>` : ""}${e.trlCo ? `<span class="hint">需两名开拓同行角色</span>` : ""}')

log = """<li><b>2026-12-10（差异清单第 197 批）：tv 329（tools/fix329.py）</b>。位面饰品 2 件按官方原文：① <b>永恒之地翁法罗斯</b>“装备者的忆灵在场时，我方全体速度提高 8%，该效果无法叠加”：以前两人都穿时叠成 16%，现在同一组加速只算数值最大的一份（各人的那份各自在忆灵登场 / 离场时挂上 / 移除，一个人的忆灵离场不影响另一个人给的）；<b>影响行动轴</b>（只在两人都穿时）。“之后才登场的忆灵 / 召唤物没有这个加速”还没做。② <b>千星荟萃之城</b>“当敌方目标被消灭时，我方全体本场暴击伤害提高 12%，该效果无法叠加”：以前只算装备者自己消灭的、两人穿算两份，现在任何人消灭都算、只算一份。③ <b>零号关卡朋克洛德</b>“战斗中欢愉度首次达到 40% / 80% 时暴击伤害提高 20% / 32%”：以前一条 32% 默认关，现在拆成两档按战斗中的欢愉度（卡片 + 不带条件的欢愉度增益）在战斗开始、自己回合开始、施放终结技 / 欢愉技时判断，达到后一直保留，默认开。④ <b>坠星启航地</b>“装备者与另一名队友均为开拓同行角色时暴击伤害提高 32%”：以前默认关要手动开，现在按队伍自动判断（开拓同行角色名单同姬子•启行助战技那份，再加姬子•启行自己——官方原文“姬子•启行外的开拓同行角色”）。<b>对已有配置</b>：只有队里两人都穿翁法罗斯时行动顺序会变（全队加速从 16% 变回 8%）；其余只影响伤害。翁法罗斯 / 千星荟萃之城旧效果关着的新效果也关着；朋克洛德 / 坠星启航地按条件自动判断、默认开。</li>"""
record = "2026-12-10（差异清单第 197 批）：tv 329（tools/fix329.py）。323 spd nsg（spNg，spdOf 同组取最大）；326 ew any + gk；325 两档 mel（start / turn / ult|aha）；327 pjt（trlCo，开拓同行名单 + 1510）。"
F.finish('差异清单第 197 批（翁法罗斯 / 千星荟萃之城 / 朋克洛德 / 坠星启航地）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
K = [[k[0], k[1], v] for k, v in KEEP.items()]
s = s.replace(a0, a0[:-1] + (' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; '
    'if (![323, 325, 326, 327].includes(+u.rP)) continue; '
    f'const K = {json.dumps(K, ensure_ascii=False)}, off = K.filter(([q, n]) => (u.effects || []).some(e => e.eq === q && e.note === n && e.off)); '
    'applyEquip(u); for (const [q, n, M] of off) for (const m of M) { const z = u.effects.find(e => e.eq === q && e.note === m); if (z) z.off = true; } } }'))
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
