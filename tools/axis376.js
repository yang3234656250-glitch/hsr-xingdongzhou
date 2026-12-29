// node tools/axis376.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,hitN,hitEns,atkAct,ultMarks,setRec:r=>{curRec=r},marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    for(const cost of [90,180]) probe(1302,0,(t,a,{x,y,z})=>{
      a.ultCost=cost;a.e=180;t.plannedCast(a,"测试");
      eq(t.ultMarks.at(-1).ec,cost,"施放扣能");
      eq([x,y,z].map(e=>e.tcur),[240,cost===180?225:240,240],"银枝两档削韧");
    });
    for(const [id,st] of [[1109,"强化战技"],[1310,"完全燃烧"],[1508,"第二魔法实验"],[1407,"忆灵"]]) for(const yes of [false,true]) probe(id,0,(t,a,{b,x,y,z})=>{
      b.e=0;a.lastAct="skill";
      t.setRec({uid:a.id,act:"skill",sts:yes?[st]:[],mIn:yes&&id===1407});
      t.atkAct(a,false,"skill");
      eq(t.hitN(a),yes||id===1407?3:1,"命中人数 "+id);
      if(id===1109||id===1310) eq(b.e,yes?9:3,"大黑塔回能");
      eq([x,y,z].map(e=>e.tcur??300),yes?({1109:[270,240,270],1310:[255,210,255],1508:[240,234,240],1407:[240,240,240]})[id]:id===1407?[270,240,270]:[300,240,300],"范围 "+id);
    },()=>{const b=get().units[1];applyDb(b,1401);applyEquip(b)});
    for (const id of [8001,8002]) for(const yes of [false,true]) probe(id,0,(t,a)=>{
      a.lastAct="ult";
      t.setRec({uid:a.id,act:"skill",sts:yes?[]:["全胜•安息全垒打"]});
      t.ultMarks.push({uid:a.id,t:0,sts:yes?["全胜•安息全垒打"]:[]});
      eq(t.hitN(a),yes?2:1,"毁灭主边位使用终结技快照");
    },()=>{get().dg={...get().dg,mt:1}});
    for(const id of [1109,1310]) probe(id,0,(t,a,{b})=>{
      b.e=0;a.lastAct="fskill";
      t.setRec({uid:a.id,act:"fskill",sts:[]});
      t.atkAct(a,false,"fskill");
      eq(t.hitN(a),2,"明确指定强化战技");
      eq(b.e,6,"边位大黑塔");
    },()=>{get().dg={...get().dg,mt:1};const b=get().units[1];applyDb(b,1401);applyEquip(b)});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
