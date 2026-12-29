"""缃叶之杪 2022080/1/2 共用 Monster_W2_Xuanlu_02_AI (31750ac2)。
Ability b9e073df OnBeingBreak 重置 AIFlag 为 1，CounterCheck 每回合结束重置。
繁生 Skill01 参数 1/2 是攻击力增幅和持续时间。普通玄鹿召唤 2022080，
完整和幻象为 2022081，不老仙为 2022082，参数分别为 [0.2,2]/[0.3,2]/[0.3,2]。
"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],388,None)
rep=F.rep
rep('    const aiPick = (en, seq) => {','''    const leafHosts={
      "缃叶之杪":["丰饶玄鹿","丰饶玄鹿（完整）"],
      "缃叶之杪（幻象）":["丰饶玄鹿（幻象）"],
      "缃叶之杪（不老仙）":["弗有垂暮的不老仙"]
    };
    const leafOwner = en => {
      const names=leafHosts[en.mon];
      if (!names) return null;
      const candidates=U.filter(z=>z.kind==="enemy" && !z.gone && names.includes(z.mon));
      return candidates.length===1 ? candidates[0] : null;
    };
    const bloomActive = boss => boss.bloom && num(boss.turns)<=boss.bloom.end;
    const bloom = en => {
      const boss=leafOwner(en);
      if (!boss) return;
      const pct=boss.mon==="丰饶玄鹿" ? 20 : 30;
      boss.bloom={pct,end:num(boss.turns)+2};
      addLog(en.name+"【繁生】使"+boss.name+"攻击力提高 "+pct+"%，持续 2 回合",false,"var(--enemy)");
    };
    const aiPick = (en, seq) => {''')
a=F.s.index('      // Monster_W2_Xuanlu_02_AI')
b=F.s.index('      if (iH != null)',a)
rep(F.s[a:b],'''      if (leafHosts[en.mon] && sameQ(en,seq)) {
        const n=num(en.leafTurn), alt=K.includes(1539);
        en.leafTurn=n+1;
        if (!n) return alt?1539:1398;
        const boss=leafOwner(en);
        if (boss) return bloomActive(boss) ? (alt?1540:1139) : (alt?1538:1138);
        const fallback=alt?[1538,1540]:seq;
        return fallback[(n-1)%fallback.length];
      }
''')
rep('a0 * Math.max(0, 1 - dn / 100);','a0 * Math.max(0, 1 + ((en.bloom && num(en.turns)<=en.bloom.end ? en.bloom.pct : 0)-dn)/100);')
rep('      if (en.ctr?.untilBreak) {','      if (leafHosts[en.mon]) delete en.leafTurn;\n      if (en.ctr?.untilBreak) {')
rep('en.ctr=null; delete en.leafTurn;', 'en.ctr=null; delete en.bloom; delete en.leafTurn;')
rep('        if (c.n != null && --c.n <= 0)', '''        if (c.untilBreak) {
          if (en.frozen || en.broken || c.lastTurn===turnSeq) continue;
          c.lastTurn=turnSeq;
        }
        if (c.n != null && --c.n <= 0)''')
rep('          if (sk.ctr != null && MON.sk[sk.ctr]) { actor.ctr = { k: sk.ctr, untilBreak: actor.mon==="缃叶之杪" && skI===1398,','''          if (!FG && (skI===1138 || skI===1538)) bloom(actor);
          const counterKey=skI===1539 ? 1540 : sk.ctr;
          if (counterKey != null && MON.sk[counterKey]) { actor.ctr = { k: counterKey, untilBreak: !!leafHosts[actor.mon] && (skI===1398 || skI===1539),''')
rep('s: sk.cts ? 1 : 0 }; marks.push','s: sk.cts || skI===1539 ? 1 : 0 }; marks.push')
rep('    const endTurn = u => {','    const endTurn = u => {\n      if (u.bloom && num(u.turns)>=u.bloom.end) delete u.bloom;')
F.finish('第 249 批，缃叶之杪繁生与复还。','<li><b>2026-12-29 · tv 388</b> 按缃叶之杪共用出招配置，击破后重新施放复还，每回合最多反击一次。首领有繁生时放折叶，否则繁生使首领攻击力提高 20%（完整、幻象和不老仙 30%），持续 2 回合，同类不叠加。保留手动排招，无法确认唯一首领时不加攻击力。</li>','2026-12-29 tv 388（tools/fix388.py）繁生与击破后复还、每回合反击次数。')
