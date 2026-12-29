// node tools/axis382.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({chargeDeer,deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const branch="嘉实之杪（不老仙）";
    function fight(options={},name=branch){
      const [en,leaf]=setup([deer,name]);
      Object.assign(en,{spd:100,base:100,opening:0,atkWho:"a",tough:600},options);
      Object.assign(leaf,{spd:240,base:240,opening:0,atkWho:"a"});
      Object.assign(get().units[0],{hp:4000,spd:1,base:1,startE:0,autoUlt:false});
      get().dg.eHp=false;
      const r=simulate();
      return r.actions.filter(z=>z.uid===en.id).map(z=>[Math.round(z.t),z.eskill||"跳过"]);
    }
    eq(fight(),[[100,"呦鸣"],[100,"绾风"],[125,"斑龙触"],[225,"呦鸣"],[225,"蕉覆"],[250,"斑龙触"],[350,"绾风"],[350,"回生"]],"第三次充满，施放一次，随后接回原循环");
    eq(fight({skOv:{"3":248}})[2],[125,"呦鸣"],"逐次指定优先");
    eq(fight({seq:[249,248]}).some(row=>row[1]==="斑龙触"),false,"手排循环");
    eq(fight({},"嘉实之杪").some(row=>row[1]==="斑龙触"),false,"普通嘉实隔离");
    probe([deer,branch,branch],(t,en,a,b)=>{
      en.dist=9000;
      t.chargeDeer(a);t.chargeDeer(b);
      eq([en.deerCharge,en.dist],[2,9000],"两根枝梢共用首领充能");
      t.chargeDeer(a);t.chargeDeer(b);
      eq([en.deerCharge,en.dist],[3,0],"充满后仅安排一次");
      en.gone=true;t.reviveEnemy(en);
      eq(en.deerCharge,undefined,"重新登场重置");
    });
    probe([deer,deer,branch],(t,a,b,leaf)=>{
      t.chargeDeer(leaf);
      eq([a.deerCharge,b.deerCharge],[undefined,undefined],"无从确认召唤关系不猜");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
