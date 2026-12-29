from fixlib import Fix
import sys
F=Fix(sys.argv[1],379,None)
rep=F.rep
rep('    const hitN = a => {','''    // 忆灵行动读取与伤害回放相同的忆灵技。普通追击沿用追击表。
    const memRange = a => {
      if (!a?.sm || atkCtx?.u!==a || atkCtx.k!=="m") return 0;
      const o=byId[a.sm.owner], sp=DMGX.mem[o?.tplId]?.[a.sm.key];
      if (!sp) return 0;
      const rec=curRec?.uid===a.id ? curRec : null;
      if (sp.k==="ev") return num(rec?.oc ?? o.cnt)>=sp.need ? 4 : 1;
      if (sp.k==="dragon") return 3;
      if (sp.k==="owner") return dmgTpl(o)?.[rec?.smk || sp.key]?.tg || 0;
      return sp.tg || 0;
    };
    const hitN = a => {''')
rep('tg = e ? e.tg : 1;\n      return tg === 3', 'tg = memRange(a) || (e ? e.tg : 1);\n      return tg === 3')
rep('const fixedHits = (o,key,ens) => {','''const fixedHits = (o,key,ens,who) => {
      const mt=memRange(who);
      if (mt) return mt===1 ? ens.slice(0,1) : mt===2 ? ens.slice(0,1+ens.na) : ens;''')
rep('fixedHits(o,atkCtx.k==="f" ? "f" : key,ens)','fixedHits(o,atkCtx.k==="f" ? "f" : key,ens,who)')
rep('fixedHits(o,key,ens) ||','fixedHits(o,key,ens,who) ||')
rep('            link: tg === src && +tg.tplId === 1015','''            poem: tg.sm?.key==="demiurge" && +src?.tplId===1415 && eff.trigger==="ult" && !!pickFor(src) && pickFor(src)!==src.id,
            link: tg === src && +tg.tplId === 1015''')
rep('        rec.act = u.sm ? undefined : actOf(u, "x" + xn, rec.ult);','''        if (u.sm?.key==="demiurge") rec.poem=!!q.poem;
        if (u.sm?.key==="mimi") rec.mimiSupport=hasSt(byId[u.sm.owner],"迷迷充能满");
        rec.act = u.sm ? undefined : actOf(u, "x" + xn, rec.ult);''')
rep('        else if (isAtk(u, rec.act)) atkAct(u, false, rec.act);\n        allyAct(u, false);','''        else if (u.sm?.key==="mimi") mimiAct(u,rec);
        else if (!rec.poem && !rec.supTurn && isAtk(u, rec.act)) atkAct(u, false, rec.act);
        if (rec.mimiSupport==null) allyAct(u, false);''')
rep('const isPoem = x => { if (x.why', 'const isPoem = x => { if (x.poem!=null) return x.poem; if (!x.extra) return false; if (x.why')
F.finish('第 240 批，忆灵命中与辅助额外回合。','<li><b>2026-12-29 · tv 379</b> 按忆灵技范围统计命中人数。德谬歌按入队时的对象区分献诗与群攻，献诗不削韧、不触发攻击联动；迷迷额外回合也区分声援和攻击。额外回合改用助战技时不重复结算本体攻击。旧配置自动生效。</li>','2026-12-29 tv 379（tools/fix379.py）忆灵命中人数与非攻击额外回合。')
