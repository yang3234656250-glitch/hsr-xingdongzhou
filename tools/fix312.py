"""tv 312（2026-12-09）：差异清单第 182 批
- 希儿【强化版】战技“我方目标攻击后，被攻击目标当前生命值百分比 ≤50%，则希儿自动对其施放 1 次战技，此次战技不消耗战技点且不恢复能量，
  每个回合最多触发 1 次，希儿回合开始时重置”：以前只有默认关的加速近似。新：
  ① 条件 ehl（字段 eHl）= 这次攻击击中的敌人里有当前生命值 ≤ X% 的（只在开了“我方伤害扣敌人生命值”时成立；判断前先结算一次伤害 settleDmg，让这次攻击的伤害扣上）；
  ② cast 效果字段 noE（字段 noE）= 这次施放不恢复能量；
  ③ castAct 施放攻击型战技时记一条直接伤害（dotRecs sup "s"，和秘技 hitd 同一套），以前不占回合的施放（秘技进战施放战技等）都没算伤害。
- 去掉旧的加速近似条目，换成 t atk aw all + ac 1 + ehl 50 + cast noE（默认开，没开敌人掉血时不触发）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 312
F = Fix(sys.argv[1], TV, sys.argv[2])
C = F.C[1102]; new = []; old = None
for e in C['eff']:
    if e['y'] == 'spd' and e['t'] == 'atk' and e.get('bk') == 'gr':
        old = e['n']
        new.append({"y": "cast", "t": "atk", "aw": "all", "ac": 1, "ehl": 50, "noe": 1, "tg": "self", "m": "skill",
                    "n": "【强化版】战技：我方目标攻击后被攻击目标生命值 ≤50% 时自动施放 1 次战技（不耗战技点、不回能量，每回合 1 次；要开“我方伤害扣敌人生命值”）"})
    else: new.append(e)
assert old
F.rebuild(1102, new)
F.rep('      if (x.c1) e.cr100 = 1;', '      if (x.c1) e.cr100 = 1;\n      if (x.ehl != null) e.eHl = x.ehl;   // 这次击中的敌人里有生命值 ≤X% 的（希儿战技，tv 312）\n      if (x.noe) e.noE = 1;   // cast：这次施放不恢复能量')
F.rep('    const condX = (eff, H) => {   // 击破特攻 / 攻击力门槛，主目标的弱点 / 持续伤害 / 破韧，终结技是否对我方施放\n',
      '    const condX = (eff, H) => {   // 击破特攻 / 攻击力门槛，主目标的弱点 / 持续伤害 / 破韧，终结技是否对我方施放\n'
      '      if (eff.eHl != null) { if (!eHpOn) return false; settleDmg(); if (!hitEns().some(z => !z.gone && num(z.ehx) > 0 && num(z.ehc) / num(z.ehx) * 100 <= num(eff.eHl) + 1e-9)) return false; }   // tv 312\n')
F.rep('      if (eff.mBe != null || eff.mAtk != null || eff.eWl ||', '      if (eff.eHl != null || eff.mBe != null || eff.mAtk != null || eff.eWl ||')
F.rep('        if (eff.type === "cast") { castAct(tg, eff.mode === "basic" ? "basic" : "skill", src); continue; }',
      '        if (eff.type === "cast") { castAct(tg, eff.mode === "basic" ? "basic" : "skill", src, eff.noE); continue; }')
F.rep('    const castAct = (u, k, src) => {', '    const castAct = (u, k, src, noE) => {')
F.rep('        if (hasEnergy(u)) { curWhy = `${k === "skill" ? "战技" : "普攻"}回能（秘技 / 不占回合的施放）`; addEnergy(u, actE(u, k), true); }\n        if (isAtk(u, k)) atkAct(u, false, k);\n',
      '        if (hasEnergy(u) && !noE) { curWhy = `${k === "skill" ? "战技" : "普攻"}回能（秘技 / 不占回合的施放）`; addEnergy(u, actE(u, k), true); }\n'
      '        if (isAtk(u, k)) { const e0 = U.find(z => z.kind === "enemy" && !z.gone), r = { t, uid: u.id, en: e0 ? e0.id : null, k: k === "skill" ? "施放战技" : "施放普攻", sup: k === "skill" ? "s" : "b", db: dbSnap(u), edb: edbSnap(e0), eAll: edbAll(), seq: seq++, ebk: ebkNow() }; dotRecs.push(r); addLog(`${u.name}「${r.k}」造成伤害（不占回合）`, false, u.color, u.id); log[log.length - 1].dd = [r]; atkAct(u, false, k); }   // 不占回合的施放也算伤害（tv 312）\n')
log = """<li><b>2026-12-09（差异清单第 182 批）：tv 312（tools/fix312.py）</b>。① <b>希儿</b>【强化版】战技：我方目标攻击后，被攻击的敌人当前生命值 ≤50% 时，希儿自动施放 1 次战技（不耗战技点、不回能量，每回合 1 次，希儿回合开始时重置）。按模拟里敌人的实际生命值判断，所以要开“我方伤害扣敌人生命值”；以前只有默认关的加速近似。② 不占回合的施放战技 / 普攻（秘技进战施放战技、希儿自动战技等）现在也算这次技能的伤害（以前没有伤害）。<b>对已有配置</b>：开了敌人掉血的希儿队伍会多出自动战技；进战自动施放攻击型战技的秘技会多出一次伤害。</li>"""
record = "2026-12-09（差异清单第 182 批）：tv 312（tools/fix312.py）。ehl / noE；castAct 记伤害；希儿自动战技。"
F.finish('差异清单第 182 批（希儿自动战技）', log, record)
print('done', TV)
