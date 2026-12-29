// node tools/axis386.js index.html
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
    probe([part,null],(t,p,en)=>{
      hp(p,30);hp(en,1000);
      run(t,120,[p,en]);
      eq([p.ehc,en.ehc],[0,910],"重创后剩余伤害继续分配");
      run(t,100,[p,en]);eq(en.ehc,810,"已重创不占份额");
      run(t,5000,[p,en]);eq(t.swRe.length,0,"场上仅剩重创不重复出手");
    },prep);
    for(const reverse of [false,true])probe([boss,part,null],(t,en,p,z)=>{
      hp(en,60);hp(p,50);hp(z,200);
      Object.assign(en,{phs:[60,500],ph:0});
      const targets=reverse?[z,p,en]:[en,p,z];
      run(t,180,targets);
      eq([en.ph,en.ehc,p.ehc,z.ehc],[1,500,0,100],"同步扣血不穿透下一阶段");
      eq(t.swRe.length,0,"没有剩余技能");
    },prep);
    probe([boss,part],(t,en,p)=>{
      hp(en,60);hp(p,50);
      Object.assign(en,{phs:[60,500],ph:0});
      const rec=run(t,160,[p,en]);
      eq([en.ph,en.ehc,p.ehc,rec.cut],[1,500,0,0.5],"部件和首领均致命才打断");
      eq(t.swRe.map(q=>q.re),[0.5],"续放只保留未打部分");
    },prep);
    probe([null,null],(t,en,z)=>{
      hp(en,40);hp(z,100);
      Object.assign(en,{phs:[40,500],ph:0});
      const rec=run(t,200,[en,z]);
      eq([en.ph,en.ehc,!!z.gone],[1,500,true],"普通多阶段仍然先打小怪");
      eq(rec.cut,0.3,"普通续放份额");
    },prep);
    probe([boss,part],(t,en,p)=>{
      hp(en,500);hp(p,10);
      run(t,100,[p,en]);
      eq([p.ehc,en.ehc],[0,400],"致命时不多扣尾差");
    },prep);
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
