// node tools/axis380.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    function fight(options={},name=leaf){
      const [en]=setup([name]);
      Object.assign(en,{spd:160,base:160,opening:0,atkWho:"a",tough:600,ehp:1e8},options);
      Object.assign(get().units[0],{hp:4000,spd:110,base:110,startE:0,autoUlt:false,act:"basic"});
      get().dg.eHp=false;
      const r=simulate();
      return [r.actions.filter(z=>z.uid===en.id).map(z=>z.eskill),r.marks.filter(m=>m.uid===en.id).map(m=>m.label)];
    }
    const [seq,marks]=fight();
    eq(seq.slice(0,3),["复还","繁生","折叶"],"默认先复还");
    eq(marks,["反击状态","反击","反击","反击"],"跨回合反击");
    const broken=fight({tough:30})[1];
    eq(broken.filter(x=>x.startsWith("反击")),["反击状态","反击状态结束","反击状态","反击状态结束","反击状态","反击状态结束","反击状态"],"击破不反击，恢复后重新施放复还");
    eq(fight({skOv:{"1":1139}})[1],[],"手排首招");
    eq(fight({seq:[1139]})[0].every(n=>n==="折叶"),true,"自定义循环");
    eq(fight({},leaf+"（幻象）")[0][0],"复还","幻象同一 AI");
    eq(fight({seq:[1398,1139]})[1].includes("反击状态结束"),false,"手排复还同样持续");
    probe([leaf],(t,en)=>{
      const q=MON.m.find(m=>m.n===leaf).q;
      eq(t.aiPick(en,q),1398,"开场");
      eq(t.aiPick(en,q),1138,"后续");
      en.ctr={untilBreak:true,k:1139};en.gone=true;t.reviveEnemy(en);
      eq([en.gone,en.ctr,t.aiPick(en,q)],[false,null,1398],"再登场");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
