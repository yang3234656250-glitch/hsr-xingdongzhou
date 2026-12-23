// node tools/axis360.js index.html
// 注入只用于断言的模拟器接口，隔离网络与真实存档。
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function run(browser, path) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const hook = "  syncInfoRows(S);   // 说明行";
  const src = fs.readFileSync(path, "utf8");
  assert.equal(src.split(hook).length, 2);
  const call = "    while (guard++ < 3000 && U.length)";
  assert.equal(src.split(call).length,2);
  const html=src.replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.prepare) window.prepare(U,summonOn); if(window.testCase) return window.testCase({fatalOf,hpNow,reSnap,batchFx,summonOn,summonOff,spdOf,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html",body:html}):route.abort());
  await page.goto("http://localhost/");
  const n=await page.evaluate(()=>{
    const {get,set,simulate,applyDb,applyEquip,migrateTpl}=window.axis,init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    function setup(id,eid=0) {
      const units=["a","b","c","x","y","z"].map((id,i)=>({id,name:id,kind:i<3?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300}));
      set({...structuredClone(init),cycles:2,units,events:[]});
      const a=units[0];
      applyDb(a,id);
      Object.assign(a,{eid,act:"skill",hp:4000,atk:1500,def:500,autoUlt:false,skTargets:["b","c"]});
      applyEquip(a);
      return a;
    }
    function probe(id,eid,fn,prep) {
      const a=setup(id,eid);
      if(prep) prep(a);
      window.testCase=t=>fn(t,t.byId.a,t.byId);
      simulate();
      window.testCase=null;
    }
    for(const eid of [0,6]){
      probe(1110,eid,(t,a,b)=>{
        const h=b.b.hots.find(z=>z.src===a);
        eq(h?.left,3,"极境求生延长秘技");
      },a=>a.effects.find(e=>e.note?.startsWith("秘技巧克力")).off=false);
      probe(1108,eid,(t,a,b)=>{
        t.onAction(a,"skill");t.atkAct(a,false,"skill");
        eq(b.y.dots.find(d=>d.k==="风化")?.v,eid?72.2:52,"桑博");
      });
      probe(1109,eid,(t,a,b)=>{
        a.e=0;
        const burn=z=>(z.dots||[]).some(d=>d.k==="灼烧");
        for(let i=0;i<2;i++){
          t.onAction(a,"skill");
          eq(burn(b.y),i===1,"施放前");
          t.atkAct(a,false,"skill");
          eq(burn(b.y),true,"攻击后");
          eq(a.e,i*5,"灼烧检测");
          eq(burn(b.x),i===1&&eid===6,"相邻灼烧");
        }
      });
      probe(1112,eid,(t,a,b)=>{
        a.e=0;
        const pig=Object.values(b).find(z=>z.sm?.key==="numby");
        for(const e of t.fx(a,"ult"))t.apply(e,a,a.color);
        const n=eid?3:2;
        eq(a.cnt,n,"涨幅惊人初始次数");
        for(let i=0;i<=n;i++){
          const rec={uid:a.id,act:"skill",t:0};
          t.onAction(a,"skill");t.reSnap(rec,a);
          eq(rec.db.some(x=>x[0]==="rx"&&x[1]==="zf"),i<n,"战技强化");
          eq(rec.db.some(x=>x[0]==="cd"&&x[2]===(eid?27.5:25)),i<n,"战技暴伤");
          t.atkAct(a,false,"skill");
          eq(a.cnt,Math.max(0,n-i-1),"扣层");
          eq(a.e,Math.min(n,i+1)*10,"技术性调整");
        }
        eq(t.dbSnap(pig).some(x=>x[1]==="zf"),false,"用完清理");
      });
    }
    probe(1112,0,(t,a,b)=>{
      a.e=0;
      t.onAction(a,"skill");t.atkAct(a,false,"skill");
      eq(a.e,60,"秘技由战技触发");
      const pig=Object.values(b).find(z=>z.sm?.key==="numby");
      t.atkAct(pig,true);
      eq(a.e,60,"秘技共用次数");
    },a=>a.effects.find(e=>e.note?.startsWith("秘技明补")).off=false);
    for(const hot of [2,5]){
      const a=setup(1110),s=get(),e=a.effects.find(e=>e.note?.startsWith("秘技巧克力"));
      e.note=e.note.replace("持续 3 回合（含行迹极境求生 +1）","持续 2 回合");
      e.hot=hot;e.off=true;s.tv=359;
      migrateTpl(s);migrateTpl(s);
      eq([e.hot,e.off],[hot===2?3:5,true],"迁移保留开关与手填时长");
    }
    probe(1404,0,(t,a)=>{
      a.hc=0;a.hmx=4000;t.fatalOf(a);
      eq(a.gone,true,"无血仇时不能自救");
    });
    for(const mode of ["keep","ratio"])probe(1404,0,(t,a)=>{
      a.cnt=100;
      for(const e of t.fx(a,"cntUp"))t.apply(e,a,a.color);
      eq(t.hpNow(a),6000,"血仇提高上限");
      for(let i=1;i<=4;i++){
        a.hc=0;a.hmx=6000;t.fatalOf(a);
        eq(t.hasSt(a,"血仇"),i<=3,"水与泥土 "+i);
        eq(Math.round(t.hpCur(a)),i<=3||mode==="keep"?3450:2300,"救回生命值 "+i);
      }
    },()=>get().hpMx=mode);
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
