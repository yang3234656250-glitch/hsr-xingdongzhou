// node tools/axis389.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({enemyHitRatio,allyDefM,eDmgM,bloom,leafOwner,eAtkOf,ctrHit,next:()=>{turnSeq++},aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const leaf="缃叶之杪";
    for(const [boss,name,k,r] of [["丰饶玄鹿",leaf,1139,2.5],["丰饶玄鹿（完整）",leaf,1139,1.5],["丰饶玄鹿（幻象）",leaf+"（幻象）",1139,1.5],["弗有垂暮的不老仙",leaf+"（不老仙）",1540,1.5]]){
      probe([boss,name],(t,b,x)=>{
        eq(t.enemyHitRatio(x,k),[r,r,1],boss+"折叶");
        const a=t.byId.a;
        x.eatk=100;x.ctr={untilBreak:true,k};
        const before=t.hpCur(a),expected=t.eAtkOf(x)*r*t.allyDefM(a,x)*t.eDmgM(x,a);
        t.ctrHit(a,[x]);
        eq(Math.round(before-t.hpCur(a)),Math.round(expected),boss+"反击");
        eq(expected>0,true,"非零伤害");
        b.gone=true;
        eq(t.enemyHitRatio(x,k)[0],1.5,"无归属保持原值");
      },()=>{get().dg.eHit=true});
    }
    probe(["丰饶玄鹿",leaf],(t,b,x)=>eq(t.enemyHitRatio(x,1139),null,"关闭受击伤害"),()=>{get().dg.eHit=false});
    probe(["丰饶玄鹿",leaf,"丰饶玄鹿（完整）"],(t,b,x)=>eq(t.enemyHitRatio(x,1139)[0],1.5,"多首领不猜归属"),()=>{get().dg.eHit=true});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
