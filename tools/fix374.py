from fixlib import Fix
import sys
F=Fix(sys.argv[1],374,None)
rep=F.rep
line,=[l for l in F.s.splitlines() if 'kind === "hit2" && hadJy != null' in l]
rep(line,'''          if (kind==="hit2" && +u.tplId===1107 && !e.eq && e.type==="fua" && e.target==="self" && hitSrc?.kind==="enemy") {
            const prev=marchAim;
            marchAim={owner:u,enemy:hitSrc};
            try { apply(e,u,u.color); } finally { marchAim=prev; }
            continue;
          }
'''+line)
rep('const prevYun=u.yunActive;', '''const prevYun=u.yunActive, prevClara=u.claraEnhanced;
        if (+u.tplId===1107) {
          u.claraEnhanced=num(u.cnt)>0;
          marks[marks.length-1].claraEnhanced=u.claraEnhanced;
        }''')
rep('finally { u.yunActive=prevYun; }','finally { u.yunActive=prevYun; if (+u.tplId===1107) u.claraEnhanced=prevClara; }')
rep('    const hitN = a => {','''    // 强化次数在追击钩子里消耗，范围沿用本次出手前的判定。
    const attackCut = (who,key,tb) => +who.tplId===1107 && key==="f" && !who.claraEnhanced && tb ? [tb[0],0,0] : tb;
    const hitN = a => {''')
rep('const e = who && k ? dmgEntry(who, attackVariant','if (k==="f" && a?.claraEnhanced) return 1+ens.na;\n      const e = who && k ? dmgEntry(who, attackVariant')
for cond in ['T0 && key','T0']:
 rep('const tb = '+cond+' ? (TGH[T0.id] || {})[key] : null;', 'const tb = '+cond+' ? attackCut(who,key,(TGH[T0.id] || {})[key]) : null;')
rep('const v = tb[yun?"u":dh];','const v = attackCut(who,dh,tb[yun?"u":dh]);')
rep('if (r.kind === "swbox" ||','if (e.claraSides && r.flag==="clu" && tidOf(o)==="1107") continue;\n        if (r.kind === "swbox" ||')
rep('    if (special && e.n!=="手动填写") {','''    if (tidOf(owner)==="1107" && rec.claraEnhanced && e.n!=="手动填写") {
      const row=k=>XR["1107"].find(r=>r.k===k), bonus=row("cu");
      if (xrOn(owner,bonus)) e.v+=xrV(owner,bonus);
      e.claraSides=["ca1","ca2"].map(k=>xrOn(owner,row(k)));
      e.tg=2; e.adj=e.v/2; e.n="强化反击";
    }
    if (special && e.n!=="手动填写") {''')
rep('let mult = e.v * nAll + e.adj * nAdj + e.rnd;', '''const sideCount=e.claraSides ? e.claraSides.slice(0,nAdj).filter(Boolean).length : nAdj;
    let mult = e.v * nAll + e.adj * sideCount + e.rnd;''')
rep('(i <= nAdj ? e.adj : 0)','(i <= nAdj && (!e.claraSides || e.claraSides[i-1]) ? e.adj : 0)')
F.finish('第 235 批，克拉拉反击目标与强化扩散。','<li><b>2026-12-29 · tv 374</b> 克拉拉反击锁定攻击者。普通反击只打单体，强化反击按实际相邻位置扩散，最后一次也保留扩散。依据天赋及终结技说明，相邻倍率按主目标的一半计算，保留额外伤害开关。旧配置自动更新。</li>','2026-12-29 tv 374（tools/fix374.py）克拉拉反击范围、目标、削韧和伤害分配。')
