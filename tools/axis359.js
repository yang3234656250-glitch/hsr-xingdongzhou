// node tools/axis359.js index.html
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
  const html=src.replace("    return { actions, marks, END, punch","    window.finalU=U;return { actions, marks, END, punch").replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const boss="孤注一掷的掷骰者";
    for(const i of [953,1480]){
      probe([bySkill(i),boss],({hurtEnemy,marks,dotRecs},die,b)=>{
        b.tcur=90;b.ehc=b.ehx=10000;
        hurtEnemy(die,1e10,null);
        eq([die.gone,b.tcur,b.ehc],[true,30,9700],"投注 "+i);
        hurtEnemy(die,1e10,null);
        eq(b.ehc,9700,"不重复");
      });
      probe([bySkill(i),boss],({hurtEnemy,marks,dotRecs},die,b)=>{
        b.tcur=60;b.ehc=100;b.ehx=10000;b.tpr=true;
        const before=b.dist;
        hurtEnemy(die,1e10,null);
        eq([b.broken,b.tcur,b.ehc],[true,0,1],"强制击破和保底");
        eq(b.dist-before,5500,"虚数击破延后");
        eq(dotRecs.length,0,"无我方击破伤害");
        eq(b.buffs.some(f=>f.v===-10),true,"禁锢");
      });
      probe([bySkill(i),boss,boss],({hurtEnemy},die,a,b)=>{
        const before=[a.ehc,b.ehc];hurtEnemy(die,1e10,null);
        eq([a.ehc,b.ehc],before,"多首领不猜测");
      });
    }
    for(const n of [0,3,5])probe([bySkill(1472)],({hurtEnemy,getSP},bug)=>{
      hurtEnemy(bug,1e10,null);eq(getSP(),Math.min(n+1,5),"滋补 "+n);
    },()=>{get().spStart=n;get().spMax=5});
    function battle(i,name=bySkill(i),extra={}){
      const [en]=setup([name]);
      Object.assign(en,{seq:[i],spd:200,base:200,opening:0,atkWho:"a"});
      Object.assign(get().units[0],{hp:4000,spd:1,base:1,er:120,startE:0,autoUlt:false,act:"basic"},extra);
      get().spStart=2;get().dg.eHit=i===861;
      const r=simulate(),acts=r.actions.filter(z=>z.uid===en.id);
      eq(acts[0]?.eskill,MON.sk[i].n,"真实出招 "+i);
      return {r,acts,a:window.finalU.find(z=>z.id==="a")};
    }
    for(const i of [974,991,1085,1145,975,992,1086,1146,381,407,202]){
      const {r}=battle(i);
      const event=r.eH.a.find(e=>e.why?.includes(MON.sk[i].n));
      const cap=get().units[0].maxE;
      const expected=({202:-10,992:-15,1146:-15,975:-cap*.2,1086:-cap*.2,381:cap,407:cap})[i]??cap*.6;
      eq(event?.w,expected,"回能 "+i);
    }
    eq(battle(202,"「石心十人」诡弈砂金（完整）").r.eH.a.find(e=>e.why?.includes("点数喷泉"))?.w,-20,"完整形态扣能");
    for(const i of [1155,1415,1183,1184,1414]){
      const {acts}=battle(i);
      eq(acts[0].sp,[1183,1414].includes(i)?4:1,"战技点 "+i);
    }
    for(const i of [1071,1151]){
      const {acts}=battle(i);
      eq(acts[1].t-acts[0].t,25,"自身下次行动提前");
    }
    for(const i of [1070,1150]){
      const {r}=battle(i,bySkill(i),{spd:100,base:100});
      eq(r.actions.find(z=>z.uid==="a").t,50,"我方拉条");
    }
    const {r}=battle(861);
    eq(r.log.some(l=>JSON.stringify(l).includes("3600")),true,"真实伤害");
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
