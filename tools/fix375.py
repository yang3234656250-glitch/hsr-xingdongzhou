from fixlib import Fix
import sys
F=Fix(sys.argv[1],375,None)
rep=F.rep
rep('    const apply = (eff, src, srcColor) => batchFx(() => applyIn(eff, src, srcColor));','''    // 每次敌方攻击独立记录已出手者。受击、回能与标记仍逐人结算，嵌套攻击返回后恢复外层来源。
    let hitCounters=null;
    const apply = (eff, src, srcColor, group) => batchFx(() => {
      if (eff.type!=="hit") return applyIn(eff,src,srcColor);
      const old=hitCounters, prev=hitSrc;
      hitCounters=group||new Set();
      try { return applyIn(eff,src,srcColor); }
      finally { hitCounters=old; hitSrc=prev; }
    });
    const batchHits = (targets,src,makeHit) => batchFx(() => {
      const group=new Set();
      for (const tg of targets) apply(makeHit(tg),src,src.color,group);
    });''')
lines=[l for l in F.s.splitlines() if 'batchFx(() => { for (const tg of tgs) apply({' in l and 'type: "hit"' in l]
assert len(lines)==3
for l in lines:
 src='actor' if 'actor.id' in l else 'z'
 rep(l,l.replace('batchFx(() => { for (const tg of tgs) apply({','batchHits(tgs,'+src+',tg=>({').replace('}, '+src+', '+src+'.color); });','}));'))
rep('e.target==="self" && hitSrc?.kind==="enemy") {','''e.target==="self" && hitCounters) {
            if (hitCounters.has(u)) continue;''')
rep('marchAim={owner:u,enemy:hitSrc};','marchAim={owner:u,enemy:hitSrc?.kind==="enemy" ? hitSrc : null,group:hitCounters};')
rep('          u.claraEnhanced=num(u.cnt)>0;', '''          if (marchAim?.owner===u) marchAim.group?.add(u);
          u.claraEnhanced=num(u.cnt)>0;''')
F.finish('第 236 批，群攻反击去重。','<li><b>2026-12-29 · tv 375</b> 按克拉拉天赋与终结技的替代关系，同一群攻消耗最后一次强化反击后不再追加普通反击。每位角色的受击回能和反击标记仍分别结算。旧配置自动生效。</li>','2026-12-29 tv 375（tools/fix375.py）群攻反击去重、嵌套受击来源恢复。')
