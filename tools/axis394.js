// node tools/axis394.js index.html [旧版.html [本地方案.json ...]]
// 使用临时页面，与真实存档和网络隔离。
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function check(browser, file, oldVersion, data) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const hook = "  syncInfoRows(S);   // 说明行", loop = "    while (guard++ < 3000 && U.length)";
  const src = fs.readFileSync(file, "utf8");
  for (const k of [hook,loop]) assert.equal(src.split(k).length,2);
  const html = src.replace("      const go = (d, uid, en1) => {","      window.swCut=swCut; const go = window.deal = (d, uid, en1) => {").replace(hook, "  window.axis={"+(oldVersion?"":"splitHits,bounceHits,")+"dmgCalc,dmgEntry,simulate,applyDb,applyEquip,loadConfig,migrateTpl,fuaDmgOf,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(loop, "    if(window.probe) return window.probe({byId,marks,edbAll,settleDmg,dbSnap,allyAct,atkAct,teamFire,fx,apply,spdOf,endTurn,tickSt,next:()=>turnSeq++});\n"+loop);
  await page.route("**/*",route=>route.request().isNavigationRequest()
    ? route.fulfill({contentType:"text/html; charset=utf-8",body:html}) : route.abort());
  await page.goto("http://localhost/");
  const result = await page.evaluate(({oldVersion,data})=>{
    const {get,set,applyDb,applyEquip,loadConfig,migrateTpl,simulate,fuaDmgOf} = window.axis;
    const init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    function setup(id,ex=true,eid=0) {
      const units=["a","b","x","y","z"].map((id,i)=>({id,name:id,kind:i<2?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300}));
      set({...structuredClone(init),cycles:6,units,events:[],spStart:5,dg:{...init.dg,mt:1,noBrk:false}});
      const a=units[0];
      applyDb(a,id);
      Object.assign(a,{eid,ex,startE:0,act:"skill",hp:4000,atk:1500,def:500,autoUlt:false});
      applyEquip(a);
      return a;
    }
    function probe(fn) {
      window.probe=t=>fn(t,t.byId.a,t.byId);
      try {simulate()} finally {window.probe=null}
    }
    const dmg=db=>db.filter(x=>x[0]==="dmg" && x[2]===240).length;
    const changes=[];
    const saved=data.configs.map(c=>{
      set(structuredClone(init));
      loadConfig(c,false);
      const snapshot=()=>{
        const r=simulate();
        return {actions:r.actions.map(a=>[a.t,a.uid,a.turn,a.act,a.sp,a.energy,!!a.extra]),
          ults:r.ultMarks.map(m=>[m.t,m.uid]),fua:r.marks.filter(m=>m.key&&m.label==="追击").map(m=>[m.t,m.uid])};
      };
      const actual=snapshot();
      if (data.oldDawn && get().units.some(u=>/^破晓战队•(曙光|灰烬|苍翼|赤焰)$/.test(u.mon))) {
        // 普通四形态在 396 改为双行动。对旧版本逐事件比较时单独再跑一次兼容模式。
        get().dg.legacyDawn=true;
        const compat=snapshot();
        if(JSON.stringify(actual)!==JSON.stringify(compat)) changes.push({index:data.configs.indexOf(c)+1,
          actions:[compat.actions.length,actual.actions.length],ults:[compat.ults.length,actual.ults.length],
          first:actual.actions.findIndex((a,i)=>JSON.stringify(a)!==JSON.stringify(compat.actions[i]))+1});
        return compat;
      }
      return actual;
    });
    const old=[];
    for(const id of [1204,1213]){
      const a=setup(id);
      a.fuaE=8;
      a.effects.find(e=>e.eq==="ex"&&e.type==="dbuf").off=true;
      old.push(structuredClone(get()));
    }
    if(oldVersion) return {saved,old};
    for(const s of data.old||[]){
      s.tv=393;
      set(s); migrateTpl(s); migrateTpl(s);
      const a=s.units[0], ex=a.effects.filter(e=>e.eq==="ex");
      eq([s.tv>=394,a.ex,a.fuaE,ex.filter(e=>e.type==="dbuf"&&e.off).length],[true,true,8,1],"迁移保留开关与手填回能");
      eq(ex.filter(e=>e.type==="state").length,a.tplId===1204?2:0,"无重复状态");
      probe((t,u)=>eq(dmg(t.dbSnap(u)),0,"已关增伤"));
    }
    for(const eid of [0,6]){
      setup(1204,true,eid);
      probe((t,a,all)=>{
        const lord=Object.values(all).find(u=>u.sm?.key==="lord");
        const act=k=>t.fx(a,k).forEach(e=>t.apply(e,a,a.color));
        const turn=()=>{t.next();a.turns++;t.endTurn(a);t.tickSt(a,"end")};
        const status=()=>[a.st["神君强化"]?.left||0,dmg(t.dbSnap(a))];
        eq(status(),[4,1],"进战强化");
        act("skill");
        eq([a.cnt,t.spdOf(lord)],[8,140],"战技基础 2 + 额外 6");
        for(let i=0;i<4;i++){eq(status(),[4-i,1],"四个景元回合");turn()}
        eq(status(),[0,0],"增伤到期");
        act("skill");act("ult");
        eq([a.cnt,t.spdOf(lord)],[13,190],"到期仅基础段数，已得段数不丢");
        t.endTurn(lord);t.allyAct(lord,false);
        eq([a.cnt,...status()],[0,4,1],"行动后刷新");
        turn();t.allyAct(lord,false);
        eq(status(),[4,1],"提前刷新不叠加");
        act("ult");eq([a.cnt,t.spdOf(lord)],[15,210],"终结技基础 3 + 额外 12");
        act("ult");act("skill");
        eq([a.cnt,t.spdOf(lord),lord.dist,t.marks.filter(m=>m.from==="攻击段数叠满").length],[27,330,0,1],"满 30 段只提前一次");
      });
      setup(1204,false,eid);
      probe((t,a)=>{t.fx(a,"ult").forEach(e=>t.apply(e,a,a.color));eq([a.cnt,dmg(t.dbSnap(a))],[3,0],"未勾选奇缘")});
      const jing=setup(1204,true,eid);
      Object.assign(jing,{spd:450,act:"basic"});
      get().units=get().units.filter(u=>u===jing||u.sm);
      const timeline=simulate().actions;
      eq(timeline.slice(0,9).map(r=>dmg(r.db)),[1,1,1,1,0,0,0,0,1],"第 4 回合后失效，神君出手后重新获得");
      const dh=setup(1213,true,eid);
      Object.assign(dh,{spd:165,act:"ebasic",dhOv:{1:2,2:2}});
      get().units=[dh];
      const turns=simulate().actions;
      eq(turns.slice(0,5).map(r=>[r.oc,r.sp]),[[0,3],[0,1],[0,0],[1,0],[0,0]],"瞬华触发追击不重复消费新逆鳞");
      eq(turns.slice(0,7).map(r=>dmg(r.db)),[0,0,1,1,1,1,0],"实际触发回合与后续三回合");
      setup(1213,true,eid);
      probe((t,a,{b,x,y,z})=>{
        const spend=(n,unit)=>{while(n--)t.teamFire("spUse",unit)};
        const hits=()=>t.marks.filter(m=>m.uid===a.id&&m.label==="追击");
        t.next();a.turns++;a.acting=true;
        const energy=a.e;
        spend(4,b);eq(hits().length,0,"四点不触发");
        spend(1,a);a.acting=false;
        eq([hits().length,dmg(hits()[0].db),a.cnt,a.cntMax,a.e-energy],[1,1,1,4,5],"第五点触发增伤、追击、逆鳞及回能");
        eq([x,y,z].map(e=>e.tcur),[270,270,270],"饮月全体削韧一次");
        t.endTurn(a);
        for(let i=0;i<3;i++){t.next();a.turns++;eq(dmg(t.dbSnap(a)),1,"饮月后续三回合");t.endTurn(a)}
        eq(dmg(t.dbSnap(a)),0,"饮月增伤到期");
        spend(10,b);eq([hits().length,dmg(t.dbSnap(a))],[3,1],"刷新不叠加");
      });
      setup(1308,true,eid);
      applyDb(get().units[1],1003);
      probe((t,a,{b,x,y,z})=>{
        a.redMap=new Map([[y,3],[z,1]]);
        t.atkAct(b,false,"basic");
        const hits=()=>t.marks.filter(m=>m.uid===a.id&&m.label==="追击");
        eq(hits().length,0,"未命中集真赤不触发");
        t.atkAct(b,false,"skill");
        eq([hits().length,a.redMap.get(y),a.redMap.get(z)],[1,4,1],"给最多层目标附层");
        eq([x,y,z].map(e=>e.tcur),[180,240,270],"普攻、姬子扩散和奇缘追击各削韧一次，随机段不额外削韧");
        const d=fuaDmgOf(hits()[0],get().units[0]);
        eq([d.v,d.rnd,Math.round(d.mult*10)],[3,4.8,138],"群攻和 6 段随机总倍率");
        eq(d.tw.map(([,w,r])=>[Math.round(w*d.mult*10),Math.round(r*d.mult*10)]),[[46,16],[46,16],[46,16]],"三目标随机段全部均分");
      });
    }
    const {splitHits, bounceHits, dmgCalc, dmgEntry} = window.axis;
    eq(splitHits(3,5,true).counts,[2,1,0,0,0],"首段固定，再从主目标起轮分");
    eq(splitHits(3,5).counts,[1,1,1,0,0],"无指定目标");
    for(const fixed of [false,true])for(let n=1;n<=7;n++)for(let h=1;h<=100;h++){
      const expected=Array(n).fill(0);
      if(fixed) expected[0]++;
      for(let j=0;j<h-Number(fixed);j++) expected[j%n]++;
      eq(splitHits(h,n,fixed).counts,expected,"分段与逐段轮分一致");
    }
    function five(id,eid=0) {
      const a=setup(1308);
      const s=get(), b=s.units[1]; applyDb(b,id); b.eid=eid; applyEquip(b);
      for(const key of ["v","w"]) s.units.push({...s.units[2],id:key,name:key,effects:[]});
      for (const z of s.units.filter(u=>u.kind==="enemy")) z.ehp=1000000;
      s.dg.eHp=true;
      return a;
    }
    five(1312);
    probe((t,a,{b,x,y,z,v,w})=>{
      b.cnt=0;
      const rec={eAll:t.edbAll(),oc:0,db:[],edb:[]};
      const d=dmgCalc(get().units[1],dmgEntry(get().units[1],"u"),rec);
      eq(d.hits,[2,1,0,0,0],"米沙 3 段");
      eq(d.tw.map(([id,w])=>[id,Math.round(w*3)]),[["x",2],["y",1]],"3 段伤害权重");
      a.redMap=new Map([[z,2]]);
      t.atkAct(b,false,"ult");
      const hits=()=>t.marks.filter(m=>m.uid==="a" && m.label==="追击");
      eq(hits().length,0,"第 3 个目标没挨打，不触发黄泉");
      a.redMap=new Map([[y,2]]);
      t.atkAct(b,false,"ult");
      eq(hits().length,1,"第 2 个目标命中，触发且未提前消耗次数");
      const f=fuaDmgOf(hits()[0],get().units[0]);
      eq(f.hits,[2,1,1,1,1],"黄泉六段完整分配");
      eq(f.tw.map(([,w])=>Math.round(w*f.mult*10)),[46,38,38,38,38],"群攻独立加每段 80%");
      const foes=[x,y,z,v,w], hp=foes.map(o=>o.ehc);
      t.settleDmg();
      eq(foes.map((o,i)=>Math.round((hp[i]-o.ehc)/f.total*f.mult*10)),[46,38,38,38,38],"实际扣血不重复平均");
    });
    five(1009);
    probe((t,a,{b,x,y,z,v,w})=>{
      const rec={eAll:t.edbAll(),db:[],edb:[]};
      const d=dmgCalc(get().units[1],dmgEntry(get().units[1],"s"),rec);
      eq(d.hits,[2,1,1,1,0],"艾丝妲战技五段");
      a.redMap=new Map([[w,1]]);t.atkAct(b,false,"skill");
      eq(t.marks.filter(m=>m.uid==="a"&&m.label==="追击").length,0,"未打中最后一名");
      a.redMap=new Map([[v,1]]);t.atkAct(b,false,"skill");
      eq(t.marks.filter(m=>m.uid==="a"&&m.label==="追击").length,1,"打中第四名");
      eq(bounceHits({...b,eid:1},"s",5).counts,[2,1,1,1,1],"一魂多一段");
    });
    five(1214);
    probe((t,a,{b,x,y,z,v,w})=>{
      a.redMap=new Map([[v,2]]);
      t.atkAct(b,true);
      const hits=()=>t.marks.filter(m=>m.uid==="a"&&m.label==="追击");
      eq(hits().length,0,"雪衣三段未打到第 4 个敌人");
      a.redMap=new Map([[z,2]]);
      t.atkAct(b,true);
      eq(hits().length,1,"雪衣三段命中第 3 个敌人");
    });
    five(1506);
    probe((t,a,{x,y,z,v,w})=>{
      t.settleDmg();
      const f=[x,y,z,v,w], hp=f.map(o=>o.ehc);
      const rec={swExt:true};
      const d={total:300,hits:[1,1,1,0,0],hitIds:f.map(o=>o.id),tw:f.slice(0,3).map(o=>[o.id,1/3])};
      window.swCut(d,rec,x,a);
      eq(f.map((o,i)=>hp[i]-o.ehc),[100,100,100,0,0],"银狼续放仅分剩余整段");
    });
    five(1214);
    probe((t,a,{x,y,z,v,w})=>{
      const foes=[x,y,z,v,w],hp=foes.map(o=>o.ehc);
      x.ehc=1;
      t.settleDmg();
      const d={total:600,mult:6,hits:[2,1,1,1,1],firstHit:0,hitIds:foes.map(o=>o.id),tw:foes.map((o,i)=>[o.id,i?1/6:2/6,i?1/6:2/6])};
      window.deal(d,a.id);
      eq(foes.slice(1).map((o,i)=>hp[i+1]-o.ehc),[200,100,100,100],"打死后只转未施放的整段");
    });
    five(1304);
    get().dg.mt=3;
    probe(t=>{
      const r={eAll:t.edbAll(),db:[],edb:[]},b=get().units[1];
      eq(r.eAll.ord,["z","y","v","x","w"],"指定中间主目标的轮分顺序");
      eq(dmgCalc(b,dmgEntry(b,"f"),r).hits,[2,2,1,1,1],"砂金七段");
      eq(bounceHits({...b,eid:4},"f",5).counts,[2,2,2,2,2],"砂金四魂十段");
      eq(bounceHits({tplId:1204},"f",5,{oc:8}).counts,[3,2,2,2,2],"神君 11 段");
      eq(bounceHits({tplId:1204},"f",5,{oc:27}).counts,[6,6,6,6,6],"神君 30 段");
    });
    five(1321);
    probe(t=>{
      const b=get().units[1], r={eAll:t.edbAll(),db:[],edb:[]};
      const d=dmgCalc(b,dmgEntry(b,"u"),r);
      eq(d.tw.map(([,w])=>Math.round(w*100)),[20,20,20,20,20],"全体均分技能保持原文");
      eq(d.hits,undefined,"全体均分不增加弹射段");
    });
    return {saved,checks,changes};
  }, {oldVersion,data});
  assert.deepEqual(errors,[]);
  await page.close();
  return result;
}
(async()=>{
  const [file="index.html",before,...paths]=process.argv.slice(2);
  const configs=paths.map(p=>JSON.parse(fs.readFileSync(p,"utf8").replace(/^\uFEFF/,"")));
  const browser=await chromium.launch();
  try {
    const prev=before?await check(browser,before,true,{configs}):{};
    const next=await check(browser,file,false,{configs,old:prev.old,oldDawn:!!before&&!fs.readFileSync(before,"utf8").includes("legacyDawn")});
    if(before) assert.deepEqual(next.saved,prev.saved);
    if(next.changes.length) console.log("破晓战队使用新版 AI 的实际差异",next.changes);
    console.log("通过",next.checks,"项，方案",configs.length,"份，行动",next.saved.reduce((n,r)=>n+r.actions.length,0),"次，终结技",next.saved.reduce((n,r)=>n+r.ults.length,0),"次");
  } finally {await browser.close()}
})().catch(e=>{console.error(e.message.slice(0,350),e.stack?.split("\n").slice(-3));process.exitCode=1});
