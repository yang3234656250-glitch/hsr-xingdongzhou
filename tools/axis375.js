// node tools/axis375.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,marks,batchHits,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    for(const eid of [0,6]) for(const order of [["b","a","c"],["a","b","c"]]) probe(1107,eid,(t,a,{x,y,z})=>{
      const hit=(enemy,target)=>t.apply({id:"hit1",type:"hit",target,value:10},enemy,enemy.color);
      const counters=()=>t.marks.filter(m=>m.counterId).map(m=>[m.counterId,m.claraEnhanced]);
      a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试");
      eq(a.cnt,eid===6?3:2,"初始次数");
      while(a.cnt>1){hit(z,"b");t.next()}
      const before=counters().length;
      t.batchHits(order,y,target=>({id:"hit2",type:"hit",target,value:10}));
      eq(!!y.st["反击标记"],true,"本人标记保留");
      eq(counters().slice(before),[["y",true]],"末次群攻只强化一次");
      eq(a.cnt,0,"耗尽");
      t.next();hit(x,"a");eq(counters().slice(before+1),[["x",false]],"下次普通反击");
    });
    probe(1107,0,(t,a,{x,y,b,c})=>{
      a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试");
      t.apply({id:"one",type:"hit",target:"c",value:10},x,x.color);
      t.next();a.e=b.e=c.e=0;
      t.apply({id:"two",type:"hit",target:"allies",value:10},y,y.color);
      eq(t.marks.filter(m=>m.counterId).map(m=>m.counterId),["x","y"],"整队受击");
      eq([a,b,c].map(u=>u.e>=10),[true,true,true],"各自回能");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
