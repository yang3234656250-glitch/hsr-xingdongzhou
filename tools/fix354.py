"""tv 354. python3 tools/fix354.py index.html <StarRailRes index_new/cn>
依据 Config/ConfigAbility/EquipmemtAbility.json、Equip/Equip35.json、Equip/Equip45.json。
这八把光锥的速度修饰器没有 LifeStepMoment / LifeStepImmediately。
按 tv 348、351 的默认约定，获得时已开始的回合不扣次数。
"""
import json
import sys
from pathlib import Path
from fixlib import Fix

F = Fix(sys.argv[1], 354, sys.argv[2])
ranks = json.loads((Path(sys.argv[2]) / 'light_cone_ranks.json').read_text())
# 23063 的 SpeedBuff_Sub 由装备者的 SpeedBuff 提供，不能给每名队友单独计数。
owner = {20019: 'allies', 23008: 'allies', 23047: 'evt'}
source = {20014, 21045, 21047, 23063, 24004}
ids = sorted(set(owner) | source)
for i in ids:
    assert '速度' in ranks[str(i)]['desc']
    lc, = [x for x in F.DB['lcs'] if x['id'] == i]
    buffs = [e for e in lc['eff'] if e['y'] == 'spd' and e.get('d', 0) > 0]
    assert len(buffs) == (2 if i == 21047 else 1)
    for e in buffs:
        assert e['tg'] == owner.get(i, 'allies' if i == 23063 else 'self')
        if i in owner:
            e['cnt'] = 'own'
        e['lse'] = 1

# Avatar/Advanced/Avatar_Advanced_Sparkle_00_Ability、Avatar_AventurineW_00_Ability
# 引用 ConfigGlobalModifier/GlobalModifier_Reference 的 MReference_SpeedRatioUp。
# Equip33 Ability51251 同样没有 LifeStepMoment / LifeStepImmediately。
spark, = [e for x in F.C[1306]['eid'] if x['r'] == 1 for e in x['eff'] if e.get('bk') == 'e1s']
wave, = [e for e in F.C[1513]['eff'] if e['y'] == 'spd' and e['t'] == 'ult']
valk, = [e for r in F.DB['relics'] if r['id'] == 125 for e in r['p4']['eff'] if e.get('bk') == 'valk']
for e in (spark, wave, valk):
    assert e['tg'] == 'self' and e['d'] > 0
    e['lse'] = 1

def line(prefix, replacement):
    old, = [l for l in F.s.splitlines() if l.startswith(prefix)]
    F.rep(old, replacement)

F.rep('if (eff.lsEnd) hg.lse = 1;   // 施放者第 N 个回合结束时移除（tv 351）',
      '''if (eff.lsEnd) {
            if (eff.count === "own") hg.bornTurn = tg.turns;   // 持有者下一个普通回合结束才开始计数
            else hg.lse = 1;   // 施放者第 N 个回合结束时移除
          }''')
F.rep('if (!b.own) return true; b.left--;', 'if (!b.own || b.bornTurn === u.turns) return true; b.left--;')

# 普通出手与“下一个行动者”目标共用候选、时间与同刻优先级。
pos = F.s.index('    const spdOf = u => {')
end = F.s.index('\n    };',pos) + len('\n    };')
F.s = F.s[:end] + '''
    const AV_EPS = 1e-9;
    const nextActor = (accept = null) => {
      let best = Infinity, actor = null, rank = Infinity;
      for (const u of U) {
        if (u.gone || u.paused || u.sm?.noTurn || u.noAct || u.foK != null || (u.xqOn && !u.xqGo)) continue;
        if (accept && !accept(u)) continue;
        const dt = u.dist / spdOf(u);
        if (!Number.isFinite(dt) || dt > best + AV_EPS) continue;
        // zpre 只对仍在队首的单位有效。自然同速按原队列稳定排序。
        const r = u.dist === 0 && u.zpre != null ? u.zpre : t + dt;
        if (!actor || dt < best - AV_EPS || r < rank - 1e-12) {
          best = Math.min(best, dt); actor = u; rank = r;
        }
      }
      return { actor, best };
    };''' + F.s[end:]
line('      if (target === "nxt")', '''      if (target === "nxt") {
        const { actor } = nextActor(u => u !== src && u.kind === "ally" && !isCd(u) && !isOut(u));
        return actor ? [actor] : [];
      }''')
line('    // 拉条：被拉到', '''    // 拉满时记住本次拉条前的预计出手时间。被推离队首后再拉满，必须重新取值。''')
F.rep('was > 0 && u.dist === 0 && u.zpre == null','was > 0 && u.dist === 0')
F.rep('    const move = dt =>', '''    const resetOrder = u => { u.zpre = null; u.zseq = 0; };
    const postpone = (u, distance) => {
      if (distance > 0) { u.dist += distance; resetOrder(u); }
    };
    const move = dt =>''')
F.rep('else tg.dist += v * 100;', 'else postpone(tg, v * 100);')
F.rep('en.dist += 2500;', 'postpone(en, 2500);', 2)
F.rep('en.dist += d * 100;', 'postpone(en, d * 100);', 2)
F.rep('actor.cmz = null; actor.dist = dl * 100;', 'actor.cmz = null; resetOrder(actor); actor.dist = dl * 100;')
F.rep('en.gone = false; en.dist = 10000;', 'en.gone = false; resetOrder(en); en.dist = 10000;', 2)
F.rep('if (!was || u.sm.cd) u.dist = 10000;', 'if (!was || u.sm.cd) { resetOrder(u); u.dist = 10000; }')
F.rep('actor.zseq = 0; actor.zpre = null;', 'resetOrder(actor);')
# 区分“单位自然出手”与绝对 AV 事件；同刻优先级保持原约定，先处理时间更早的一项。
i = F.s.index('      let best = Infinity, actor = null;\n      for (const u of U)')
j = F.s.index('        const al = U.filter(z => z.xqOn',i)
F.s = F.s[:i] + '''      const { best, actor: regular } = nextActor();
      const f = FACE.filter(z => !z.boss.gone).sort((a, b) => a.at - b.at || a.o - b.o)[0];
      if (revQ.length > 1) revQ.sort((a, b) => a.at - b.at);
      const eventAt = ei < evs.length ? num(evs[ei].av) : Infinity;
      const next = Math.min(t + best, xqAt ?? Infinity, f?.at ?? Infinity, revQ[0]?.at ?? Infinity, eventAt);
      if (!Number.isFinite(next) || next > END + AV_EPS) break;
      const at = Math.max(t, Math.min(END, next));
      move(at - t); t = at;
      if (xqAt != null && xqAt <= next + AV_EPS) {
        xqAt = t + 10000 / xqSpd;
''' + F.s[j:]
i = F.s.index('      { const f = FACE.filter')
j = F.s.index('        if (ev.type === "bg")',i)
F.s = F.s[:i] + '''      if (revQ.length && revQ[0].at <= next + AV_EPS) {
        reviveEnemy(revQ.shift().en); checkUlts(); continue;
      }
      if (eventAt <= next + AV_EPS) {
        const ev = evs[ei++];
''' + F.s[j:]
F.rep('      if (next > END + 1e-9) break;\n      move(best); t = next; actor.dist = 0;', '''      // 每次只取一个到点的分身，避免同一首领的多个分身同时出手时互相覆盖。
      const FG = f && f.at <= next + AV_EPS ? f : null;
      const actor = FG ? FG.boss : regular;
      if (FG) {
        FG.at = t + 10000 / Math.max(1e-9, spdOf(actor) * FG.sm);
        actor.fSv = actor.dist; actor.fOrder = actor.zpre;
      }
      actor.dist = 0;''')
F.rep('const FG = actor.faceGo || null; if (FG) { actor.faceGo = null;', 'if (FG) {')
F.rep('if (actor.kind === "enemy" && actor.broken && !actor.frozen && actor.cmz', 'if (!FG && actor.kind === "enemy" && actor.broken && !actor.frozen && actor.cmz')
F.rep('      resetOrder(actor);\n      if (FG && FG.n2', '''      resetOrder(actor);
      if (FG) { actor.zpre = actor.fOrder; delete actor.fOrder; }
      if (FG && FG.n2''')
F.finish('行动轴计时与同刻次序（差异清单第 216 批）',
    '<li><b>2026-12-21 · tv 354（第 216 批）</b> 调和、棺的回响、海洋为何而歌按各自受益者的回合计时。相抗、谐乐静默之后、黑夜如影随行、不息的演算和你将起身歌唱按装备者回合结束计时。强化花火一魂、砂金•戏浪终结技、烈阳惊雷的女武神四件套同样在自身回合结束计时。依据技能、光锥和遗器配置的修饰器归属与持续回合。修正推条后再拉满的次序、“下一个行动者”选取和多种定时事件撞车时的时间倒退。旧方案保留原配速与开关，重算后行动顺序、能量和开大时点可能变化。</li>',
    '2026-12-21 tv 354（tools/fix354.py）：强化花火 E1、砂金•戏浪终结技、女武神 4 件及 8 把光锥速度持续时间按持有者或施放者计时。统一行动顺序和定时事件调度。')
# 存档中的光锥效果就地迁移，不重建用户设置。
p = Path(F.P)
s = p.read_bytes()
needle = b'fixTpl(s, TPLFIX354);'
assert s.count(needle) == 1
migration = '''for (const u of s.units) {
      const tid = tidOf(u);
      for (const e of u.effects || []) if (e.type === "spd" && +e.duration > 0) {
        if (e.eq === "lc" && IDS.includes(+u.lc)) {
          e.lsEnd = 1;
          if (OWN.includes(+u.lc)) e.count = "own";
        } else if ((e.eq === "rA" && +u.rA === 125 && e.bk === "valk") ||
                   (tid === "1306" && e.eq === "e1" && e.bk === "e1s") ||
                   (tid === "1513" && !e.eq && e.trigger === "ult" && e.note === "终结技")) e.lsEnd = 1;
      }
    }'''.replace('IDS',str(ids)).replace('OWN',str(sorted(owner)))
p.write_bytes(s.replace(needle,migration.replace('\n','\r\n' if b'\r\n' in s else '\n').encode()))
