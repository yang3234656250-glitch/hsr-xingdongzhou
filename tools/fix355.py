"""tv 355. python3 tools/fix355.py index.html <StarRailRes index_new/cn>
2026-12-22。依据修饰器、技能和星魂的逐条出处见差异清单第 217 批。
"""
from fixlib import Fix
from pathlib import Path
import sys,json
F=Fix(sys.argv[1],355,sys.argv[2])
rep=F.rep
def change(before,after,start,end):
    a=F.s.index(start)
    b=F.s.index(end,a+len(start))
    section=F.s[a:b]
    assert section.count(before)==1, before
    F.s=F.s[:a]+section.replace(before,after)+F.s[b:]
def line(prefix,new):
    old,=[l for l in F.s.splitlines() if l.startswith(prefix)]
    rep(old,new)

# 旧档只改原模板属性，保留玩家开关、数值和与主目标不同的手动选项。
picks=[1001,1101,1105,1110,1203,1211,1217,1301,1306]
assert '冻结' in F.RK['110402']['desc'] and '狐祈' in F.RK['122504']['desc']
for cid in picks:
    c=F.C[cid]
    found=0
    for e in c['eff']+[e for t in c['eid'] for e in t['eff']]:
        if e['t']=='skill' and e.get('tg')=='$ally':
            e['tg']='skpick'
            found+=1
    assert found
def one(effects,**pairs):
    e,=[e for e in effects if all(e.get(k)==v for k,v in pairs.items())]
    return e
one(F.eid(1222,4)['eff'],tg='lowhp')['tg']='lowhpAll'
rep('if (target === "lowhpc") { const L = U.filter(u => u.kind === "ally" && !u.sm',
    'if (target === "lowhpc" || target === "lowhpAll") { const L = U.filter(u => u.kind === "ally" && (!u.sm || (target === "lowhpAll" && u.sm.mem))')
rep('["lowhpc", "生命值（数值）最低', '["lowhpAll", "当前生命值最低（含忆灵）"], ["lowhpc", "生命值（数值）最低')
# 罗刹的自动战技分成治疗、计数、冷却，必须用同一个治疗前快照。
rep('      if (kind === "hpLoss" && tg && amt > 0) addLost(tg, amt);','''      const low = kind === "hpLoss" && U.some(z => +z.tplId === 1203) ? resolve("lowhp")[0] : null;
      const lowBefore = low ? hpCur(low) : null;
      if (kind === "hpLoss" && tg && amt > 0) addLost(tg, amt);''')
change('          apply(e, u, u.color);','''          if (kind === "hpLoss" && +u.tplId === 1203 && !e.eq && e.hpLEv && low) {
            const save = evTarget, hc = evHc;
            evTarget = low; evHc = lowBefore;
            try { apply(e, u, u.color); } finally { evTarget = save; evHc = hc; }
          } else apply(e, u, u.color);''','    const fireEv =','    // "每次开大时选"')
change('          apply(e, u, u.color);','''          if (key === "atk" && who.sm?.key === "lord" && +u.tplId === 1203 && e.type === "heal" && e.needSt === "结界") {
            evTarget = byId[who.sm.owner] || who;
            try { apply(e, u, u.color); } finally { evTarget = who; }
          } else apply(e, u, u.color);''','    const teamFire =','    const allyAct =')
# 砂金：受击前锁定盾，受击后才结算计数。只给对应命中的局部事件使用，嵌套受击不会污染。
for e in F.C[1304]['eff']:
    if e['t']=='hit' and e.get('hsh')=='e:jy' and e['y']=='count':e['t']='hit2'
rep('const fireEv = (kind, tg, amt) => {','const fireEv = (kind, tg, amt, hadJy) => {')
rep('          if (kind !== "break" && kind !== "ehp50" && !evOk(e, u, tg)) continue;', '''          if (kind !== "break" && kind !== "ehp50" && !evOk(e, u, tg)) continue;
          if (kind === "hit2" && hadJy != null && +u.tplId === 1304 && e.type === "count" && e.hasSh === "e:jy") {
            if (hadJy) apply({ ...e, hasSh: null }, u, u.color);
            continue;
          }''')
line('        if (eff.type === "break" || eff.type === "kill" || eff.type === "hit")', '''        if (eff.type === "break" || eff.type === "kill" || eff.type === "hit") {
          const hit = eff.type === "hit";
          const hadJy = hit && shTrack ? shOf(tg, "jy") > 0 : null;
          if (hit) hitSrc = src;
          fireEv(eff.type, tg);
          if (hit && tg.kind === "ally") {
            if (num(eff.dmg) > 0) takeHit(tg, num(eff.dmg), src); else fireEv("hpLoss", tg);
            if (!tg.gone) fireEv("hit2", tg, null, hadJy);
          }
          continue;
        }''')
# 杰帕德战技冻结独立于冰击破。E1 开关遵从既有概率设置。
rep('if (eff.frz && !tg.frozen) { tg.frozen = true;', '''if (eff.frz && !tg.frozen) {
            if (+own.tplId === 1104 && +own.eid >= 2 && eff.trigger === "skill") tg.gepFreeze = own.id;
            tg.frozen = true;''')
rep('if (rec.frz) pull(actor, 5000);','''if (rec.frz) {
        pull(actor, 5000);
        const gep = byId[actor.gepFreeze]; delete actor.gepFreeze;
        if (gep) apply({id: "gepSlow", type: "spd", target: actor.id, mode: "pct", value: -20, duration: 1, count: "own", bk: "gepSlow"}, gep, gep.color);
      }''')
F.eid(1104,2)['notes'].append('战技的冻结解除后目标减速 20%，持续 1 回合。需启用战技冻结。')
rep('en.frozen = false;', 'en.frozen = false; delete en.gepFreeze;', F.s.count('en.frozen = false;'))
# 相邻持续伤害逐个结算防御、扣血、dotHit；从实际出伤者身旁取敌人，不从选中目标取。
rep('const mk = m => { const r = { t, uid: o.id, en: en.id, k: d.k, mult: m, stat: d.stat, why, db: dbSnap(o, en), edb: edbSnap(en), defIg: num(d.defIg), seq: seq++, ebk: toughMax(en) > 0 ? !!en.broken : undefined };',
    'const mk = (m, target = en) => { const r = { t, uid: o.id, en: target.id, k: d.k, mult: m, stat: d.stat, why, db: dbSnap(o, target), edb: edbSnap(target), defIg: num(d.defIg), seq: seq++, ebk: toughMax(target) > 0 ? !!target.broken : undefined };')
line('      if (why === "turn" && num(d.adjV)', '''      const hits = [en];
      if (why === "turn" && num(d.adjV) > 0) {
        const live = U.filter(z => z.kind === "enemy" && !z.gone && !utgOn(z)), i = live.indexOf(en);
        if (i >= 0) for (const z of [live[i-1], live[i+1]]) if (z) {
          mk(num(d.adjV) / 100, z).adj = 1; hits.push(z);
        }
      }''')
change('try { for (const u of U)', 'try { for (const hit of hits) { evTarget = hit; for (const u of U)', '    const dotHit =','    const dotTick =')
change('apply(e, u, u.color); } }','apply(e, u, u.color); } } }','    const dotHit =','    const dotTick =')
# 去重需同时匹配来源和状态，保留只有易伤、没有状态的自定义方案。
line('      for (const z of en.buffs || []) if ((z.kind === "d" && NEGST', '''      for (const z of en.buffs || []) if ((z.kind === "d" && NEGST.includes(z.st) && num(z.v) > 0) || (!z.kind && num(z.v) < 0)) {
        const id = +byId[z.src]?.tplId;
        const sn = id === 1301 && z.key === z.src + ":zm:dvuln" ? "酩酊" :
                   id === 1307 && z.key === z.src + ":jl:dvuln" ? "揭露" : null;
        if (sn && en.st?.[sn]?.by === z.src) continue;
        if (id === 1223 && z.key === z.src + ":bzu:dvuln" && en.buffs.some(b => b.key === z.src + ":bz:dvuln")) continue;
        k.add("b:" + z.key);
      }''')
# 忘归人 E4、E6。扩散不重复给主目标，状态结束时只移除扩散的副本。
F.eid(1225,4)['eff'].append(dict(y='dbuf',d=0,t='skill',tg='skpick',m='bkd',v=20,mv=1,bk='hq',
    n='E4：持有【狐祈】的我方目标造成的击破伤害提高 20%'))
one(F.eid(1225,6)['eff'],bk='zz')['tg']='ehit'
rep('      if (eff.mv && bk && !teamT && !onEnemy)', '''      const fox = bk === "hq" && +src?.tplId === 1225 && +src.eid >= 6 && hasSt(src, "炽灼") && tgs[0];
      if (fox) tgs = resolve("allies", src).filter(z => !z.gone && (!z.sm || z.sm.mem));
      if (eff.mv && bk && !teamT && !onEnemy)''')
rep('if (eff.ownOnly && src) b.oo = 1;', '''if (fox && tg !== fox) b.fox = src.id;
        if (eff.srcS) b.converted = true;
        if (eff.ownOnly && src) b.oo = 1;''')
change('      delete u.st[k];','''      delete u.st[k];
      if (k === "炽灼" && +u.tplId === 1225) for (const z of U) z.buffs = z.buffs.filter(b => b.fox !== u.id);''','    const endSt =','    const tickSt =')
# 攻击 / 暴伤换算只读直接属性，普通附加伤害则读当时完整攻击力。
rep('        if ((k === "cr" || k === "cd") && eff.srcBt && !dbAmtG)', '''        const convert = (k === "cd" && eff.mode === "cd" && [1101,1306,1413].includes(+o.tplId)) ||
          (k === "atk" && !eff.srcBt && [1309,1412,1414,8009,8010].includes(+o.tplId));
        if (convert && !dbAmtG) {
          dbAmtG = 1;
          try {
            const direct = dbSnap(o, null, false, true);
            if (k === "cd") x += dsum(direct, "cd", "");
            else x = num(statVal(o, "atk")) + num(statVal(o, "atkB")) * dsum(direct, "atkP", "") / 100 + dsum(direct, "atkF", "");
          } finally { dbAmtG = 0; }
        }
        if ((k === "cr" || k === "cd") && eff.srcBt && !dbAmtG)''')
rep('const dbSnap = (u, en, noT) =>','const dbSnap = (u, en, noT, direct) =>')
rep('(!dbOnly || ecEn(b))','(!direct || !b.converted) && (!dbOnly || ecEn(b))',2)
rep('    const reSnap = (rec, a) =>', '''    const xrSources = U.filter(o => !o.sm && o.kind === "ally" && (XR[tidOf(o)] || []).some(r => r.st === "sk" || r.st?.startsWith("tid:")));
    const snapRiders = rec => {
      if (!xrSources.length) return;
      rec.xrAtk = {}; rec.xrPick = {};
      for (const o of xrSources) {
        rec.xrPick[o.id] = skPickTarget(o, Math.max(1, num(o.skN)), U);
        for (const r of XR[tidOf(o)]) {
          const z = r.st === "sk" ? byId[rec.xrPick[o.id]] : r.st?.startsWith("tid:") ? U.find(x => tidOf(x) === r.st.slice(4)) : null;
          if (!z || rec.xrAtk[z.id] != null) continue;
          const sn = dbSnap(z);
          rec.xrAtk[z.id] = num(statVal(z, "atk")) + num(statVal(z, "atkB")) * dsum(sn, "atkP", "") / 100 + dsum(sn, "atkF", "");
        }
      }
    };
    const reSnap = (rec, a) =>''')
rep('rec.db = snapOf(a); rec.dbX = dbX(a);','snapRiders(rec); rec.db = snapOf(a); rec.dbX = dbX(a);',2)
rep('const by = st === "sk" ? skPickAt(o, rec) :','const by = st === "sk" ? (allies.find(z => z.id === rec.xrPick?.[o.id]) || skPickAt(o, rec)) :')
rep('const sv = by ? pick(by, "atk") :','const sv = by ? (rec.xrAtk?.[by.id] ?? pick(by, "atk")) :')
# 视为追击的攻击同时使用敌人追击易伤。貊泽旧 bzu 是自己终结技的兼容条目，不能重复计入。
rep('    const EDB1 = (EDB.some', '''    const asFollow = (e.key === "u" || e.key === "u2" || e.key === "b" || e.key === "s") &&
      (u.effects || []).some(x => !x.off && x.type === "fua" && x.mode === "as" && x.trigger === ({u:"ult",u2:"ult",b:"basic",s:"skill"})[e.key]);
    const EDB1 = (EDB.some''')
rep(': EDB).filter(ooOk);', ''': EDB).filter(ooOk).filter(x =>
      !(asFollow && tidOf(u) === "1223" && x.oo === AID && x[1] === "u" && x[0] === "vuln" && EDB.some(z => z[0] === "vuln" && z[1] === "f" && z[2] === x[2])));''')
rep('ED = st => dsum(EDB1, st, e.key) + asS(EDB1, st) + dEl(EDB1, st);',
    '''ED = st => dsum(EDB1, st, e.key) + asS(EDB1, st) + dEl(EDB1, st) +
      (asFollow ? EDB1.reduce((sum, x) => sum + (x[0] === st && x[1] === "f" ? num(x[2]) : 0), 0) : 0);''')
# 貊泽 E1 与充能消耗共用命中判断。优先于最后一点充能的扣除。
mz=one(F.eid(1223,1)['eff'],y='energy',t='atk')
mz.update(hbk='bz',pri=1)
F.eid(1223,1)['eff'].append(dict(mz,aw='self',aa='ult',n='E1：自己的终结技命中【猎物】触发附加伤害时回 2 点能量'))
one(F.XR['1223'],k='tf')['n']='天赋：队友攻击或貊泽自己的终结技命中【猎物】时造成附加伤害'
rep('if (who === "other" && o === u) continue;', '''if (who === "other" && o === u && !(r.flag2 === "mz" && ["u","u2"].includes(e.key))) continue;''')
# 刻律德菈征服者
for e in F.C[1412]['eff']:
    if e['y']=='spd' and e['t']=='skill' and e['v']==20 and e['d']==3:e.update(cnt='own',lse=1)
# 队友或敌人身上的常规限时效果按持有者计回合；结界和明确按施放者计时的保持原状。
timers={}
for cid in [1101,1202,1211,1217,1225,1006,1106,1210,1301,1307]:
    c=F.C[cid]
    for e in c['eff']+[z for x in c['eid'] for z in x['eff']]:
        if e['y']!='dbuf' or e.get('cnt') or not e.get('d') or e.get('lse'):continue
        if e.get('tg') not in ['skpick','ultpick','ehit','enemies','efirst']:continue
        if e.get('m') not in ['dmg','atkP','atkF','be','defRed','resRed','vuln','wkn','eatk']:continue
        if e.get('bk','').startswith('st:') or e.get('ns') or e.get('sc')=='u':continue
        e['cnt']='own'
        timers.setdefault(str(cid),[]).append(e['n'])
print(timers)
# 强化藿藿：MAvatar_Advanced_Huohuo_Passive_HealHP 的六处分支都是 PointB3 回能再治疗。
rep('    const doHeal = (eff, src, srcColor) => {','''    let huohuoHeals = null;
    const doHeal = (eff, src, srcColor) => {''')
rep('      const parts = tgs.map(tg => [tg, healAmt(','''      if (huohuoHeals && +src?.tplId === 1217 && eff.needSt === "禳命" && eff.trigger === "aTurn")
        huohuoHeals.set(src, (huohuoHeals.get(src) || 0) + tgs.length);
      const parts = tgs.map(tg => [tg, healAmt(''')
change('      const prev = evTarget, prevA = evAmt;', '''      const savedHeals = huohuoHeals;
      huohuoHeals = key === "aTurn" || key === "aUlt" ? new Map() : null;
      const prev = evTarget, prevA = evAmt;''','    const teamFire =','    const allyAct =')
change('          if (key === "atk" && who.sm?.key', '''          if (huohuoHeals && +u.tplId === 1217 && e.type === "energy" && e.needSt === "禳命" && e.trigger === "aTurn") {
            for (let j = 0; j < (huohuoHeals.get(u) || 0); j++) apply(e, u, u.color);
            continue;
          }
          if (key === "atk" && who.sm?.key''','    const teamFire =','    const allyAct =')
change('finally { evTarget = prev;', 'finally { huohuoHeals = savedHeals; evTarget = prev;', '    const teamFire =','    const allyAct =')
# 桑博首段固定主目标，随后依次分配各段（多目标均摊近似，E1 接续第六段）。
change('      for (const tg of resolve(eff.target, src)) {','''      const bounce = +src?.tplId === 1108 && eff.type === "dot" && eff.trigger === "skill" && eff.bk === "fh" && eff.target === "efirst";
      const scatter = bounce ? ENo() : null;
      const counts = new Map();
      if (bounce && scatter.length) {
        const first = eff.eq === "e1" ? 5 : 0;
        for (let j = first; j < first + Math.max(1, num(eff.stAdd,1)); j++) {
          const enemy = scatter[j % scatter.length]; counts.set(enemy, (counts.get(enemy) || 0) + 1);
        }
      }
      for (const tg of bounce ? counts.keys() : resolve(eff.target, src)) {''','      const shGave = new Set();','        if (eff.type === "dot")')
change('add = Math.max(1, Math.round(num(Array.isArray(eff.saE)', 'add = counts.get(tg) || Math.max(1, Math.round(num(Array.isArray(eff.saE)', '        if (eff.type === "dot")', '        if (eff.type === "dotx")')
# 开局秘技直接沿用【勘破•灭】的终结技倍率与弹射。增伤只挂到该条记录。
rep('const doFua0 = (u, color, why, as) => {','const doFua0 = (u, color, why, as, yunTech) => {')
rep('        if (fn) log[log.length - 1].fm = marks[marks.length - 1];','''        if (yunTech != null) {
          const m = marks[marks.length - 1];
          m.yunTech = true; m.db = [...m.db, ["dmg", "", yunTech]];
        }
        if (fn) log[log.length - 1].fm = marks[marks.length - 1];''')
rep('const e = dmgEntry(owner, F2K[tidOf(owner)] || "f");','const e = dmgEntry(owner, rec.yunTech ? "u" : F2K[tidOf(owner)] || "f");')
rep('const asFollow = (e.key === "u"', 'const asFollow = rec?.yunTech || (e.key === "u"')
rep('    const doDBuf = (eff, src, srcColor, v) => {','''    const doDBuf = (eff, src, srcColor, v) => {
      if (+src?.tplId === 1221 && eff.bk === "tech" && eff.trigger === "start" && !eff.eq) {
        doFua(src, srcColor, "秘技后发先至【勘破•灭】", false, v); return;
      }''')
# 花火的敌方全体增益属于花火。在虚拟敌人上保留一份同源快照，供重新登场者继承。
rep('      if (onEnemy && !tgs.length) tgs = [EV0];','''      const sparkAura = +src?.tplId === 1306 && eff.target === "enemies" && ["hx","mg","e2"].includes(eff.bk);
      if (sparkAura && !tgs.includes(EV0)) tgs.push(EV0);
      if (onEnemy && !tgs.length) tgs = [EV0];''')
rep('if (eff.srcS) b.converted = true;', 'if (eff.srcS) b.converted = true; if (sparkAura) b.sparkAura = true;')
rep('    const fireAll = (key, tgt, frozenSkip = false) => {','''    const fireAll = (key, tgt, frozenSkip = false) => {
      if (key === "eIn" && tgt && tgt !== EV0 && tgt.kind === "enemy") {
        for (const b of EV0.buffs) if (b.sparkAura && !tgt.buffs.some(z => z.key === b.key)) tgt.buffs.push({ ...b });
      }''')
rep('        if (eff.type === "advance" && tg.sm', '''        if (eff.type === "advance" && tg === src && eff.trigger === "skill" && eff.target === "skpick" && [1101,1306].includes(+src.tplId)) continue;
        if (eff.type === "advance" && tg.sm''')
rep('        if (yunTech != null) {','        snapRiders(marks[marks.length - 1]);\n        if (yunTech != null) {')
rep('      addLog(`${why}${u.name} 开大`','      snapRiders(ultMarks[ultMarks.length - 1]);\n      addLog(`${why}${u.name} 开大`')
def table(name):
    return F.s.split('const '+name+' = ')[1].split(';')[0]
tgh,hits=[json.loads(table(name)) for name in ['TGH','HITS']]
for cid in ['1213','1308']:
    assert 'f' not in tgh[cid]
    tgh[cid]['f']=[0,30,0]
hits['1213']['f']=[.16]*5+[.2]
# 121310 / 121312：AvatarSkillConfig ShowStanceList、SPBase，Skill12/13_Phase02 主目标 DamagePercentage。
for rank,skill,name,tg,split in [(2,'121310','天矢阴',[90,0,30],[.2]*5),(3,'121312','盘拏耀跃',[120,0,60],[.142]*6+[.148])]:
    key='dh'+str(rank)
    tgh['1213'][key]=tg
    hits['1213'][key]=split
    vals=[F.prm(skill,lv) for lv in range(1,11)]
    F.DMG['1213'][key]=dict(F.DMG['1213']['b2'],n=name,tg=2,v=[x[0] for x in vals],adj=[x[1] for x in vals])
F.C[1213]['notes'][0]+='。每次强普可选瞬华 / 天矢阴 / 盘拏耀跃，后两档按固有消耗及回能结算。'
rep('    if (t.dataset.tact !== undefined) {','''    if (t.dataset.dh !== undefined) {
      const u = S.units[+t.dataset.dh], k = t.dataset.k;
      u.dhOv = {...u.dhOv};
      if (+t.value > 1) u.dhOv[k] = +t.value; else delete u.dhOv[k];
      renderEditor(); update(); return;
    }
    if (t.dataset.tact !== undefined) {''')
rep('${opt(opts, a.act)}</select></label>${sw}', '''${opt(opts, a.act)}</select></label>${+u.tplId === 1213 && a.act === "ebasic" ?
          `<select data-dh="${i}" data-k="${k}" aria-label="${when}的强化档位" title="先用逆鳞，余下消耗战技点。后两档按各自技能回能。">${opt([[1,"瞬华 · 1"],[2,"天矢阴 · 2"],[3,"盘拏耀跃 · 3"]],a.dh || 1)}</select>` : ""}${sw}''')
rep('delete u.ebasicE; delete u.fuaE;', 'delete u.ebasicE; delete u.dhOv; delete u.fuaE;',2)
rep('      const a = byId[rec.uid]; curRec = rec; if (!a) return;', '''      const a = byId[rec.uid]; curRec = rec; if (!a) return;
      if (+a.tplId === 1213 && rec.act === "ebasic") {
        const d = a.dhOv?.[rec.extra ? "x"+rec.xn : rec.turn];
        rec.dh = d === 2 || d === 3 ? d : 1;
      }''')
rep('    const actE = (u, act) => { const k =','''    const actE = (u, act) => {
      if (act === "ebasic" && curRec?.uid === u.id && curRec.dh > 1) return curRec.dh === 3 ? 40 : 35;
      const k =''')
rep('      u.acting = true;\n      { const L = u.effects.filter(e => trig(e, k)', '''      const dh = type === "ebasic" && curRec?.uid === u.id ? curRec.dh : 0;
      let dhShort = false;
      if (dh > 1) {
        const use = u.effects.find(e => trig(e,"ebasic") && !e.eq && e.type === "count" && e.needCnt);
        const pay = u.effects.find(e => trig(e,"ebasic") && !e.eq && e.type === "sp" && e.ltCnt);
        const scales = use ? Math.min(dh, num(u.cnt)) : 0;
        if (scales) apply({...use,value:-scales},u,u.color);
        if (pay && dh > scales) {
          dhShort = sp < dh - scales;
          if (dhShort) stats.spShort++;
          apply({...pay,ltCnt:null,value:scales-dh},u,u.color);
        }
      }
      u.acting = true;
      { const L = u.effects.filter(e => !(dh > 1 && !e.eq && e.trigger === "ebasic" && ((e.type === "sp" && e.ltCnt) || (e.type === "count" && e.needCnt))) && (trig(e, k)''')
rep('&& trig(e, "ebasic"))); if (L.some','&& trig(e, "ebasic")))); if (L.some')
rep('const short = useSP(u, type);','const short = useSP(u, type) || dhShort;')
rep('      const tb = T0 && key ? (TGH[T0.id] || {})[key] : null;', '''      if (key === "b2" && curRec?.uid === who.id && curRec.dh > 1) key = "dh" + curRec.dh;
      const tb = T0 && key ? (TGH[T0.id] || {})[key] : null;''')
change('      const v = tb[key]; if (!v) return;', '''      const dh = key === "b2" && curRec?.uid === who.id && curRec.dh > 1 ? "dh"+curRec.dh : key;
      const v = tb[dh]; if (!v) return;''','    const toughHit =','    const dotHit =')
change('(HITS[String(T0.id)] || {})[key]','(HITS[String(T0.id)] || {})[dh]','    const toughHit =','    const dotHit =')
rep('const LVK = { b: "b", b2: "b",','const LVK = { dh2: "b", dh3: "b", b: "b", b2: "b",')
rep('const e = dmgEntry(u, dmgKey(a, u)); if (e) r = dmgCalc(u, e, a);','''const e = dmgEntry(u, a.dh > 1 ? "dh"+a.dh : dmgKey(a, u)); if (e) r = dmgCalc(u, a.dh > 1 ? {...e,key:"b2"} : e, a);''')
rep('const sp = (HITS["1213"] || {})[e.key]', 'const sp = (HITS["1213"] || {})[rec?.dh > 1 && e.key === "b2" ? "dh"+rec.dh : e.key]')
# 六魂只在三档时进入快照，nxUse 同步只消费三档。
rep('b.kind === "d" && (!direct || !b.converted)', '''b.kind === "d" &&
        !(+u.tplId === 1213 && b.key === u.id+":e6:dresPen" && curRec?.dh !== 3) && (!direct || !b.converted)''')
rep('b.nx && b.at < actSeq && (b.nx === "a"', 'b.nx && !(+who.tplId === 1213 && b.key === who.id+":e6:dresPen" && curRec?.dh !== 3) && b.at < actSeq && (b.nx === "a"')
# 叱咤按每段攻击前的层数加权。四魂在下次自己回合结束才移除。
rep('      if (dh > 1) {\n        const use', '''      if (dh > 1) {
        const cz = u.effects.find(e => e.bk === "cz" && e.type === "dbuf");
        if (cz?.off) {
          const prev = u.buffs.find(b => b.key === u.id+":czAuto:dcd"), old = prev?.layers || 0;
          const split = HITS["1213"]["dh"+dh], step = num(cz.value)/4;
          curRec.cz = split.reduce((s,x,i) => s+x*Math.min(4-old,Math.max(0,i-2))*step,0);
          curRec.czNext = Math.min(4,old+split.length-3);
          curRec.czStep = step;
        }
        const use''')
rep('if (tgE) tglUp(tgE, who);', '''if (tgE) tglUp(tgE, who);
      if (!fromFua && act === "ebasic" && curRec?.uid === who.id && curRec.czNext) {
        const key = who.id+":czAuto:dcd";
        who.buffs = who.buffs.filter(b => b.key !== key);
        who.buffs.push({key,kind:"d",src:who.id,st:"cd",sc:"",v:curRec.czNext*curRec.czStep,layers:curRec.czNext,
          own:true,left:+who.eid>=4?2:1,expire:Infinity});
      }
     ''')
rep('cd = num(u.cd, 50) + D("cd"), bonus','cd = num(u.cd, 50) + D("cd") + (e.key === "b2" ? num(rec?.cz) : 0), bonus')
for name,tb in [('TGH',tgh),('HITS',hits)]:rep(table(name),json.dumps(tb,separators=(',',':')))
rep('  function skPickTarget(src, n, units) {','''  const fuaEnergy = u => u.fuaE == null || u.fuaE === "" ? (+u.tplId === 1213 && u.ex ? 5 : 0) : num(u.fuaE);
  function skPickTarget(src, n, units) {''')
rep('num(u.fuaE) > 0','fuaEnergy(u) > 0',2)
rep('addEnergy(u, num(u.fuaE), true)','addEnergy(u, fuaEnergy(u), true)')
rep('["追加攻击", num(u.fuaE)','["追加攻击", fuaEnergy(u)')
rep('value="${u.fuaE ?? ""}" placeholder="0"', 'value="${u.fuaE ?? ""}" placeholder="${+u.tplId === 1213 && u.ex ? 5 : 0}"')
# 飞霄按前六段平均 2.5 层、最后一击 5 层。保留旧档开关及自定义满层值。
fx=one(F.eid(1220,1)['eff'],bk='e1')
oldFx=fx['n']
fx['n']='E1：终结技按前六段 0～5 层、最后一击 5 层加权，填写满层增幅（默认关闭）'
vals=[F.prm('122003',lv) for lv in range(1,16)]
assert [v[3] for v in vals]==F.DMG['1220']['u']['v']
rep('      if (eff.hitsF && src)', '''      if (+src?.tplId === 1220 && eff.eq === "e1" && eff.bk === "e1" && eff.mode === "xtra") {
        const i = Math.max(0, Math.min(14, dmgLv(src, "u") - 1));
        v *= (1 + FINAL[i] / DMG["1220"].u.v[i]) / 2;
      }
      if (eff.hitsF && src)'''.replace('FINAL',json.dumps([v[0] for v in vals])))
# 雪衣：只统计真的扣掉的韧性。嵌套攻击返回后恢复外层计数。
xy=F.C[1214]['eff'][1]
oldX=xy['n']
xy.update(tcut=1,n='天赋：自己攻击每削减 10 点韧性叠 1 层恶报，不足 10 点按 1 层（需敌人韧性）')
xy.pop('off')
rep('en.tcur -= amt; lastCut += amt;', 'en.tcur -= amt; lastCut += Math.min(t0, amt);')
rep('const atkAct = (who, fromFua, act) => { atkCtx', 'const atkAct = (who, fromFua, act) => { const outerCut = lastCut; atkCtx')
rep('lkAdd(who); };','lkAdd(who); lastCut = outerCut; };')
rep('      if (eff.tCut && U.some', '''      if (eff.tCut && +src?.tplId === 1214 && eff.nf && eff.type === "count") {
        if (!(lastCut > 0)) return;
        val *= Math.ceil(lastCut / 30 - 1e-9);
      }
      if (eff.tCut && U.some''')
rep('toughHit(who, fromFua ? "f" : ACT2K[act]);', '''toughHit(who, fromFua ? "f" : ACT2K[act]);
      if (!fromFua && act === "ult" && +who.tplId === 1214 && lastCut > 0) {
        const manual = who.effects.find(e => e.bk === "ultb" && e.type === "dbuf");
        const mark = ultMarks.findLast(m => m.uid === who.id && m.t === t);
        if (mark && manual?.off) mark.db.push(["dmg","u",num(manual.value) * Math.min(4, Math.ceil(lastCut / 30 - 1e-9)) / 4]);
      }
     ''')
# 追击易伤主目标和相邻同一套规则，按来源识别貊泽的旧兼容项。
rep('((a0, oo) => oo ? Object.assign(a0, { oo }) : a0)', '''((a0, oo) => {
        if (b.key === b.src + ":bz:dvuln") a0.prey = b.src;
        if (b.key === b.src + ":bzu:dvuln") a0.preyUlt = b.src;
        return oo ? Object.assign(a0, { oo }) : a0;
      })''',2)
a=F.s.index('    const EDB1 = (EDB.some')
b=F.s.index('    const asK =',a)
rep(F.s[a:b],'''    const enemyBuffs = L => L.filter(x => ooOk(x) && (!x[3] || x[3].includes(EL1)) &&
      !(asFollow && x.preyUlt && L.some(z => z.prey === x.preyUlt)));
    const EDB1 = enemyBuffs(EDB);
''')
rep('ED = st => dsum(EDB1, st, e.key) + asS(EDB1, st) + dEl(EDB1, st) +','enemySum = (L, st) => dsum(L, st, e.key) + asS(L, st) + dEl(L, st) +')
rep('(asFollow ? EDB1.reduce','(asFollow ? L.reduce')
rep('(asFollow ? L.reduce((sum, x) => sum + (x[0] === st && x[1] === "f" ? num(x[2]) : 0), 0) : 0);','(asFollow ? L.reduce((sum, x) => sum + (x[0] === st && x[1] === "f" ? num(x[2]) : 0), 0) : 0), ED = st => enemySum(EDB1, st);')
line('        const L = (EA.m[id] || []).filter(ooOk)', '        const L1 = enemyBuffs(EA.m[id] || []), E2 = st => enemySum(L1, st);')
rep('        if (r.flag2 && !DB0.some','''        if (r.flag2 === "mz" && rec?.eAll) {
          const A = rec.eAll, tb = TGH[tidOf(u)]?.[e.key];
          if (!A.ord.some((id,i) => (!tb || tb[1] || (i === 0 ? tb[0] : i <= A.na && tb[2])) &&
              (A.m[id] || []).some(x => x.prey === o.id))) continue;
        }
        if (r.flag2 && !DB0.some''')
# 强化银狼 E4 按各自负面个数及该目标实际伤害占比，合计和扣血使用同一分配。
F.XR['1006'][0]['n']=F.XR['1006'][0]['n'].replace('按主目标当时的负面效果数','按每个目标当时的负面效果数')
line('        if (r.negN)', '''        if (r.negN) {
          const A = rec?.eAll, cap = num(r.negN);
          if (tidOf(o) === "1006" && r.k === "e4" && e.tg === 3 && c.tw && A?.ng && e.v > 0) {
            for (const [id, share] of c.tw) {
              const amt = c.mainDmg * share * v / e.v * Math.min(cap, num(A.ng[id]));
              if (amt > 0) parts.push({ n: "【强化版】E4", amt, target: id });
            }
            continue;
          }
          v *= A?.ng && A.ord.length ? Math.min(cap, num(A.ng[A.ord[0]])) : cap;
          if (!(v > 0)) continue;
        }''')
rep('riderDmg(u, e, rec, DB0, { base, mainDmg,','riderDmg(u, e, rec, DB0, { tw, base, mainDmg,')
rep('    return { total, reF, reTxt, xr,','''    if (tw && total > 0 && xr?.parts.some(p => p.target)) {
      const by = new Map(); let extra = 0;
      for (const p of xr.parts) if (p.target) {
        const amount = p.amt * swScoreM * reF;
        by.set(p.target,(by.get(p.target) || 0) + amount); extra += amount;
      }
      for (const row of tw) row[1] = ((total - extra) * row[1] + (by.get(row[0]) || 0)) / total;
    }
    return { total, reF, reTxt, xr,''')
# 同步模板及原说明，用户改写过的文字保留。
notes={}
for i,n in [(1,'强普消耗：瞬华 1 点，天矢阴 2 点，盘拏耀跃 3 点，优先使用逆鳞'),(2,'强化普攻时先消耗逆鳞，剩余费用支付战技点'),(4,'叱咤：天矢阴 / 盘拏耀跃从第 4 段起每段前加 1 层暴伤，最多 4 层（自动计算，启用则按固定满层）')]:
    e=F.C[1213]['eff'][i]
    notes[e['n']]=n
    e['n']=n
for cid in [1108,1101,1306,1413,8009,8010,1214,1203]:
    c=F.C[cid]
    for e in c['eff']+[z for x in c['eid'] for z in x['eff']]:
        old=e.get('n','')
        new=old.replace('都按打在主目标上；多个敌人时游戏里随机分散','首段主目标，随后依次均分').replace('按卡片面板暴伤','含直接暴伤增益，不含换算暴伤').replace('按卡片上的暴击伤害','含直接暴伤增益，不含换算暴伤').replace('按卡片面板攻击力','含直接攻击力增益，不含换算攻击力').replace('按满额写，需要时启用','有敌人韧性时自动计算，启用则固定按满额').replace('罗刹立即对其触发','罗刹立即对生命百分比最低的目标触发')
        if new!=old:
            notes[old]=new
            e['n']=new
# 仅替换与原来第一条同目标的关联项。不同的手动绑定保持不变。
pickNames={}
for cid in picks:
    c=F.C[cid]
    pickNames[str(cid)]=[e['n'] for e in c['eff']+[z for x in c['eid'] for z in x['eff']] if e['t']=='skill' and e.get('tg')=='skpick']
migrate='''const notes = NOTES, picks = PICKS, timers = TIMERS;
    for (const u of s.units) {
      if (u.kind !== "ally" || u.sm) continue;
      const id = tidOf(u), L = u.effects || [];
      if (picks[id]) {
        const linked = L.filter(e => e.trigger === "skill" && picks[id].includes(notes[e.note] || e.note));
        const first = linked[0]?.target;
        const old = first === "self" ? u.id : first;
        if (old && s.units.some(z => z.id === old && z.kind === "ally")) {
          if (!Array.isArray(u.skTargets)) u.skTargets = [];
          if (!u.skTargets[0]) u.skTargets[0] = old;
          for (const e of linked) if (e.target === first) e.target = "skpick";
        }
      }
      for (const e of L) {

        if (id === "1220" && e.eq === "e1" && e.note === "OLDFX") e.note = "NEWFX";
        if (id === "1214" && !e.eq && e.note === "OLDXY" && e.off && +e.value === 1) { e.note = "NEWXY"; e.tCut = 1; e.off = false; }
        if (timers[id]?.includes(e.note) && e.type === "dbuf") e.count = "own";
        if (Object.hasOwn(notes,e.note)) e.note=notes[e.note];
        if (id === "1412" && !e.eq && e.type === "spd" && e.trigger === "skill" && +e.duration === 3 && +e.value === 20) { e.count = "own"; e.lsEnd = 1; }
        if (id === "1222" && e.eq === "e4" && e.type === "heal" && e.target === "lowhp") e.target = "lowhpAll";
        if (id === "1304" && e.type === "count" && e.trigger === "hit" && e.hasSh === "e:jy") e.trigger = "hit2";
        if (id === "1225" && e.eq === "e6" && e.bk === "zz" && e.target === "enemies") e.target = "ehit";
        if (id === "1223" && e.eq === "e1" && e.needSt === "猎物" && e.type === "energy") { e.hitBk = "bz"; e.pri = 1; }
      }
      if ((id === "1225" && +u.eid >= 4) || (id === "1223" && +u.eid >= 1)) {
        const rank = id === "1225" ? 4 : 1;
        const raw = tplOf(u).eid.find(x => x.r === rank).eff.at(-1);
        if (!L.some(e => e.eq === "e" + rank && e.note === raw.n)) {
          const [e] = dbEffects([raw], u, "e"+rank, 1);
          if (id === "1223" && L.some(x => x.eq === "e1" && x.hitBk === "bz" && x.off)) e.off = true;
          L.push(e);
        }
      }
    }'''.replace('NOTES',json.dumps(notes,ensure_ascii=False)).replace('OLDFX',oldFx).replace('NEWFX',fx['n']).replace('OLDXY',oldX).replace('NEWXY',xy['n']).replace('PICKS',json.dumps(pickNames,ensure_ascii=False)).replace('TIMERS',json.dumps(timers,ensure_ascii=False))
F.finish('第 217 批：逐次战技选人、受击、治疗、持续伤害和增益',
'''<li><b>2026-12-22 · tv 355</b> 布洛妮娅、花火、三月七、娜塔莎、玲可、罗刹、白露、藿藿、加拉赫可按每次战技选择队友。旧方案沿用原目标，手动分开指定的效果仍单独生效。按技能和星魂配置修正罗刹自动治疗与神君、灵砂四魂选人、藿藿按治疗次数回能、砂金受击后叠盲注、杰帕德二魂解冻减速、貊泽一魂与忘归人四、六魂。桑博弹射首段打主目标，随后按顺序均摊。修正强化银狼四魂按每个敌人的负面数结算、黑天鹅相邻持续伤害、花火增益继承、追击易伤、负面计数、跨角色属性换算、刻律德菈等增益计时。雪衣有敌人韧性时按实际削韧量叠恶报和计算终结技增伤，手动满额优先。飞霄一魂启用时按分段加权。饮月可逐次选三档强普，二、三档按固有费用与回能结算，先抵扣逆鳞。补饮月奇缘追击回能与分段、饮月和黄泉奇缘削韧。勾选云璃秘技时结算一次勘破•灭。旧方案的出手、治疗、能量、击破和伤害可能变化。</li>''',
'2026-12-22 tv 355（tools/fix355.py）。第 217 批，技能选人、受击回能、治疗、击破、追加攻击及持续伤害，按差异清单逐项校对。')
p=Path(F.P)
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX355);'
assert s.count(needle)==1
p.write_bytes(s.replace(needle,migrate.replace('\n','\r\n' if b'\r\n' in s else '\n').encode()))
