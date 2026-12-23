// node tools/axis361.js index.html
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
  const html=src.replaceAll("batchFx(() => { for (const tg of tgs) apply", "window.hitTargets=tgs.length;batchFx(() => { for (const tg of tgs) apply").replace("    return { actions, marks, END, punch","    window.finalU=U;return { actions, marks, END, punch").replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html",body:html}):route.abort());
  await page.goto("http://localhost/");
  const n=await page.evaluate(()=>{
    const {get,set,simulate,applyDb,applyEquip,migrateTpl}=window.axis,init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    const {MON,applyMon}=window.axis;
    function setup(names,mt=1){
      const a={kind:"ally",id:"a",name:"a",effects:[],base:100,spd:100};
      const enemies=names.map((name,i)=>{
        const z={kind:"enemy",id:"e"+i,name,effects:[],base:100,spd:100,ehp:10000};
        if(name)applyMon(z,MON.m.findIndex(m=>m.n===name));
        if(name && z.mon!==name)throw Error(name);
        return z;
      });
      set({...structuredClone(init),cycles:3,dg:{...init.dg,eHp:true,mt},units:[a,...enemies],events:[]});
      applyDb(a,1003);Object.assign(a,{act:"basic",atk:1200,autoUlt:false});
      return enemies;
    }
    function probe(names,fn,prep) {
      const enemies=setup(names);
      if(prep) prep(enemies);
      window.testCase=t=>fn(t,...enemies.map(z=>t.byId[z.id]));
      try {simulate()}finally{window.testCase=null}
    }
    const bySkill=i=>MON.m.find(o=>o.k?.includes(i)||o.p?.includes(i)).n;
    function battle(i,name=bySkill(i),extra={}){
      const [en]=setup([name]);
      Object.assign(en,{seq:[i],spd:200,base:200,opening:0,atkWho:"a"});
      Object.assign(get().units[0],{hp:4000,spd:1,base:1,er:120,startE:100,autoUlt:false,act:"basic"},extra);
      get().spStart=2;get().dg.eHit=i===861;
      const r=simulate(),acts=r.actions.filter(z=>z.uid===en.id);
      eq(acts[0]?.eskill,MON.sk[i].n,"真实出招 "+i);
      return {r,acts,a:window.finalU.find(z=>z.id==="a")};
    }
    for(const i of [96,98,1373,1259,1264,358,1494]){
      const {r}=battle(i);
      const event=r.eH.a.find(e=>e.why?.includes(MON.sk[i].n));
      const cap=get().units[0].maxE;
      eq(event?.w,({1259:-cap*.2,1264:-cap*.3,358:-10,1494:-5})[i]??-cap*.5,"扣能 "+i);
    }
    for(const i of [101,1376]) for(const off of [true,false]){
      probe([bySkill(i),"被操弄的逻各斯"],({byId,enemyResources},en,z)=>{
        z.zcS=off;
        const a=byId.a;a.e=100;
        enemyResources(en,MON.sk[i],i,[a],a);
        eq(a.e,off?100:100-a.maxE*.5,"逻各斯条件");
      });
    }
    for(const [k,act,d,bp,e] of [["a","basic",null,2,0],["a","ebasic",null,2,0],["a","skill",null,0,24],["f",null,null,0,24],["u",null,null,2,24],["d",null,{why:"turn"},2,0],["u",null,{why:"det"},2,0],[null,null,null,0,0]]){
      probe([bySkill(1076)],({cause,getSP,byId},en)=>{
        byId.a.e=0;
        cause(en,k,{uid:"a",act},d);
        eq([getSP(),byId.a.e],[2+bp,e+(k==="u"||!k?18:12)],"贩售 "+k+act);
      },()=>{get().spStart=2;get().units[0].er=120});
    }
    for(const i of [643,870,343,561,584,700,701,702,831,835,1335,1494,641,868]){
      const {r}=battle(i,bySkill(i),{startE:0});
      eq(window.hitTargets>0,[641,868].includes(i),"受击 "+i);
    }
    const {acts}=battle(1160);
    eq(acts.slice(0,5).map(x=>Math.round(x.spd)),[200,270,340,410,410],"速度叠层");
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
