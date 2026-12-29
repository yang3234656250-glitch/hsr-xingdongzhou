// node tools/axis385.js index.html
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
  const html=src.replaceAll("batchHits(tgs,", "window.hitTargets=tgs.length;batchHits(tgs,").replace("    return { actions, marks, END, punch","    window.finalU=U;return { actions, marks, END, punch").replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const boss="反造物主，流溢之恨",parts=["被囚禁的秘所思","被操弄的逻各斯"],rs="（承露天人）";
    const hp=(e,n)=>{e.ehc=e.ehx=n};
    for (const suffix of ["",rs])for(const part of parts) {
      probe([boss+suffix,part+suffix,boss+(suffix?"":rs)],(t,en,p,other)=>{
        hp(en,1000);hp(p,100);hp(other,500);
        const hit=v=>t.hurtEnemy(p,v,t.byId.a);
        hit(20);
        eq([en.ehc,p.ehc,other.ehc],[980,80,500],"同形态同步 "+part+suffix);
        hit(110);
        eq([en.ehc,p.ehc,p.zcS,!!p.gone],[870,0,true,false],"包含溢出");
        hit(40);eq(en.ehc,870,"重创不重复");
        t.hurtEnemy(en,20,t.byId.a);eq([p.ehc,en.ehc],[0,850],"单向");
      });
      probe([boss+suffix,part+suffix],(t,en,p)=>{
        hp(en,50);hp(p,500);
        Object.assign(en,{phs:[50,400],ph:0});
        t.hurtEnemy(p,70,t.byId.a);
        eq([en.ph,en.ehc,p.ehc],[1,400,430],"同步转阶段");
        t.hurtEnemy(p,450,t.byId.a);
        eq([en.gone,p.zcS],[true,true],"同步致命");
      });
    }
    probe([boss,boss,parts[0]],(t,a,b,p)=>{
      [a,b,p].forEach(x=>hp(x,500));t.hurtEnemy(p,75,t.byId.a);
      eq([a.ehc,b.ehc,p.ehc],[500,500,425],"多首领不猜归属");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
