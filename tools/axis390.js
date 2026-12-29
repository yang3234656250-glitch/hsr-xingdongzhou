// node tools/axis390.js index.html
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
  const html=src.replace("      const go = (d, uid, en1) => {","      window.swCut=swCut; const go = (d, uid, en1) => {").replaceAll("batchHits(tgs,", "window.hitTargets=tgs.length;batchHits(tgs,").replace("    return { actions, marks, END, punch","    window.finalU=U;return { actions, marks, END, punch").replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({swRe,deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const boss="反造物主，流溢之恨",part="被操弄的逻各斯";
    const hp=(e,n)=>{e.ehc=e.ehx=n};
    const prep=()=>{get().sw.uid="a"};
    const run=(t,total,targets)=>{
      t.settleDmg();
      const rec={swExt:true};
      window.swCut({total,tw:targets.map(z=>[z.id,1/targets.length])},rec,targets[0],t.byId.a);
      return rec;
    };
    const phase=e=>Object.assign(e,{ehc:60,ehx:60,phs:[60,500],ph:0});
    for(const [b,s] of [["「齐响诗班」神主日","旧梦的回声"],["万籁齐响的指挥家","旧梦的回声"],["狮震八方•皎阳似火的飞翼兽","月夜天马（狮震八方）"]]){
      for(const order of [0,1])probe([b,s,null],(t,en,p,z)=>{
        phase(en);hp(p,200);hp(z,300);
        run(t,240,order?[p,en,z]:[en,p,z]);
        eq([en.ph,en.ehc,p.ehc,z.ehc],[1,500,200,120],b+" 转移伤害不穿透下一管");
        eq(t.swRe.length,0,"还有独立目标");
      },prep);
    }
    probe([null,null],(t,en,z)=>{
      phase(en);hp(z,100);
      run(t,120,[en]);
      eq([en.ph,en.ehc,z.ehc,t.swRe.length],[1,500,100,0],"伤害列表未包含存活怪不代表清场");
    },prep);
    for(const dice of ["「所有或一无所有」","「所有或一无所有」（诡弈砂金·败罚）"])probe([null,dice],(t,en,p)=>{
      phase(en);hp(p,30);
      run(t,300,[en,p]);
      eq([en.ph,en.ehc,p.ehc,t.swRe.length],[1,500,dice.endsWith("）")?1:30,0],"免疫或锁血不等于受到致命伤害");
    },prep);
    probe([null],(t,en)=>{
      phase(en);
      run(t,120,[en]);eq(t.swRe.map(q=>q.re),[0.5],"单首领正常续放");
    },prep);
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
