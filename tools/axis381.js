// node tools/axis381.js index.html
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
    const deer="弗有垂暮的不老仙";
    function fight(options={}){
      const [en]=setup([deer]);
      Object.assign(en,{spd:100,base:100,opening:0,atkWho:"a",tough:600,ehp:1e8},options);
      Object.assign(get().units[0],{hp:4000,spd:1,base:1,startE:0,autoUlt:false,act:"basic"});
      get().dg.eHp=false;
      const r=simulate();
      return r.actions.filter(z=>z.uid===en.id).map(z=>[z.t,z.eskill||"跳过"]);
    }
    eq(fight(),[[100,"呦鸣"],[100,"绾风"],[200,"呦鸣"],[200,"蕉覆"],[300,"绾风"],[300,"回生"]],"六招循环");
    eq(fight({frozen:true}).slice(0,3),[[100,"跳过"],[150,"呦鸣"],[150,"绾风"]],"冻结跳过整组");
    eq(fight({seq:[249,248]}).slice(0,2),[[100,"绾风"],[100,"呦鸣"]],"手排");
    for(const n of [1,3,5])probe([deer],(t,en)=>{
      const q=en.seq;
      for(let i=0;i<n;i++)t.aiPick(en,q);
      en.dblI=1;en.zpre=-Infinity;en.dist=0;
      t.doBreak(en,t.byId.a,"火",720);
      eq([en.deerStep,en.dblI,en.dist],[n-1,0,12500],"击破取消连动 "+n);
      eq(t.aiPick(en,q),q[n-1],"重复首招 "+n);
      t.deerStop(en);
      eq(t.aiPick(en,q),q[n-1],"控制后重试 "+n);
    });
    probe([deer],(t,en)=>{
      Object.assign(en,{phs:[500,500],ph:0,ehc:0,deerStep:3,dblI:1,dist:9000});
      t.endBar(en,t.byId.a);
      eq([en.ph,en.dist,en.dblI,t.aiPick(en,en.seq)],[1,0,0,248],"转阶段立刻重置");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
