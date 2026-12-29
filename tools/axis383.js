// node tools/axis383.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({stagAI,stagPick,deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const deer="丰饶玄鹿";
    function fight(options={},hp=true){
      const [en]=setup([deer]);
      Object.assign(en,{spd:100,base:100,opening:0,atkWho:"a",phs:"5000,5000"},options);
      Object.assign(get().units[0],{hp:4000,spd:1,base:1,startE:0,autoUlt:false});
      get().dg.eHp=hp;
      const r=simulate();
      return r.actions.filter(z=>z.uid===en.id).map(z=>[z.t,z.eNat]);
    }
    eq(fight(),[[100,244],[100,248],[200,245],[200,248],[300,248],[300,249]],"一阶段连动");
    eq(fight({},false),[[100,244],[200,245],[300,246]],"生命值关闭");
    eq(fight({phs:""}),fight({},false),"未分阶段");
    eq(fight({seq:[249,248]}),[[100,249],[200,248],[300,249]],"自定义循环");
    const names=[deer,"肃风之杪","肃风之杪","缃叶之杪","缃叶之杪","嘉实之杪","繁花之杪","缃叶之杪（幻象）"];
    probe(names,(t,en,...branches)=>{
      const pick=()=>t.aiPick(en,en.seq);
      eq(t.stagAI(en),true,"启用");
      eq([pick(),pick(),pick()],[249,248,249],"一阶段同类枝梢两根改绾风");
      t.doBreak(en,t.byId.a,"火",420);
      eq([en.stagStep,pick(),pick()],[4,248,249],"击破后跳下一组");
      en.ehc=0;en.dist=8000;en.krS=251;t.endBar(en,t.byId.a);
      eq([en.ph,en.dist,en.dblN,en.dblI,en.krS],[1,0,2,0,null],"二阶段立刻重置");
      eq(branches.map(z=>!!z.gone),[true,true,true,true,true,true,false],"只清本体枝梢");
      eq(Array.from({length:6},pick),[247,246,244,245,249,250],"二阶段");
      branches.forEach(z=>z.gone=false);
      eq(Array.from({length:6},pick),[248,248,248,248,249,250],"二阶段已有枝梢改呦鸣");
    },([en])=>{en.phs="5000,5000"});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
