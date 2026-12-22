"""从 tv 357 生成 tv 358。python tools/fix358.py index.html StarRailRes/index_new/cn"""
from pathlib import Path
import sys
import json
from fixlib import Fix

F = Fix(sys.argv[1], 358, sys.argv[2])
rep = F.rep
# Sunday_10 Skill03_Link 和 PlayerBoyServant_30 CritDmgUp 监听 CriticalDamageBase。
# 只更新未改过的说明。原效果的开关、倍率、目标和触发条件保持原样。
notes = {}
for cid in (1313, 8007, 8008):
    e, = [e for e in F.C[cid]['eff'] if e.get('ss') == 'cd' and e.get('m') == 'cd']
    old = e['n']
    e['n'] = old.replace('按卡片面板暴伤', '随星期日直接暴伤增益变化，不计换算暴伤').replace('按开拓者面板暴伤算', '按开拓者面板加迷迷的直接暴伤增益，不计换算暴伤')
    assert old != e['n']
    notes[old] = e['n']
rep('    const dbAmt = (eff, src, v) => {', '''    const linkedCrit = (e, src) => e.srcS === "cd" && e.mode === "cd" &&
      ((+src?.tplId === 1313 && e.bk === "mf") || ([8007,8008].includes(+src?.tplId) && e.bk === "mimi"));
    const dbAmt = (eff, src, v) => {''')
rep('const sm0 = eff.ssm ? U.find(z => z.sm && z.sm.owner === src.id && z.sm.key === eff.ssm) : null, s0 = sm0 || src;', '''const linked = linkedCrit(eff, src), smKey = linked && eff.bk === "mimi" ? "mimi" : eff.ssm;
        const sm0 = smKey ? U.find(z => z.sm && z.sm.owner === src.id && z.sm.key === smKey) : null, s0 = sm0 || src;
        if (linked && (src.gone || (smKey && (!sm0 || sm0.gone)))) return 0;''')
rep('const convert = (k === "cd"', 'const convert = linked || (k === "cd"')
rep('const direct = dbSnap(o, null, false, true);','const direct = dbSnap(linked ? s0 : o, null, false, true);')
rep('if ((k === "cr" || k === "cd") && eff.srcBt && !dbAmtG)', 'if (!convert && (k === "cr" || k === "cd") && eff.srcBt && !dbAmtG)')
rep('if (eff.dyn && (eff.srcS || eff.ms) && src) b.dyn', 'if ((linkedCrit(eff, src) || eff.dyn) && (eff.srcS || eff.ms) && src) b.dyn')
# Mar_7th_00 BPSkill_Shield_Counter: OnBeforeBeingAttacked 标记攻击者，
# Shield_Mark: OnAfterAttack 插入一次追击并移除标记。群攻由现有 batchFx 包围。
rep('    const ENo = () => {', '''    let marchAim = null, atkCtx = null;
    const ENo = () => {''')
rep('let actSeq = 0, atkCtx = null;', 'let actSeq = 0;')
rep('let m = want; if (!m || m.gone)', '''let m = marchAim && atkCtx?.u === marchAim.owner && atkCtx.k === "f" && A.includes(marchAim.enemy) ? marchAim.enemy : want;
      if (!m || m.gone)''')
rep('    const fireEv = (kind, tg, amt, hadJy) => {', '''    const marchMarks = new Map();
    const flushMarch = () => {
      if (!marchMarks.size) return;
      const pending = [...marchMarks.values()];
      marchMarks.clear();
      for (const { owner, enemy, effect, target, key, limit } of pending) {
        if (owner.gone || owner.frozen || enemy?.gone || (limit > 0 && (teamCnt[key] || 0) >= limit)) continue;
        const prev = evTarget, oldAim = marchAim;
        marchAim = { owner, enemy }; evTarget = target;
        teamCnt[key] = (teamCnt[key] || 0) + 1;
        try { apply({ ...effect, hasSh:null }, owner, owner.color); }
        finally { evTarget = prev; marchAim = oldAim; }
      }
    };
    const fireEv = (kind, tg, amt, hadJy, shieldBefore) => {''')
anchor = '          if (lim > 0 && (teamCnt[k] || 0) >= lim) continue;'
i = F.s.index(anchor,F.s.index('    const fireEv ='))
F.s = F.s[:i] + '''          if (kind === "hit" && +u.tplId === 1001 && e.type === "fua" && e.hasSh === "e" && !e.eq && shieldBefore !== undefined) {
            if (shieldBefore && !u.gone && (!hitSrc || hitSrc.kind === "enemy")) {
              const id = k + "|" + hitSrc?.id;
              if (!marchMarks.has(id)) marchMarks.set(id, {owner:u, enemy:hitSrc, effect:e, target:tg, key:k, limit:lim});
            }
            continue;
          }
''' + F.s[i:]
rep('if (!fxDepth) { flushNow(); flushNeg(); }', 'if (!fxDepth) { flushMarch(); flushNow(); flushNeg(); }')
rep('          fireEv(eff.type, tg);','          fireEv(eff.type, tg, null, null, hit ? (!shTrack || shOf(tg) > 0) : undefined);')
rep('        snapRiders(marks[marks.length - 1]);\n        if (yunTech != null)', '        if (marchAim?.owner === u && marchAim.enemy) marks[marks.length - 1].counterId = marchAim.enemy.id;\n        snapRiders(marks[marks.length - 1]);\n        if (yunTech != null)')
rep('go(one(m, () => fuaDmgOf(m, w)), m.uid);','go(one(m, () => fuaDmgOf(m, w)), m.uid, byId[m.counterId]);')
F.finish('第 220 批，三月七反击时序与星期日、迷迷动态暴伤',
         '<li><b>2026-12-22 · tv 358</b> 按技能配置，存护三月七在受击前检查护盾，攻击结束后反击攻击者，同一次群攻只反击一次。星期日与迷迷的暴伤加成随直接暴伤变化，不重复转换。沿用旧配置的开关与数值，反击次数、能量和伤害可能变化。</li>',
         '2026-12-22 tv 358（tools/fix358.py）存护三月七反击事件，星期日与记忆主暴伤换算。')
p = Path(sys.argv[1])
raw = p.read_bytes()
needle = b'fixTpl(s, TPLFIX358);'
assert raw.count(needle) == 1
migration = '''const notes = %s;
      for (const u of s.units || []) if ([1313,8007,8008].includes(+u.tplId))
        for (const e of u.effects || []) if (Object.hasOwn(notes, e.note)) e.note = notes[e.note];''' % json.dumps(notes,ensure_ascii=False,separators=(',',':'))
p.write_bytes(raw.replace(needle,migration.replace('\n','\r\n' if b'\r\n' in raw else '\n').encode()))
