"""从 tv 362 生成 tv 363。python -B tools/fix363.py index.html ../data"""
import sys,json
from fixlib import Fix
F=Fix(sys.argv[1],363,sys.argv[2])
rep=F.rep
# 130803 各等级：三次单体 + 返渡 + 每刀有消层才触发全体
for v in F.SK['130803']['params']:
    a,b,c,_,d,e,f=v
    assert abs(d-4*b)<1e-6 and abs(f-c-3*d)<1e-6 and abs(e-f-3*a)<1e-6
assert '集真赤' in F.RK['130802']['desc']
anchor='    const negQ = new Map();'
rep(anchor,'''    // 黄泉：用模拟中的敌人对象作键，独立于残梦。无敌人卡时使用虚拟敌人。
    const redTargets = () => U.some(z => z.kind === "enemy") ? ENo() : [EV0];
    const redBest = (map, list) => list.reduce((best,z) => !best || (map.get(z)||0) > (map.get(best)||0) ? z : best, null);
    const redAdd = (u, n, list, most) => {
      if (!(n > 0) || !list.length) return;
      const map = u.redMap ||= new Map(), z = most ? redBest(map,list) : list[0];
      map.set(z,(map.get(z)||0)+n);
      return z;
    };
    const redLeave = en => {
      en.recallLeft = null;
      for (const u of U) if (u.redMap?.has(en)) {
        const n = u.redMap.get(en);
        u.redMap.delete(en);
        redAdd(u,n,redTargets(),true);
      }
    };
    const redGain = (u,eff,n) => {
      if (!(n>0)) return;
      if (eff.trigger === "ult") { u.redAfter = num(u.redAfter)+n; return; }
      const all = redTargets();
      if (eff.perCast && skW) {
        const hit = all.filter(z=>skW.redTargets?.has(z));
        const target = redAdd(u,n,hit.length ? hit : all,true);
        if (target) (skW.redGiven ||= []).push({u,n,target});
      } else redAdd(u,n,all,eff.trigger === "turn" || eff.trigger === "fua");
    };
    const redSlash = (u,mark) => {
      const map = u.redMap ||= new Map(), all = redTargets();
      const n = Math.min(9,map.get(all[0])||0);
      mark.red = [0,3,6].map(i=>Math.max(0,Math.min(3,n-i)));
      mark.redBefore = all.map(z=>[z.id,map.get(z)||0]);
      map.clear();
      u.redHits = mark.red.filter(Boolean).length;
      u.redAfter = Math.max(0,num(u.ueb)-9);
      return "集真赤：主目标三刀消去 " + mark.red.join(" / ") + " 层，返渡清场";
    };
''' + anchor)
rep('const negAdd = (src, k) => {','const negAdd = (src, k, targets) => {')
rep('let q = negQ.get(o.id);','''if (skW && targets) {
        const set = skW.redTargets ||= new Set();
        for (const z of Array.isArray(targets) ? targets : [targets]) if (!z.gone) set.add(z);
        // 同一技能分批挂负面时，把已分配的那一层移到层数最多的受影响者，不重复给残梦。
        for (const gift of skW.redGiven || []) {
          const {u,n,target} = gift, map = u.redMap;
          if (!map?.has(target) || map.get(target)<n) continue;
          const hit = redTargets().filter(z=>set.has(z));
          if (!hit.length) continue;
          const left = map.get(target)-n;
          if (left) map.set(target,left); else map.delete(target);
          gift.target = redAdd(u,n,hit,true);
        }
      }
      let q = negQ.get(o.id);''')
rep('let neg1 = 0;', 'const neg1 = [];')
rep('neg1 = 1;', 'neg1.push(tg);')
rep('if (neg1 && onEnemy', 'if (neg1.length && onEnemy')
rep('negAdd(src, eff.mode);','negAdd(src, eff.mode, neg1);')
for a,b in [('src, "st"','tg'),('own, "weak"','tg'),('src, "spd"','tg'),('o, "brk"','en')]:
    rep('negAdd('+a+');','negAdd('+a+', '+b+');')
assert F.s.count('negAdd(own, "dot");')==2
F.s=F.s.replace('negAdd(own, "dot");','negAdd(own, "dot", tg);')
anchor='          addEnergy(tg, v * pdN, energyUsesER(eff, tg === src));'
rep(anchor,anchor+'''
          if (tg === src && +tg.tplId === 1308 && v > 0 && (eff.perCast || (eff.eq === "ex" && eff.trigger === "fua") || /^(行迹赤鬼|战技八雷飞渡|E2：自身回合开始时获得|秘技四相断我)/.test(eff.note || ""))) {
            redGain(tg,eff,Math.max(0,Math.min(9,tg.e)-Math.min(9,e0)));
          }''')
rep('      markHit(u, parts);','''      if (+u.tplId === 1308) parts.push(redSlash(u,ultMarks[ultMarks.length-1]));
      markHit(u, parts);''')
rep('      // spell out what the ult did','''      if (+u.tplId === 1308) {
        redAdd(u,u.redAfter,redTargets(),false);
        u.redAfter = 0;
      }
      // spell out what the ult did''')
rep('        tg.buffs = tg.buffs.filter(b => b.key !== kk);','''        const thunder = +src?.tplId === 1308 && bk === "lx" && src.redHits != null && amt0 === 90;
        if (thunder) {
          if (!src.redHits) continue;
          n = Math.min(3,(old?.n||0)+src.redHits);
        }
        tg.buffs = tg.buffs.filter(b => b.key !== kk);''')
rep('let amtT = amt0;', 'let amtT = thunder ? 30 : amt0;')
rep('    if (tidOf(u) === "1505" && num(m.jhb)', '''    if (tidOf(u) === "1308" && m.red && e0.n !== "手动填写") {
      // 满层其他目标倍率 = 返渡 8 份 + 三次全体各 4 份。每刀消层触发 1 + 层数份。
      const loss = e0.adj * (12 - m.red.reduce((s,n)=>s+(n ? 1+n : 0),0)) / 20;
      e = {...e0,v:e0.v-loss,adj:e0.adj-loss};
    }
    if (tidOf(u) === "1505" && num(m.jhb)''')
for a,z in [('en.gone = true; marks.push({ t, uid: en.id, label: "离开战斗"','en'),('en.gone = true; if (num(en.rev)','en'),('z.gone = true; z.ehc = 0; marks.push','z'),('z.gone = true; z.smwW = true; marks.push','z'),('actor.gone = true; marks.push({ t, uid: actor.id, label: "自爆离场"','actor'),('z.gone = true; marks.push({ t, uid: z.id, label: "被清除"','z')]:
    rep(a,a.replace('gone = true;',f'gone = true; redLeave({z});'))
rep('for (const z of left) z.gone = true;', 'for (const z of left) z.gone = true; for (const z of left) redLeave(z);')
# XP_Elite02_01AI Decision05：EnergyLayer=0 用 Skill06，否则用 Skill04。
M=F.grab('MON')
assert '9层' in M['sk'][867]['d'] and M['sk'][870]['missAction']
for i in [228,229]:
    b=M['m'][i]
    assert b['q'][2]==867 and 870 in b['q']
    b['oldSeq363']=b['q']
    b['q']=[k for k in b['q'] if k!=870]
# W5_Guardian_00 AI：Skill11 开启 DoubleStrike，Skill01 锁定，Skill02 追打。OnBeingBreak 解除。
g=next(b for b in M['m'] if b['n']=='千星戍卫')
assert g['q']==[1016,1017,1019] and g['p']==[1018]
g['oldSeq363']=g['q']
g['q']=[1019,1016,1017]
M['sk'][1019]['d']='对指定我方单体造成少量物理属性伤害，进入【正义执行】状态。'
rep('      en.recallLeft = null;', '''      en.recallLeft = null;
      en.justice = false; en.justiceNext = null;''')
rep('      en.tcur = 0; en.broken = true; en.fcS', '''      if (en.justice) {
        en.justice = false; en.justiceNext = null;
        addLog(en.name+" 被击破，解除【正义执行】",false,"var(--enemy)");
      }
      en.tcur = 0; en.broken = true; en.fcS''')
rep('          const sqI = ((actor.turns', '''          const guard = !FG && actor.mon==="千星戍卫" && !(num(actor.dblN)>1) &&
            seq.length===3 && seq.every((k,i)=>k===monOf(actor).q[i]);
          const follow = guard && actor.justiceNext;
          if (guard) {
            actor.justiceNext = null;
            if (follow && !tz && aw !== "all") main = pool.find(z=>z.id===follow.id) || main;
            else if (!follow && !tz && aw==="rot") main = pool[num(actor.justiceN)%Math.max(1,pool.length)];
            if (!follow) actor.justiceN = num(actor.justiceN)+1;
          }
          const sqI = ((actor.turns''')
rep('skN = fxA ?? seq[sqI];','skN = fxA ?? (guard ? follow ? 1017 : actor.justice ? 1016 : 1019 : seq[sqI]);')
rep('          const skIdx = skI;', '''          if (guard && !actor.gone && !actor.broken && (skI===1016 || skI===1019)) {
            if (actor.justice && !follow && skI===1016 && tgs.length) {
              actor.justiceNext = {id:main?.id};
              actor.again = true;
            } else if (!actor.justice) {
              actor.justice = true;
              addLog(actor.name+" 进入【正义执行】",false,"var(--enemy)");
            }
          }
          const skIdx = skI;''')
rep('if (actor.frozen) { actor.frozen = false; rec.frz = true;', 'if (actor.frozen) { actor.justiceNext = null; actor.frozen = false; rec.frz = true;')
F.put('MON',M)
rep('const ctE = !ctrD', '''if (who?.kind === "ally" && U.some(z=>z.recallLeft>0 && !z.gone)) {
        for (const z of hitEns()) if (z.recallLeft>0) {
          z.recallLeft--;
          addLog(z.name+"【追忆刻度】受到攻击，剩余 "+z.recallLeft+" 层",false,"var(--enemy)");
        }
      }
      const ctE = !ctrD''')
rep('          const skI = altOk ? alt[0] : skI0, sk = MON.sk[skI];','''          const releasing = !FG && (skI0 === 868 || skI0 === 873 || skI0 === 871) && actor.recallLeft != null;
          const skI = releasing && !actor.recallLeft && ovK == null ? 870 : altOk ? alt[0] : skI0, sk = MON.sk[skI];
          if (!FG && skI === 867) {
            actor.recallLeft = 9;
            addLog(actor.name+"【黄金年代的绸缪】获得 9 层追忆刻度",false,"var(--enemy)");
          }
          if (releasing || skI === 870) {
            rec.recall = num(actor.recallLeft);
            actor.recallLeft = null;
            if (skI === 868 || skI === 873) addLog(actor.name+"【黄金年代的解放】剩余 "+rec.recall+" 层追忆刻度",false,"var(--enemy)");
          }''')
rep('          const statusTargets = sk.statusOnly', '''          // 沿用弹射的目标池和顺序。按剩余层数轮分段数，受击事件仍按每目标一次。
          const shots = (skI === 868 || skI === 873) && rec.recall > 0 ? rec.recall : 0;
          if (shots) tgs = tgs.slice(0,shots);
          const shotCount = tg => shots ? Math.floor((shots+tgs.length-1-tgs.indexOf(tg))/tgs.length) : 1;
          const statusTargets = sk.statusOnly''')
rep('dmg: dmgTo(tg), trueHp: sk.trueHp }, actor, actor.color); });','dmg: dmgTo(tg)*shotCount(tg), trueHp: sk.trueHp }, actor, actor.color); });')
e=F.eff(1308,'行迹雷心')
old=e['n']
e['n']=old.replace('按开大直接叠满','按三刀实际消层次数叠加')
ex=F.C[1308]['exe']['eff']
oldEx=ex[0]['n']
ex[0]['n']=oldEx.replace('；按敌人都有集真赤算','')
oldE=ex[1]['n']
ex[1]['n']=oldE+'，并为集真赤最多的敌人附上 1 层集真赤'
anchor='          const numbyFirst = key === "atk"'
rep(anchor,'''          if (key === "atk" && +u.tplId === 1308 && e.eq === "ex" && e.type === "fua") {
            const hit = hitEns();
            if (!(hit.length || U.some(z=>z.kind==="enemy") ? hit : [EV0]).some(z=>u.redMap?.get(z)>0)) continue;
          }
'''+anchor)
F.finish('第 225 批，集真赤与追忆刻度',
 '<li><b>2026-12-23 · tv 363</b> 按黄泉技能和星魂说明逐敌记录集真赤，奇缘追击要求命中带层目标，三刀固定打当前主目标，按消层修正终结技倍率和雷心。随机附层用主目标近似。按蚕食者之影技能和 AI 配置区分蓄力成功与失败，追忆刻度按受攻击次数减少。千星戍卫进入正义执行后连击原目标，击破解除。旧默认出招表移除重复失败招，保留自编顺序、逐次指定和手填倍率。伤害、受击、追击和回能可能变化。</li>',
 '2026-12-23 tv 363（tools/fix363.py）黄泉 130802/03/04、E2，蚕食者之影 800304004/005/007。千星戍卫 W5_Guardian_00 DoubleStrike、OnBeingBreak。雷心仍按整次终结技快照，弹射沿用目标池。')
from pathlib import Path
p=Path(F.P)
s=p.read_bytes()
needle=b'fixTpl(s, TPLFIX363);'
assert s.count(needle)==1
code='''for (const u of s.units || []) {
      if (u.kind === "enemy" && Array.isArray(u.seq)) {
        const m = MON.m.find(z=>z.n===u.mon);
        if (m?.oldSeq363 && !Object.keys(u.skOv||{}).length && JSON.stringify(u.seq)===JSON.stringify(m.oldSeq363)) u.seq=m.q.slice();
      }
      if (+u.tplId===1308) for (const e of u.effects||[]) {
        if (e.bk==="lx" && e.note===OLD) e.note=NEW;
        if (e.eq==="ex" && e.note===FUA0) e.note=FUA1;
        if (e.eq==="ex" && e.note===GAIN0) e.note=GAIN1;
      }
    }'''
for key,value in dict(OLD=old,NEW=e['n'],FUA0=oldEx,FUA1=ex[0]['n'],GAIN0=oldE,GAIN1=ex[1]['n']).items():
    code=code.replace(key,json.dumps(value,ensure_ascii=False))
p.write_bytes(s.replace(needle,code.replace('\n','\r\n' if b'\r\n' in s else '\n').encode()))
