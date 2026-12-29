"""python -B tools/fix371.py index.html （从 tv 370 生成 tv 371）"""
import sys,json
from pathlib import Path
from fixlib import Fix
F=Fix(sys.argv[1],371,None)
rep=F.rep
patch=[]
for cid in [1408,1409,1413]:
    c=F.C[cid]
    for e in c['eff']+[e for g in c['eid'] for e in g['eff']]:
        note=e.get('n','')
        change={}
        if cid==1408 and e.get('t')=='tgd' and e['y']=='energy':
            e['n']=change['note']='天赋：未变身时被敌人攻击或被队友技能选中获得 1 点火种（按技能计）'
        if ((cid==1408 and e.get('bk') in ['hz','yj','e1']) or
            (cid==1413 and e.get('bk') in ['talcd','tcd']) or
            (cid==1409 and e['t']=='hpLoss' and e['y']=='spd')) and not e.get('lse'):
            e['lse']=change['lsEnd']=1
        if cid==1409 and e['y']=='hpup' and e['t']=='start' and e.get('d')==2:
            e['cnt']=change['count']='own'
        if change:patch.append([cid,note,change])
assert len(patch)==12,len(patch)
# 既有单体选中机制不扩展到其他角色；敌方技能只触发白厄天赋能量。
rep('    const healFor = (tg, kind) => {','''    const phainons = U.filter(u => +u.tplId === 1408 && !u.sm && u.kind === "ally");
    const phReady = u => !u.gone && !u.paused && !hasSt(u, "变身");
    const enemyTarget = (src, tg) => {
      if (+tg?.tplId !== 1408 || tg.sm || !phReady(tg) || (src && src.kind !== "enemy")) return;
      const prev = evTarget; evTarget = src;
      try { for (const e of fx(tg,"tgd")) if (e.type === "energy" && !e.eq && e.target === "self") apply(e,tg,tg.color); }
      finally { evTarget = prev; }
    };
    const skillTargets = (src, tr, picked) => {
      const notify = tg => {
        if (!tg || tg === src || tg.gone || (+tg.tplId === 1408 && !phReady(tg))) return;
        const prev = evTarget; evTarget = src;
        try { healFor(tg,"tgd"); } finally { evTarget = prev; }
      };
      notify(picked);
      for (const tg of phainons) {
        if (tg === picked || tg === src || !phReady(tg)) continue;
        const direct = fx(src,tr).some(e => {
          if (e.eq || e.type === "info" || e.target === "self") return false;
          if (e.tgTpl && ![].concat(e.tgTpl).map(Number).includes(1408)) return false;
          if (e.target === tg.id || e.target === "withm:" + tg.id) return true;
          if (!["allies","others"].includes(e.target)) return false;
          // 换目标时清除旧加速的 others 行不代表对全队施法。
          return num(e.value) > 0 || num(e.flat) > 0;
        });
        if (direct) notify(tg);
      }
    };
    const healFor = (tg, kind) => {''')
for start,v in [('      if (k === "skill") { u.skN = num(u.skN)','''      if (k === "skill") {
        u.skN = num(u.skN) + 1; skMarks.push({ t, uid: u.id, n: u.skN });
        const picked = fx(u,k).some(e => e.target === "skpick" || e.target === "skpickm");
        skillTargets(u,k,picked ? byId[skPickTarget(u,u.skN,U)] : null);
      }'''),('      if (usesPick) { const pk = byId[pickFor(u)]','      skillTargets(u,"ult",usesPick ? byId[pickFor(u)] : null);')]:
    line,=[l for l in F.s.splitlines() if l.startswith(start)]
    rep(line,v)
rep('          if (hit) hitSrc = src;', '          if (hit) { hitSrc = src; enemyTarget(src,tg); }')
rep('          if (sk.statusOnly || sk.missAction) tgs = [];','''          if (sk.statusOnly && !sk.missAction) for (const z of new Set(statusTargets)) enemyTarget(actor,z);
          if (sk.statusOnly || sk.missAction) tgs = [];''')
rep('      for (const k of Object.keys(tg.st || {})) endSt(tg, k);','''      const patron = byId[tg.st?.["同袍"]?.by];
      if (+patron?.tplId === 1414) for (const z of U)
        if (!z.gone && z.sm?.owner === patron.id && z.sm.key === "long") summonOff(z);
      for (const k of Object.keys(tg.st || {})) endSt(tg, k);''')
F.finish('第 232 批，技能选中、龙灵退场和回合结束计时',
'<li><b>2026-12-29 · tv 371</b> 按天赋和技能触发条件，白厄被敌人攻击或被队友明确指定、群体施法时获得火种，敌方技能不给暴伤。丹恒•腾荒的同袍倒下时龙灵退场。调整白厄、长夜月、风堇的回合计数，旧配置自动更新，变身时点、速度和伤害可能改变。</li>',
'2026-12-29 tv 371（tools/fix371.py）白厄火种、龙灵退场和三个角色的增益持续回合。')
p=Path(sys.argv[1])
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX371);'
assert s.count(needle)==1
p.write_bytes(s.replace(needle,('const rows = '+json.dumps(patch,ensure_ascii=False)+'; for (const u of s.units || []) for (const [cid,note,changes] of rows) if (+u.tplId === cid) for (const e of u.effects || []) if (e.note === note) Object.assign(e,changes);').encode()))
