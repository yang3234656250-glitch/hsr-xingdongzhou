"""Avatar_Castorice_00_Ability 1215ad33 SkillMazeInLevel / Skill03_Phase02
Rank02 ReduceActionDelay(Caster,1) + SetActionDelayNearTarget(Caster.GetServant,Caster,After)。
保留两个拉条开关。双方真正到零时，死龙排在遐蝶的原队列位置之后。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],393,None)
rep=F.rep
rep('        if (!actor || dt < best - AV_EPS || r < rank - 1e-12) {','''        // 同优先级按原队列稳定排序，指定紧随的忆灵插在主人和下个卡位之间。
        const adjacentTie = actor && dt===0 && best===0 && r===rank && (u.afterSlot!=null || actor.afterSlot!=null) &&
          (u.afterSlot ?? U.indexOf(u)) < (actor.afterSlot ?? U.indexOf(actor));
        if (!actor || dt < best - AV_EPS || r < rank - 1e-12 || adjacentTie) {''')
rep('const resetOrder = u => { u.zpre = null; u.zseq = 0; };','const resetOrder = u => { u.zpre = null; u.zseq = 0; delete u.afterSlot; };')
rep('if (eff.type === "advance") { const ov = pull(tg, v * 100); marks.push','''if (eff.type === "advance") { const ov = pull(tg, v * 100);
          if (+src?.tplId===1407 && num(src.eid)>=2 && src.dist===0 &&
              ((tg===src && eff.eq==="e2") || (tg.sm?.key==="dragon" && ["start","ult"].includes(eff.trigger))) &&
              fx(src,"ult").some(e=>e.eq==="e2" && e.type==="advance" && e.target==="self")) {
            const dragon=U.find(z=>z.sm?.owner===src.id && z.sm.key==="dragon" && !z.gone);
            if (dragon && dragon.dist===0) {
              dragon.zpre=src.zpre ?? t;
              dragon.afterSlot=U.indexOf(src)+0.5;
            }
          }
          marks.push''')
F.finish('第 254 批，遐蝶二魂死龙行动排序。','<li><b>2026-12-29 · tv 393</b> 按遐蝶秘技与终结技的二魂排序配置，双方拉条到零后死龙紧随遐蝶。保留手动拉条开关，不改低星魂和常规速度排序。</li>','2026-12-29 tv 393（tools/fix393.py）SetActionDelayNearTarget After，二魂秘技和终结技死龙紧随遐蝶。')
