from fixlib import Fix
import sys
F=Fix(sys.argv[1],377,None)
rep=F.rep
rep('    const hitEns = () => {','''    // 固定目标的追击与二段终结技按伤害范围判定命中，削韧值仍只读 TGH。
    const fixedHits = (o,key,ens) => {
      if (!o || (key!=="f" && key!=="u2") || +o.tplId===1107) return null;
      const d=dmgTpl(o)?.[key];
      if (!d || (d.rnd?.length && d.tg!==3)) return null;
      if (d.tg===1) return ens.slice(0,1);
      if (d.tg===2 && (d.adj?.length || DMGX.adj[o.tplId]?.[key])) return ens.slice(0,1+ens.na);
      return d.tg===3 || d.tg===4 ? ens : null;
    };
    const hitEns = () => {''')
rep('      const tb = T0 && key ? attackCut', '''      const fixed=fixedHits(o,atkCtx.k==="f" ? "f" : key,ens);
      if (fixed) return fixed;
      const tb = T0 && key ? attackCut''')
line,=[l for l in F.s.splitlines() if 'const hit = !tb ? [ens[0]]' in l]
rep(line,line.replace('= !tb','= fixedHits(o,key,ens) || (!tb')[:-1]+');')
F.finish('第 238 批，固定追击与二段终结技命中名单。','<li><b>2026-12-29 · tv 377</b> 按已录入的单体、扩散和群攻伤害范围确定追击与二段终结技的受击者，包括强化龙灵、毁灭主的扩散终结技。同步受击条件和大黑塔解读。原削韧值与用户配置不变。</li>','2026-12-29 tv 377（tools/fix377.py）固定范围的追击和二段终结技不再只靠削韧表推断受击者。')
