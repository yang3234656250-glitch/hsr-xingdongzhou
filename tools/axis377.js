// node tools/axis377.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,fx,doFua,hitN,at:(u,k)=>{atkCtx={u,k}},hitEns,atkAct,ultMarks,setRec:r=>{curRec=r},marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const prep=()=>{get().dg={...get().dg,mt:1};const b=get().units[1];applyDb(b,1401);applyEquip(b)};
    for(const id of [1101,1224,1504,1507,1511,1414,8001,8002])probe(id,6,(t,a,{x,y,z,b})=>{
      const ult=id>8000;
      let who=a;
      if(id===1414){
        a.skN=1;for(const e of t.fx(a,"skill"))t.apply(e,a,a.color);
        who=Object.values(t.byId).find(z=>z.sm?.key==="long");
      }
      if(ult)t.ultMarks.push({uid:a.id,t:0,sts:["全胜•安息全垒打"]});
      t.at(who,ult?"u":"f");
      const hit=t.hitEns().map(e=>e.id);
      const old=[x.jd,y.jd,z.jd];b.e=0;
      if(ult)t.atkAct(a,false,"ult");else t.doFua(who,a.color,"测试");
      const n=ult?2:[1101,1224,1504].includes(id)?1:3;
      eq(hit,["x","y","z"].slice(0,n),"受击对象 "+id);
      eq([x,y,z].map((e,i)=>e.jd-old[i]),[1,+(n>=2),+(n>=3)],"解读 "+id);
      eq([x,y,z].map(e=>e.tcur??300),[ult?210:id===1414?270:300,300,300],"不新增削韧 "+id);
      eq(b.e,n*3,"大黑塔回能 "+id);
    },prep);
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
