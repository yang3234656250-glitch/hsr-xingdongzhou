from fixlib import Fix
import sys
F=Fix(sys.argv[1],383,None)
rep=F.rep
rep('    const deerStop = en => {','''    // Monster_W2_Xuanlu_00_AI：只在确实启用了两阶段时按阶段判招。
    const stagAI = en => en.mon==="丰饶玄鹿" && eHpOn && Array.isArray(en.seq) && sameQ(en,en.seq) &&
      Array.isArray(en.phs) && monPhV(en,en.phs.length)?.nb===2;
    const stagPick = en => {
      const second=num(en.ph)>0, order=second ? [247,246,244,245,249,250] : [244,248,245,248,248,249];
      const i=num(en.stagStep)%6, k=order[i];
      en.stagStep=(i+1)%6;
      const name=monOf(en)?.smn?.[k]?.[0]?.[0];
      if (!name) return k;
      const count=U.filter(z=>z.kind==="enemy" && !z.gone && z.mon===name).length;
      return second ? (count ? 248 : k) : count>=2 ? 249 : k;
    };
    const stagReset = en => {
      const names=new Set(Object.values(monOf(en)?.smn || {}).flat().map(x=>x[0]));
      for (const z of U) if (z.kind==="enemy" && !z.gone && names.has(z.mon)) {
        z.gone=true; z.smwW=true; z.fr=0; redLeave(z);
        marks.push({t,uid:z.id,label:"被清除",color:"var(--enemy)",from:en.name});
      }
      if (en.krS===251) en.krS=null;
      syncAw();
    };
    const deerStop = en => {
      if (stagAI(en)) {
        if (num(en.stagStep)%2) en.stagStep=(en.stagStep+1)%6;
        if (en.dblI && en.zpre===-Infinity) postpone(en,10000);
        en.dblI=0; en.again=false;
        return;
      }''')
rep('      if (deerAI(en) && sameQ(en,seq)) {','      if (stagAI(en)) return stagPick(en);\n      if (deerAI(en) && sameQ(en,seq)) {')
rep('    const aptOf = en => { const m = MON.m.find','    const aptOf = en => { if (stagAI(en)) return {n:2,k:{n:"丰饶玄鹿"}}; const m = MON.m.find')
rep('delete en.leafTurn; delete en.deerStep;', 'delete en.leafTurn; delete en.stagStep; delete en.deerStep;')
rep('      if (!vr && deerAI(en)) {','''      if (!vr && (deerAI(en) || stagAI(en))) {
        if (stagAI(en)) stagReset(en);''')
rep('if (deerAI(actor)) rec.deerPhase=num(actor.ph);','if (deerAI(actor) || stagAI(actor)) rec.deerPhase=num(actor.ph);')
F.finish('第 244 批，丰饶玄鹿两阶段出招。','<li><b>2026-12-29 · tv 383</b> 按已核对的普通丰饶玄鹿 AI，两阶段默认配置每回合两招，按同类枝梢在场数替换召唤，首招被击破后跳至下一组。转阶段清除枝梢并立即出招。保留未分阶段和手排循环的原有行为。</li>','2026-12-29 tv 383（tools/fix383.py）普通丰饶玄鹿分阶段出招、枝梢判定、击破与转阶段。')
