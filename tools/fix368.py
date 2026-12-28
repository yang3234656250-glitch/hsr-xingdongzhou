"""从 tv 367 生成 tv 368。状态限制和回合开始时的增益到期。"""
import sys
from fixlib import Fix
F=Fix(sys.argv[1],368,sys.argv[2])
rep=F.rep
for cid,name in [(1310,'完全燃烧'),(1317,'结印'),(1313,'蒙福者'),(1403,'结界'),(1410,'结界')]:
    assert any(e.get('sn')==name and e['t']=='ult' for e in F.C[cid]['eff'])
rep('    const yunBlocked = u => +u.tplId===1221 && hasSt(u,"格挡");','''    const ultLocks = { 1221: "格挡", 1310: "完全燃烧", 1317: "结印" };
    const ultLock = u => {
      const k = ultLocks[u.tplId];
      return k && hasSt(u, k) ? k : "";
    };''')
rep('!yunBlocked(u)', '!ultLock(u)')
rep('if (yunBlocked(u)) {','const lock = ultLock(u);\n      if (lock) {',2)
rep('u.name+" 开大失败：格挡尚未结束"', 'u.name+" 开大失败："+lock+"尚未结束"')
rep('u.name+" 格挡结束且能量足够后继续开大"', 'u.name+" "+lock+"结束且能量足够后继续开大"')
rep('const castOther = (u, why) => skWrap(u, "u", () => castOther0(u, why));','const castOther = (u, why) => { if (!ultLock(u)) return skWrap(u, "u", () => castOther0(u, why)); };')
rep('for (const u of ready) { const q = ultQ[u.id];','for (const u of ready) { if (ultLock(u)) continue; const q = ultQ[u.id];')
rep('    const doDBuf = (eff, src, srcColor, v) => {','''    // 保留原分组键和独立开关。状态可在增益之后才施加，按持有者和状态名关联。
    const stateBuffs = {
      1313: { mf: "蒙福者", e2: "蒙福者" },
      1403: { jj: "结界", rx: "结界" },
      1410: { ultd: "结界", e2: "结界", e4: "结界" }
    };
    const doDBuf = (eff, src, srcColor, v) => {''')
rep('        if (eff.srcS) b.converted = true;', '''        const linked = stateBuffs[src?.tplId]?.[bk];
        if (linked && (eff.trigger === "ult" || eff.trigger === "start")) {
          // 蒙福者的忆灵和本体共用本体持有的状态，结界则跟随施放者。
          b.untilState = (linked === "蒙福者" ? pickFor(src) : src.id) + ":st:" + linked;
        }
        if (eff.srcS) b.converted = true;''')
rep('b => b.key !== sk && !String(b.key).startsWith(sk + "#")','b => b.untilState !== sk && b.key !== sk && !String(b.key).startsWith(sk + "#")')
rep('        if (b.own && (eff.skipBorn', '''        // 秘技神启从首次回合开始计数。战技刷新仍按施放时的正常回合计数。
        if (+src?.tplId === 1403 && eff.trigger === "start" && (bk === "sq" || bk === "e4") && dur > 0)
          b.expire = src.turns + dur;
        if (b.own && (eff.skipBorn''')
F.finish('第 229 批，终结技状态限制和增益到期',
'<li><b>2026-12-28 · tv 368</b> 按技能描述，流萤【完全燃烧】和乱破【结印】期间不能重复开大。沿用格挡的安排规则，单次安排记失败，连续追加次数排队。星期日【蒙福者】、缇宝和海瑟音【结界】结束时同步移除关联效果。缇宝秘技【神启】从首次回合开始计数。原配置保留，开大时点、行动数和伤害可能变化。</li>',
'2026-12-28 tv 368（tools/fix368.py）流萤、乱破开大条件；星期日、缇宝、海瑟音状态和增益到期。')
