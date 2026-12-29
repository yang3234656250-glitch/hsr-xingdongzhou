// node tools/axis379.js index.html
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
  const html=src.replace(hook,"  window.axis={allUnits,dmgOf,memDmgOf,fuaDmgOf,ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({byId,drainExtras,pendingX,actions,addCnt,mimiAct,hasSt,dbSnap,endTurn,fx,doFua,hitN,at:(u,k)=>{atkCtx={u,k}},hitEns,atkAct,ultMarks,setRec:r=>{curRec=r},marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const prep=()=>{const b=get().units[1];applyDb(b,1401);applyEquip(b)};
    for(const target of ["a","b"])probe(1415,0,(t,a,{x,y,z,b})=>{
      const m=Object.values(t.byId).find(o=>o.sm?.key==="demiurge");
      a.ultTargets=[target];a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试");
      const poem=target==="b";
      eq(t.pendingX.map(q=>q.poem),[poem],"献诗在入队时确定");
      a.ultTargets=[poem?"a":"b"];
      b.e=0;const jd=[x.jd,y.jd,z.jd];t.drainExtras();
      eq(t.actions.map(q=>[q.why,q.poem]),[["ult",poem]],"出队不重选");
      eq([x,y,z].map((e,i)=>e.jd-jd[i]),poem?[0,0,0]:[1,1,1],"解读");
      eq([x,y,z].map(e=>e.tcur??300),poem?[300,300,300]:[270,265,270],"削韧");
      eq(b.e,poem?0:9,"按命中回能");
      eq(!!window.axis.memDmgOf(t.actions[0],m),!poem,"回放");
      t.pendingX.push({uid:m.id,why:"cnt"});b.e=0;t.drainExtras();
      eq(b.e,9,"同刻故事触发攻击");
    },prep);
    for(const id of [8007,8008])probe(id,0,(t,a,{b,x,y,z})=>{
      const m=Object.values(t.byId).find(o=>o.sm?.key==="mimi");
      if(m.gone)t.summonOn(m);
      a.cnt=95;
      for(const yes of [false,true]){
        b.e=0;t.pendingX.push({uid:m.id,why:"test"});t.drainExtras();
        eq(t.actions.at(-1).mimiSupport,yes,"迷迷额外回合");
        eq(b.e,yes?0:9,"迷迷是否攻击");
        eq(t.hasSt(a,"迷迷充能满"),!yes,"是否保留声援");
      }
    },prep);
    for(const [id,key,oc,n] of [[1402,"garment",0,2],[1413,"evernight",15,1],[1413,"evernight",16,3],[1407,"dragon",0,3],[1512,"band",0,3]])probe(id,0,(t,a,{b,x,y,z})=>{
      const m=Object.values(t.byId).find(o=>o.sm?.key===key);
      m.gone=false;t.setRec({uid:m.id,oc});t.at(m,"m");
      eq(t.hitN(m),n,"人数 "+key);
      eq(t.hitEns().length,n,"名单 "+key);
    },()=>{get().dg={...get().dg,mt:1}});
    probe(1510,0,(t,a,{b,x,y,z})=>{
      a.supAll=true;b.e=0;
      const before=[x.jd,y.jd,z.jd];
      t.pendingX.push({uid:a.id,why:"test"});t.drainExtras();
      eq(t.actions.at(-1).supTurn,true,"助战替代额外回合");
      eq([x,y,z].map((e,i)=>e.jd-before[i]),[0,0,0],"不额外叠本体命中");
      eq(t.marks.filter(m=>m.label==="助战技").length,1,"只记录一次助战技");
    },prep);
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
