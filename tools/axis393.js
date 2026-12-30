// node tools/axis393.js index.html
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
  const html=src.replace(hook,"  window.axis={fuaDmgOf,ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({nextActor,resetOrder,postpone,byId,actOf,fx,atkAct,teamFire,hpCur,spdOf,onAction,fireEv,fireAll,endTurn,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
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
    const run=(t,a,k)=>{for(const e of t.fx(a,k))t.apply(e,a,a.color)};
    for(const eid of [1,2,6])for(const tech of [true,false])for(const speed of [90,165,200]){
      probe(1407,eid,(t,a,all)=>{
        if(!tech)run(t,a,"ult");
        const dragon=Object.values(all).find(z=>z.sm?.key==="dragon");
        const label=[eid,tech,speed].join("/");
        eq([!!dragon.gone,dragon.dist,a.dist===0],[false,0,eid>=2],label+" 双方行动值");
        eq(t.nextActor().actor.id,eid>=2?a.id:dragon.id,label+" 首个行动");
        if(eid>=2){
          all.b.dist=0;all.b.zpre=a.zpre;
          eq(t.nextActor().actor.id,a.id,label+" 同序主人先动");
          t.resetOrder(a);a.dist=10000;
          eq(t.nextActor().actor.id,dragon.id,label+" 死龙紧随");
          t.postpone(dragon,10000);
          eq(dragon.zpre,null,"推条清除顺序");
        }
      },a=>{a.spd=a.base=speed;for(const e of a.effects)if(e.trigger==="start"&&["summon","advance"].includes(e.type))e.off=!tech});
    }
    probe(1407,2,(t,a,all)=>{
      run(t,a,"ult");
      const d=Object.values(all).find(z=>z.sm?.key==="dragon");
      eq([a.dist>0,t.nextActor().actor.id],[true,d.id],"关闭二魂拉条");
    },a=>{for(const e of a.effects)if(e.eq==="e2"&&e.type==="advance")e.off=true});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
