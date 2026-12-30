"""tv 394 弹射。由 fix394.py 在完成模板迁移前调用。"""


def install(F):
    rep = F.rep

    def section(start, end, new):
        assert F.s.count(start) == 1, start
        i = F.s.index(start)
        j = F.s.index(end, i)
        rep(F.s[i:j], new)

    # character_skills / character_ranks，采用强化版。只描述命中段数，不改倍率表。
    for sid, i, count in [('101403',2,10), ('130214',1,6), ('130404',1,7),
                          ('132104',1,5), ('150621',1,6),
                          ('150903',2,10), ('1800701',1,4), ('800920',0,8)]:
        assert F.SK[sid]['params'][0][i] == count, sid
    anchor = '  function simulate() {'
    rep(anchor, '''  // tv 394：按 ENo / eAll.ord 的顺序轮分整段。指定的首段独立计算，之后从主目标重新开始。
  function splitHits(total, size, fixed = false) {
    if (!size || !(total > 0)) return null;
    const first = fixed ? 1 : 0, rest = Math.max(0, Math.round(total) - first);
    const counts = Array.from({length:size}, (_,i) =>
      (i === 0 ? first : 0) + Math.floor(rest / size) + (i < rest % size ? 1 : 0));
    return {counts, first, rest};
  }
  // 纯弹射。总倍率固定。原文“由敌方全体均分”的技能不在此表。
  const bounceKeys = {
    "1004s":5, "1009s":5, "1108s":5, "1405s":5, "8005s":5, "8006s":5, "1312u":3
  };
  function bounceHits(u, k, size, rec) {
    const id = tidOf(u), code = id + k, rank = num(u.eid);
    let n = bounceKeys[code];
    if (n) {
      if ((code==="1009s" || code==="1108s") && rank>=1) n++;
      if ((code==="8005s" || code==="8006s") && rank>=6) n+=2;
      if (code==="1312u") n=Math.min(10,n+num(rec?.oc ?? u.cnt)) + (rank>=1 ? Math.min(size,5) : 0);
      return splitHits(n,size,true);
    }
    if (code==="1204f") n=3+num(rec?.oc ?? u.cnt);
    if (code==="1214f") n=3;
    if (code==="1304f") n=rank>=4 ? 10 : 7;
    if (code==="1321f") n=rank>=4 ? 10 : 5;
    if (code==="1506e") n=6;
    if (code==="1506b2") n=Math.max(1,Math.round(100*num(rec?.re,1)*(1-num(rec?.cut))));
    return splitHits(n,size);
  }
  // 群攻 / 扩散后的随机段单独轮分。黄泉奇缘 6 段，阿哈见 tools/aha_fix41.py。
  const randomHits = {
    "1014u":10, "1210q":4, "1221u":6, "1222f":1, "1302u2":6, "1308f":6,
    "1408s2":4, "1501e":20, "1502e":5, "1505u":5, "1507s":4, "1507f":4,
    "1508s2":1, "1509u":10, "1510z":3, "1510z2":4, "1511u":5, "1513e":10,
    "1513e2":10, "8007m":4, "8008m":4, "8009e":8, "8010e":8
  };

''' + anchor)

    # 命中与伤害共用同一轮分顺序。米沙计数在终结技中清零，读取开大时快照。
    anchor = '    const fixedHits = (o,key,ens,who) => {'
    rep(anchor, '''    const attackBounces = (o,key,ens,who) => {
      if (!o || !ens.length) return null;
      const actual = who?.sm?.key==="lord" ? "f" : key;
      const mark = actual==="u" && +o.tplId===1312 ? ultMarks.findLast(m=>m.uid===o.id)
        : curRec?.uid===who?.id ? curRec : null;
      return bounceHits(o, actual, ens.length, mark);
    };
''' + anchor + '''
      const plan = attackBounces(o,key,ens,who);
      if (plan) return ens.filter((z,i)=>plan.counts[i]>0);''')
    anchor = '      if (k==="f" && a?.claraEnhanced) return 1+ens.na;'
    rep(anchor, anchor+'''
      const plan = attackBounces(who,k,ens,a);
      if (plan) return plan.counts.filter(Boolean).length;''')
    rep('key === "s" ? m + 4 * c / ord.length : m;', 'key === "s" ? splitHits(5,ord.length,true).counts.reduce((sum,n,i)=>sum+(slow[ord[i]] ? n : 0),0) : m;')
    rep('phE = ENo().slice(0, Math.max(1, hN));', '''const foes = ENo(), plan = bounceHits(o,k,foes.length);
            phE = plan ? foes.filter((z,i)=>plan.counts[i]>0) : foes.slice(0, Math.max(1,hN));''')
    rep('const enemy = scatter[j % scatter.length];', 'const enemy = scatter[Math.max(0,j-1) % scatter.length];')
    rep('tg: (o0 && o0.tg) || 1,', 'tg: o0?.tg ?? 1,')
    rep('    let mult = e.v * nAll + e.adj * sideCount + e.rnd;', '''    let mult = e.v * nAll + e.adj * sideCount + e.rnd;
    let extraHits = 0, heatHits = 0;''')
    rep('if (heat > 0) mult += heat * e.v * 0.35;', 'if (heat > 0) { heatHits = Math.round(heat); mult += heat * e.v * 0.35; }')
    rep('mult += Math.min(20, num(rec.consumed, 0)) * e.rnd / 20;', '{ extraHits = Math.min(20, num(rec.consumed, 0)); mult += extraHits * e.rnd / 20; }')
    rep('mult += e.rnd / 4;', '{ extraHits = 1; mult += e.rnd / 4; }')
    rep('const N0 = enemyCount(); mult += e.rnd / 5 * (N0 >= 3 ? 1 : N0 === 2 ? 2 : 4);', 'extraHits = N >= 3 ? 1 : N === 2 ? 2 : 4; mult += e.rnd / 5 * extraHits;')
    rep('e = { v: pv(sp.v), rnd: nb * per, tg: 3 };', 'e = { v: pv(sp.v), rnd: nb * per, shots: nb, tg: 3 };')
    rep('e = { v, rnd: sc.boom ?', 'e = { v, shots: wn, rnd: sc.boom ?')
    section('    const spread = tidOf(u) === "1506"', '      const DX = rec && rec.dbX,', '''    const code = tidOf(u) + e.key;
    const pure = e.tg === 0 && !e.dot && !e.brk ? bounceHits(u,e.key,N,rec) : null;
    const spread = code === "1506box";
    let count = e.shots ?? randomHits[code] ?? 0;
    if (code==="1221u" && num(u.eid)>=1) count=9;
    if (code==="1408s3") count=4*num(rec?.smn,4);
    // 桂乃芬秘技的首段存放在 v，昔涟强普的指定单体伤害存放在 rnd。
    const gui = code==="1210q" && e.rnd>0;
    const random = e.rnd>0 && count>0 ? splitHits(count+extraHits+heatHits,N) : null;
    const plan = pure || random;
    const points = plan ? plan.counts.map((hits,i)=>{
      if (pure || gui) return hits * (num(e.v) + num(e.rnd)) / (plan.rest + plan.first);
      const hot = Math.floor(heatHits / N) + (((i-count%N+N)%N)<heatHits%N ? 1 : 0);
      return (hits-hot) * e.rnd / count + hot * e.v * 0.35;
    }) : null;
    if (EA?.ord?.length > 1 && (nAll > 1 || nAdj > 0 || e.tg===0 || plan || e.rnd>0) && !e.dot && !e.brk) {
''')
    section('      const rE = rW / EA.ord.length;', '      const sw = W.reduce', '''      EA.ord.forEach((id,i)=>{
        const fixed = pure || gui ? 0 : e.tg===0 ? num(e.v)/N : i===0 || e.tg===3 ? num(e.v)
          : e.tg===4 || (e.tg===2 && i<=nAdj && (!e.claraSides || e.claraSides[i-1])) ? num(e.adj) : 0;
        const part = points ? points[i] : 0;
        const w = fixed + part + (!random && !pure && !i ? num(e.rnd) : 0);
        const first = pure?.first && !i ? num(e.v)/(pure.rest+1) : 0;
        if (w>0) W.push([id,w,gOf(id,i),part-first]);
      });
''')
    rep('其中均分（随机 / 弹射）部分的份额','其中可转移的整段份额（指定首段不转移）')
    rep('    let targets = nAll + nAdj;', '''    let targets = pure || gui ? plan.counts.filter(Boolean).length : nAll + nAdj;''')
    rep('key: e.key, adjF, tw, spread: spread && !!tw', 'key: e.key, adjF, tw, hits:plan?.counts, firstHit:plan?.first, spread: spread && !!tw')
    rep('    const rndT = r.rnd && r.tg !== 0 && r.tg !== 1 ? ` + 随机单体共 ${fmt(r.rnd * 100, 1)}%` : "";', '''    const rndT = (r.rnd && r.tg !== 0 && r.tg !== 1 ? ` + ${r.hits ? "随机" : "指定"}单体共 ${fmt(r.rnd * 100, 1)}%` : "")
      + (r.hits?.length > 1 ? `｜${r.tg===0 && !r.rnd ? "弹射" : "随机"}段数（主目标起） ${r.hits.join("、")}` : "");''')
    rep('弹射总倍率${r.spread ? `，按在场 ${(r.tw || []).length} 个敌人均分` : ""}', '${r.hits && !r.rnd ? "弹射总倍率" : "总倍率"}')
    # 保存顺序与每段权重。打死敌人时只改派后续未出手的整段，不把溢伤重新平分。
    rep('hits:plan?.counts, firstHit:plan?.first,', 'hits:plan?.counts, firstHit:plan?.first, hitIds:plan && EA?.ord,')
    rep('for (const row of tw) row[1] = ((total - extra) * row[1] + (by.get(row[0]) || 0)) / total;', '''for (const row of tw) {
        row[1] = ((total - extra) * row[1] + (by.get(row[0]) || 0)) / total;
        row[2] *= (total-extra)/total;
      }''')
    anchor = '        if (d.spread && Array.isArray(d.tw) && d.tw.length > 1)'
    rep(anchor, '''        if (d.hits && d.tw?.length && d.hitIds) {
          const order = d.hitIds.map(id=>byId[id]), per = new Map();
          for (const [id,share,part] of d.tw) {
            const z=byId[id], i=d.hitIds.indexOf(id);
            if (!z) continue;
            const fixed=d.total*(share-part);
            if (fixed>1e-9 && ens.includes(z)) hurtEnemy(z,fixed,killer);
            const n=d.hits[i]-(i===0 ? d.firstHit : 0);
            if (n>0) per.set(z,d.total*part/n);
          }
          let cursor=0;
          const rest=d.hits.reduce((s,n)=>s+n,0)-d.firstHit;
          for(let j=0;j<rest;j++){
            const start=order[j%order.length];
            if (!per.has(start)) { cursor++; continue; } // 免疫的段不会转给其他敌人
            let z=null;
            for(let k=0;k<order.length;k++){
              const candidate=order[cursor++%order.length];
              if(candidate && !candidate.gone && !candidate.zcS && candidate.ehx>0 && !utgOn(candidate)){
                z=candidate; break;
              }
            }
            if (!z) break;
            if (!monOf(z)?.immuneDmg) hurtEnemy(z,per.get(z) ?? per.get(start),killer);
          }
          return;
        }
''' + anchor)

    # 银狼：有段数快照时用整数段结算，原有阶段、锁血与承伤转移仍交给 hurtEnemy。
    anchor = '        for (let k = 0; k < 40 && left > 1e-6 && L.length; k++) {'
    rep(anchor, '''        if (d.hits && d.hitIds) {
          const order=d.hitIds.map(id=>byId[id]), weights=new Map(L);
          const n=d.hits.reduce((a,b)=>a+b,0);
          let cursor=0;
          for (let i=0;i<n;i++) {
            let z=null, index=0;
            for (let j=0;j<order.length;j++) {
              index=cursor++ % order.length;
              const u=order[index];
              if (weights.has(u) && !u.gone && !u.zcS && !utgOn(u) && !pend.includes(u) && !pend.includes(bearer(u))) {
                z=u; break;
              }
            }
            if (!z) { why="场上敌人全部受到致命伤害"; break; }
            const share=d.hits[index] ? weights.get(z)/d.hits[index] : 1/n;
            hurtEnemy(z,d.total*share,killer,false,pend);
            left=d.total*(n-i-1)/n;
          }
        } else '''+anchor.lstrip())
