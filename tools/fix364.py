"""从 tv 363 生成 tv 364。python -B tools/fix364.py index.html ../data"""
import sys,json
from pathlib import Path
from fixlib import Fix
F=Fix(sys.argv[1],364,sys.argv[2])
rep=F.rep
c=F.C[1221]
assert c['x']['fuaE']==10 and not c['x']['atkUlt']
assert '状态结束时' in F.SK['122103']['desc'] and '无论是否攻击云璃' in F.RK['122106']['desc']
assert '增加3次' in F.RK['122101']['desc']
for p,v in zip(F.SK['122103']['params'],F.DMG['1221']['u']['rnd']):
    assert abs(p[3]*p[6]-v)<1e-6 and p[3]==6
c['notes']=['云璃开大进入格挡。受击时用勘破•灭替换天赋反击，六魂还可在敌人主动施放技能后触发。格挡自然结束时发动勘破•斩（随机目标按主目标），灼毂使下一次斩替换为灭。回能、削韧和伤害均在反击时结算。']
notes={}
for e in c['eff']+[z for r in c['eid'] for z in r['eff']]:
    if '勘破的伤害显示在开大上' in e['n']:
        old=e['n']
        e['n']=old.replace('勘破的伤害显示在开大上','在反击时结算')
        notes[old]=e['n']
anchor='    const fuaHooks = (u, as) => {'
rep(anchor,'''    // 云璃：格挡命中/自然到期二选一。先清状态，避免追击引起的嵌套事件再次触发。
    const yunStrike = (u,enemy,expired=false) => {
      if (!hasSt(u,"格挡") || u.gone) return;
      const enhanced = !expired || !!u.yunUpgrade;
      if (expired) u.yunUpgrade = !u.yunUpgrade;
      endSt(u,"格挡");
      for (const z of U) if (z.kind==="enemy" && z.st?.["嘲讽"]?.by===u.id) endSt(z,"嘲讽");
      const prev=marchAim;
      marchAim = {owner:u,enemy:enemy?.kind==="enemy" && !enemy.gone ? enemy : null};
      try {
        const name = enhanced ? "勘破•灭" : "勘破•斩";
        doFua(u,u.color,(expired && enhanced ? "灼毂：" : "")+"【"+name+"】",false,null,enhanced?"mie":"zhan");
      } finally { marchAim=prev; }
    };
    const yunBonus = e => !e.eq && e.type==="dbuf" && (e.bk==="ult" || e.bk==="zg");
''' + anchor)
rep('      for (const e of fx(u, "ult")) apply(e, u, u.color);','''      const guardCast = +u.tplId===1221 && fx(u,"ult").some(e=>e.type==="state" && e.stKey==="格挡" && num(e.value)>0);
      if (guardCast) ultMarks[ultMarks.length-1].guardCast = true;
      for (const e of fx(u, "ult")) if (!guardCast || !yunBonus(e)) apply(e, u, u.color);''')
rep('if (u.atkUlt !== false) atkAct(u, false, "ult");','if (!guardCast && u.atkUlt !== false) atkAct(u, false, "ult");')
anchor='          if (kind === "hit2" && hadJy != null'
rep(anchor,'''          if (kind==="hit2" && u===tg && +u.tplId===1221 && !e.eq && e.type==="fua" && e.target==="self" && /^天赋：受到敌方攻击后/.test(e.note||"")) {
            if (hasSt(u,"格挡")) yunStrike(u,hitSrc);
            else {
              const prev=marchAim;
              marchAim={owner:u,enemy:hitSrc?.kind==="enemy" ? hitSrc : null};
              try { apply(e,u,u.color); } finally { marchAim=prev; }
            }
            continue;
          }
'''+anchor)
rep('s0.bornT !== turnSeq && --s0.left <= 0) endSt(z, k);','''s0.bornT !== turnSeq && --s0.left <= 0) {
        if (k==="格挡" && +z.tplId===1221 && !z.gone) yunStrike(z,null,true);
        else endSt(z,k);
      }''')
anchor='        const tzs = actor.st && actor.st["嘲讽"]'
rep(anchor,'''        // 仅本次施放开始时已经格挡的六魂云璃。被本次技能直接击中时已结算。
        const guards = U.filter(z=>+z.tplId===1221 && num(z.eid)>=6 && !z.gone && hasSt(z,"格挡")).map(z=>[z,z.st["格挡"]]);
'''+anchor)
anchor='      }\n      if (actor.kind === "enemy" && !FG && !rec.frz && !actor.gone) { const m = monOf(actor), k ='
rep(anchor,'''        if (rec.eskill || !actor.mon) for (const [z,st] of guards) if (z.st["格挡"]===st) yunStrike(z,actor);
'''+anchor)
rep('const doFua0 = (u, color, why, as, yunTech) => {','const doFua0 = (u, color, why, as, yunTech, yunKind) => {')
rep('        stats.fua = (stats.fua || 0) + 1;', '''        stats.fua = (stats.fua || 0) + 1;
        if (yunKind) for (const e of fx(u,"ult")) if (yunBonus(e) && e.bk==="zg") apply(e,u,u.color);''')
rep('        if (yunTech != null) {','''        if (yunKind) {
          const m=marks[marks.length-1];
          m.yunKind=yunKind;
          for (const e of fx(u,"ult")) if (yunBonus(e) && e.bk==="ult") m.db.push([e.mode,e.dsc||"u",num(e.value)]);
        }
        if (yunTech != null) {''')
rep('const fuaHooks = (u, as) => {','const fuaHooks = (u, as, yunKind) => {')
rep('for (const e of fx(w, "fua")) apply(e, w, w.color);','for (const e of fx(w, "fua")) if (!(yunKind && e.bk==="zg" && !e.eq)) apply(e, w, w.color);')
rep('        fuaHooks(u, as);','''        const prevYun=u.yunActive;
        u.yunActive=!!yunKind || yunTech!=null;
        try { fuaHooks(u, as, yunKind); } finally { u.yunActive=prevYun; }''')
rep('      const v = tb[dh]; if (!v) return;', '''      const yun = key==="f" && who.yunActive && +who.tplId===1221;
      const v = tb[yun?"u":dh]; if (!v) return;''')
rep('const ok = z => !z[1] || z[1] === SCK[key]', 'const ok = z => !z[1] || (yun && z[1]==="u") || z[1] === SCK[key]')
rep('    if (!u || tidOf(u) === "1506") return null;', '    if (!u || m?.guardCast || tidOf(u) === "1506") return null;')
rep('const asFollow = rec?.yunTech ||', 'const asFollow = rec?.yunKind || rec?.yunTech ||')
rep('    const e = dmgEntry(owner, rec.yunTech ? "u" : F2K[tidOf(owner)] || "f"); if (!e) return null;', '''    const special = rec.yunKind || rec.yunTech;
    const e = dmgEntry(owner, special ? "u" : F2K[tidOf(owner)] || "f"); if (!e) return null;
    if (special && e.n!=="手动填写") {
      const slash=rec.yunKind==="zhan";
      e.n=slash?"勘破•斩":"勘破•灭";
      e.rnd=slash ? 0 : e.rnd*(num(owner.eid)>=1 ? 1.5 : 1);
    }''')
# Skill03_ForBidUltra 禁止格挡期间重复施放，连开安排等解除再接续。
rep('    const ultQ = {};','''    const ultQ = {};
    const yunBlocked = u => +u.tplId===1221 && hasSt(u,"格挡");''')
rep('const ready = U.filter(u => !u.gone && !u.domP && hasEnergy(u)', 'const ready = U.filter(u => !u.gone && !u.domP && !yunBlocked(u) && hasEnergy(u)')
rep('      if (u.e >= max - 1e-6) castOther(u, where);','''      if (yunBlocked(u)) {
        stats.fails++; addLog(where+u.name+" 开大失败：格挡尚未结束",true,u.color,u.id);
      } else if (u.e >= max - 1e-6) castOther(u, where);''')
rep('      if (!q.length && u.e >= max - 1e-6)', '''      if (yunBlocked(u)) {
        q.push(where+"（连续第 "+k+" 次），");
        addLog(u.name+" 格挡结束且能量足够后继续开大",false,u.color,u.id);
        return;
      }
      if (!q.length && u.e >= max - 1e-6)''')
# 追击后手动开大可能已经挂了新格挡，旧 hit2 不得清掉新状态。
anchor='      const prev = evTarget, prevA = evAmt, prevH = evHc;'
rep(anchor,'''      const yunBefore = kind==="hit2" && +tg?.tplId===1221 ? tg.st?.["格挡"] : null;
'''+anchor)
anchor='          if (kind==="hit2" && u===tg && +u.tplId===1221'
rep(anchor,'''          if (kind==="hit2" && u===tg && +u.tplId===1221 && e.type==="state" && e.stKey==="格挡" && num(e.value)===0 && u.st["格挡"]!==yunBefore) continue;
'''+anchor)
rep('if (hasSt(u,"格挡")) yunStrike(u,hitSrc);','if (yunBefore && u.st["格挡"]===yunBefore) yunStrike(u,hitSrc);')
F.finish('第 226 批，云璃勘破按实际反击时点结算',
 '<li><b>2026-12-23 · tv 364</b> 按云璃终结技、灼毂和星魂说明，开大进入格挡，格挡结束后才可再次开大，勘破在实际反击时结算伤害、回能、削韧和队友联动。受击和六魂敌方主动施法不会重复触发。自然结束的随机目标按主目标。保留手填倍率和追击回能，旧队伍的开大次数和行动顺序可能变化。</li>',
 '2026-12-23 tv 364（tools/fix364.py）云璃 122103、122101、122106 与 Blocking 回调。格挡只占开大记录，勘破走追击记录。')
p=Path(F.P)
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX364);'
assert s.count(needle)==1
p.write_bytes(s.replace(needle,('const names='+json.dumps(notes,ensure_ascii=False)+'; for (const u of s.units||[]) if (+u.tplId===1221) for (const e of u.effects||[]) if (Object.hasOwn(names,e.note)) e.note=names[e.note];').encode()))
