// node tools/axis388.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({bloom,leafOwner,eAtkOf,ctrHit,next:()=>{turnSeq++},aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    for (const [boss,name,boost] of [["丰饶玄鹿",leaf,20],["丰饶玄鹿（完整）",leaf,30],["丰饶玄鹿（幻象）",leaf+"（幻象）",30],["弗有垂暮的不老仙",leaf+"（不老仙）",30]]){
      const alt=boost===30&&name.endsWith("仙）"),first=alt?1539:1398,buff=alt?1538:1138,attack=alt?1540:1139;
      probe([boss,name,name],(t,en,x,y)=>{
        const pick=z=>t.aiPick(z,z.seq);
        en.eatk=1000;en.turns=3;
        eq([pick(x),pick(y)],[first,first],"复还");
        eq(pick(x),buff,"无增益用繁生");
        t.bloom(x);eq(pick(y),attack,"另一根枝梢改用折叶");
        t.bloom(y);eq(t.eAtkOf(en),1000+boost*10,"同类不叠加");
        en.turns=5;eq(t.eAtkOf(en),1000+boost*10,"两回合");
        t.endTurn(en);eq([pick(x),t.eAtkOf(en)],[buff,1000],"到期重放");
        t.doBreak(x,t.byId.a,"火",90);
        eq(pick(x),first,"击破后重置为复还");
      });
    }
    probe([leaf],(t,en)=>{
      en.ctr={untilBreak:true,k:1139,s:1};
      const use=()=>t.ctrHit(t.byId.a,[en]);
      const n=()=>t.marks.filter(x=>x.label==="反击").length;
      use();use();eq(n(),1,"同一回合一次");
      t.next();use();eq(n(),2,"新回合恢复");
      t.next();en.frozen=true;use();eq(n(),2,"控制期间不行动");
    });
    probe([leaf,"丰饶玄鹿","丰饶玄鹿（完整）"],(t,x,b,c)=>{
      t.bloom(x);eq([b.bloom,c.bloom],[undefined,undefined],"多首领不猜归属");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
