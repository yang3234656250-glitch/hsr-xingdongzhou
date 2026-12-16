"""tv 348（2026-12-16，差异清单第 210 批，用户定）
1. 瓦尔特 E2「触发天赋时，瓦尔特恢复3点能量」：用户定按每段触发。官方配置 Avatar_Welt_00_Ability 的 PassiveSkill01 是 OnAfterHit：
   被击中的敌人处于减速 → 附加伤害 + ModifySPNew，每段各一次。新字段 slh（slowHit）= 数值 × 这次攻击打中减速敌人的次数：
   普攻 1 段（主目标）；战技 5 段 = 第 1 段主目标 + 其余 4 段随机、按在场敌人均分（tv 338 的用户规则）；终结技 = 开大前就处于减速的敌人数
   （原文“施放终结技后使敌方全体陷入【失重】”，官方配置也是先伤害后禁锢）。天赋附加伤害（XR tf）用同一个次数：cnt "slowH"。
2. 状态“持续 N 回合”什么时候减：
   官方 ConfigAbility 的修饰器字段 LifeStepMoment = "ModifierPhase1End" 是持有者回合开始减 1（藿藿禳命、缇宝 / 风堇 / 爻光结界……都有，和原文“每回合开始时减1”一致），
   没写的是回合结束减 1；LifeStepImmediately = true 的当回合就减，没写的“在自己回合里获得的，这个回合结束时不减”。
   实测佐证：《战斗必修》回合行动阶段与BUFF结算机制（game.xiaomi.com/viewpoint/1414251050_1686053246422_253）的 A 类 / B 类，B 类例子停云终结技正好带 LifeStepImmediately。
   引擎：回合结束减的状态，在持有者自己这个回合里获得的（bornT === turnSeq）这次不减；DB imm（stImm）= 当回合就减（白露终结技新挂的【生息】）。
   罗刹【结界】没有这两个字段 → 回合结束减、展开的回合不算。符玄 d 4 → 3、彦卿 d 2 → 1（以前用 +1 凑的，改回原文回合数，结果不变）。

用法：python3 tools/fix348.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 348
F = Fix(sys.argv[1], TV, sys.argv[2])


def mig(cid, pairs):
    fx = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})
    for old, n, trig in pairs:
        fx['drop'].append(old); fx['trig'][old] = trig; fx['map'][old] = n; fx['add'].append(n)


# ---------- 1. 瓦尔特 ----------
F.has('r:1100402', '触发天赋时，瓦尔特恢复#点能量')
F.has('1100404', '瓦尔特击中处于减速状态的敌方目标时，额外造成#次等同于瓦尔特#攻击力的虚数属性附加伤害')
F.has('1100402', '并额外造成#次伤害。每次伤害对敌方随机单体造成'); F.has('1100403', '施放终结技后使敌方全体陷入【失重】状态')
e2 = F.eid(1004, 2); assert len(e2['eff']) == 1
z = e2['eff'][0]; assert z['slowMin'] == 1 and z['v'] == 3 and z['t'] == 'atk'; OW = z['n']
z.pop('slowMin'); z['slh'] = 1
z['n'] = 'E2 星的凝聚：每触发 1 次天赋（每段攻击击中处于减速状态的敌人）恢复 3 点能量——战技 5 段最多 5 次（第 1 段主目标，其余随机段按在场敌人均分），终结技按开大前已经减速的敌人数'
NW = z['n']
r = [x for x in F.XR['1004'] if x['k'] == 'tf'][0]; assert r['cnt'] == {'b': 1, 's': 5, 'u': 'N'} and r['slowAny']
r.pop('slowAny'); r['cnt'] = 'slowH'
r['n'] = '天赋：每段攻击击中处于减速状态的敌人时，额外造成 1 次瓦尔特攻击力 100% 的附加伤害（5 魂 110%；战技 5 段，随机段按在场敌人均分；终结技按开大前已经减速的敌人数）'

# ---------- 2. 状态 ----------
F.has('120304', '结界效果持续#回合'); F.has('120802', '持续#回合'); F.has('121102', '') if '121102' in F.SK else None
a = F.eff(1203, '天赋：【白花之刻】达到 2 层时全部消耗'); assert a['d'] == 2 and 'ts' not in a; oa = a['n']
a['n'] = '天赋：【白花之刻】达到 2 层时全部消耗，展开结界，持续 2 回合（罗刹回合结束时 −1；在自己回合里展开的，这个回合不算）'
mig(1203, [(oa, a['n'], 'cnt')])
f = F.eff(1208, '战技：开启【穷观阵】'); assert f['d'] == 4; of = f['n']
f['d'] = 3; f['n'] = '战技：开启【穷观阵】，持续 3 回合（符玄回合结束时 −1，施放的这个回合不算）'
mig(1208, [(of, f['n'], 'skill')])
y = F.eff(1209, '战技：为彦卿附加【智剑连心】'); assert y['d'] == 2; oy = y['n']
y['d'] = 1; y['n'] = '战技：为彦卿附加【智剑连心】，持续 1 回合（彦卿回合结束时 −1，施放的这个回合不算）'
mig(1209, [(oy, y['n'], y['t'])])
b = F.eff(1211, '终结技：没有【生息】的我方目标获得【生息】'); assert b['d'] == 2 and b['y'] == 'state'; NB = b['n']
b['imm'] = 1; F.touch(1211)

# ---------- 引擎 ----------
F.rep('      if (x.slowMin) e.slowMin = 1;', '      if (x.slh) e.slowHit = 1;   // 数值 × 这次攻击打中减速敌人的次数（瓦尔特 E2，tv 348）\n      if (x.imm) e.stImm = 1;   // 状态：在持有者自己回合里获得时，这个回合结束就算 1 回合（官方 LifeStepImmediately，tv 348）\n      if (x.slowMin) e.slowMin = 1;')
F.rep('        if (s.tick === when && --s.left <= 0) endSt(u, k);',
      '        if (when === "end" && s.tick === "end" && s.bornT === turnSeq && !s.imm) continue;   // 在自己这个回合里获得的，这个回合结束时不减（罗刹结界、符玄穷观阵，tv 348）\n'
      '        if (s.tick === when && --s.left <= 0) endSt(u, k);')
F.rep('bornT: turnSeq, alv: eff.alv ? 1 : undefined }', 'bornT: turnSeq, imm: eff.stImm ? 1 : undefined, alv: eff.alv ? 1 : undefined }')
F.rep('      if (eff.perHit && !phIn) {', '      if (eff.slowHit) { const A = edbAll(), a = evTarget && evTarget.kind === "ally" ? evTarget : src, k = a && a.lastAct, um = k === "ult" ? ultMarks[ultMarks.length - 1] : null; const n = A ? slowHitN(k === "ult" ? "u" : k === "skill" || k === "fskill" ? "s" : "b", um && um.uid === (a && a.id) && um.slow0 ? um.slow0 : A.slow, A.ord) : 0; if (!(n > 0)) return; val *= n; }   // 每段打中减速敌人各触发一次（瓦尔特 E2，tv 348）\n      if (eff.perHit && !phIn) {')
F.rep('      if (HT && u === HT) jdSort(); ultMarks.push({ oc:', '      if (HT && u === HT) jdSort(); ultMarks.push({ slow0: (edbAll() || {}).slow, oc:')
F.rep('    const fuaHits = u => {', '    const slowHitN = slowHitsOf;\n    const fuaHits = u => {')
F.rep('  function riderDmg(u, e, rec, DB0, c) {',
      '  // 这次攻击打中减速敌人几次（瓦尔特天赋）：普攻 1 段；战技 5 段 = 第 1 段主目标 + 4 段随机（按在场敌人均分）；终结技每个敌人 1 次（tv 348）\n'
      '  function slowHitsOf(key, slow, ord) { if (!slow || !ord || !ord.length) return 0; const c = ord.filter(id => slow[id]).length, m = slow[ord[0]] ? 1 : 0; return key === "u" ? c : key === "s" ? m + 4 * c / ord.length : m; }\n'
      '  function riderDmg(u, e, rec, DB0, c) {')
F.rep('r.cnt === "hit" ? c.nAll + c.nAdj :', 'r.cnt === "slowH" ? slowHitsOf(e.key, (e.key === "u" && rec.slow0) || (rec.eAll || {}).slow, (rec.eAll || {}).ord) : r.cnt === "hit" ? c.nAll + c.nAdj :')
F.rep('opt([["end", "目标回合结束时 −1"], ["start", "目标回合开始时 −1"], ["chg", "按充能"], ["src",', 'opt([["end", "目标回合结束时 −1（自己回合里刚获得的这次不减）"], ["start", "目标回合开始时 −1"], ["chg", "按充能"], ["src",')

log = """<li><b>2026-12-16 白天（差异清单第 210 批）：tv 348（tools/fix348.py）</b>。① <b>瓦尔特 2 魂</b>“触发天赋时恢复 3 点能量”（用户定：每段都回）：官方技能配置也是每段击中减速敌人各触发一次。战技 5 段都打中减速敌人时 +15 能量（以前每次攻击只 +3）；几个敌人里只有一部分减速时，第 1 段看主目标、其余 4 段随机的按在场敌人均分；终结技按“开大前已经减速”的敌人数（原文【失重】是“施放终结技后”才挂，官方配置也是先伤害后禁锢）。天赋的附加伤害用同一个次数。② <b>“持续 N 回合”的状态什么时候减</b>：按官方技能配置确认——有 LifeStepMoment: ModifierPhase1End 标记的是回合<b>开始</b>减 1（藿藿禳命、缇宝 / 风堇 / 爻光 / 阮•梅结界……和页面原来一致），没有的是回合<b>结束</b>减 1；回合结束减的，<b>在自己这个回合里刚获得的，这个回合结束时不减</b>（少数标了 LifeStepImmediately 的例外，比如停云终结技、白露终结技的【生息】）。实测佐证：小米游戏社区《战斗必修》回合行动阶段与BUFF结算机制。<b>罗刹【结界】</b>没有标记，所以是回合结束减、展开的那个回合不算：战技展开的结界能用到之后第 2 个回合结束（以前少 1 个回合）；终结技在回合外展开的和以前一样。符玄【穷观阵】、彦卿【智剑连心】按同一条规则改回原文写的回合数，结果不变。<b>对已有配置</b>：瓦尔特 2 魂能量变多、会更早开大；罗刹战技展开结界的，结界多 1 回合（治疗、1 魂攻击力、4 魂虚弱跟着变长）；自己加过“状态”效果、选“目标回合结束时 −1”并在自己回合里获得的，也会多 1 个回合。</li>"""
record = "2026-12-16（差异清单第 210 批）：tv 348（tools/fix348.py）。瓦尔特 E2 / 天赋 slh、XR cnt slowH；状态回合结束减：自己回合里获得的这次不减（官方 LifeStepMoment / LifeStepImmediately），imm；罗刹结界、符玄 d 3、彦卿 d 1、白露生息 imm。"
F.finish('差异清单第 210 批（瓦尔特 E2 每段触发、状态回合数按官方 LifeStep 规则）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ '
    f'const OW = {J(OW)}, NW = {J(NW)}, NB = {J(NB)}, off = new Set(s.units.filter(u => (u.effects || []).some(e => e.eq && e.note === OW && e.off)).map(u => u.id)); '
    f'fixTpl(s, TPLFIX{TV}); for (const u of s.units) for (const e of u.effects || []) {{ if (e.eq && e.note === NW && off.has(u.id)) e.off = true; if (e.type === "state" && e.note === NB) e.stImm = 1; }} '
    '} finally { S = keep; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
