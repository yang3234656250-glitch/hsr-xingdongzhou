// node tools/axis394boss.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({attackable,swRe,deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const beast="诛尽杀绝的灭星兽",parts=["反物质引擎","灾虐的右手","黎明的左手"];
    probe([beast,...parts],(t,en,...ps)=>{
      hp(en,7672.5);
      ps.forEach((p,i)=>hp(p,i?1395:1674));
      t.hurtEnemy(en,500,t.byId.a);eq(en.ehc,7672.5,"本体隐藏");
      for(const p of ps){
        eq(t.attackable().includes(en),false,"部件在场");
        t.hurtEnemy(p,99999,t.byId.a);
      }
      eq([en.ehc,t.attackable().map(z=>z.id)],[3208.5,[en.id]],"实际损失总量，不算溢出");
      t.hurtEnemy(en,500,t.byId.a);eq(en.ehc,2708.5,"全部倒下可直击");
    });
    for(const piece of parts){
      probe([beast,piece],(t,en,p)=>{
        hp(en,60);hp(p,200);Object.assign(en,{phs:[60,500],ph:0});
        run(t,100,[p]);
        eq([en.ph,en.ehc,p.ehc,t.swRe.length],[1,500,100,0],"部件存活不提前续放");
      },prep);
      probe([beast,piece],(t,en,p)=>{
        hp(en,60);hp(p,60);Object.assign(en,{phs:[60,500],ph:0});
        run(t,120,[p]);eq([en.ph,en.ehc,!!p.gone,t.swRe.length],[1,500,true,1],"同时致命");
      },prep);
      probe([beast,piece+"（末日兽）"],(t,en,p)=>{
        hp(en,500);hp(p,50);t.hurtEnemy(p,20,t.byId.a);
        eq([en.ehc,t.attackable().includes(en)],[500,true],"普通部件不联动");
      });
      probe([beast,"末日兽",piece],(t,en,b,p)=>{
        hp(en,500);hp(b,500);hp(p,40);t.hurtEnemy(p,20,t.byId.a);
        eq([en.ehc,b.ehc,p.ehc],[500,500,20],"不猜归属");
      });
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
