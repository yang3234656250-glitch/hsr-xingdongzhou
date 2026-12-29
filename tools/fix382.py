from fixlib import Fix
import sys
F=Fix(sys.argv[1],382,None)
rep=F.rep
rep('        const i=num(en.deerStep)%seq.length;', '''        if (num(en.deerCharge)>=3) return 396;
        const i=num(en.deerStep)%seq.length;''')
rep('    const deerStop = en => {','''    // 396 的能量记在首领身上，不和丰饶玄鹿统计在场果实的机制混用。
    const chargeDeer = branch => {
      if (branch.mon!=="嘉实之杪（不老仙）") return;
      const bosses=U.filter(z=>z.kind==="enemy" && !z.gone && z.mon==="弗有垂暮的不老仙");
      if (bosses.length!==1 || !deerAI(bosses[0])) return;
      const en=bosses[0], n=num(en.deerCharge);
      if (n>=3) return;
      en.deerCharge=n+1;
      if (en.deerCharge===3) pull(en,10000);
      addLog(en.name+"【斑龙触】充能 "+en.deerCharge+"/3"+(en.deerCharge===3?"，立即行动":""),false,"var(--enemy)");
    };
    const deerStop = en => {''')
rep('delete en.leafTurn; delete en.deerStep;', 'delete en.leafTurn; delete en.deerStep; delete en.deerCharge;')
rep('          rec.eskill = sk.n;','''          rec.eskill = sk.n;
          if (!FG && skI===396 && deerAI(actor)) {
            actor.deerCharge=0; rec.deerBurst=true;
          }''')
rep('          if (!FG && sk.fr) { const o = frB(actor);', '''          if (!FG && (skI===1546 || skI===1547)) chargeDeer(actor);
          if (!FG && sk.fr) { const o = frB(actor);''')
rep('      else if (FG && FG.n2 > 1) {','''      else if (rec.deerBurst) { actor.dblI=0; actor.again=false; }
      else if (FG && FG.n2 > 1) {''')
F.finish('第 243 批，不老仙斑龙触。','<li><b>2026-12-29 · tv 382</b> 按已核对的 AI 与【斑龙触】说明，不老仙版嘉实之杪每次施放初实或重实给首领充能 1 点，满 3 点立即施放斑龙触，本次不连动。仅对唯一在场且用默认循环的不老仙自动排招。保留逐次指定和自定义循环，未套用普通玄鹿的伤害增幅。</li>','2026-12-29 tv 382（tools/fix382.py）不老仙斑龙触充能、单次行动和原循环恢复。')
