// node tools/axis387.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({edbSnap,deerAI,deerStop,endBar,aiPick,reviveEnemy,doBreak,cause:(en,k,rec,detail)=>{killK=k;killRec=rec;killDetail=detail;hurtEnemy(en,1e9,byId.a);killK=killRec=killDetail=null;},enemyResources,spLim,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const boss="反造物主，流溢之恨",parts=["被囚禁的秘所思","被操弄的逻各斯"];
    probe([boss,...parts,null],(t,en,p,q,z)=>{
      const a=t.byId.a;
      const snap=(target=en)=>({db:t.dbSnap(a),edb:t.edbSnap(target),ebk:false});
      const calc=(r,key="b")=>t.dmgCalc(a,t.dmgEntry(a,key),r);
      const old=snap();
      const expect=(m)=>{
        for(const target of [en,p,q,z]){
          const d=calc(snap(target));
          const base=calc({...snap(target),edb:snap(target).edb.filter(row=>row[0]!=="coreDR")}).total;
          eq(d.coreM,target===z?1:m,"目标系数 "+target.name);
          eq(Math.round(d.total/base*100),target===z?100:Math.round(m*100),"伤害比例");
        }
      };
      expect(0.5);
      const before=en.ehc,amount=p.ehc;
      const all=t.edbAll();
      const mixed=calc({...old,eAll:all},"u");
      const weights=d=>Object.fromEntries(d.tw.map(([id,w])=>[id,w*d.total]));
      const initial=weights(mixed);
      t.hurtEnemy(p,p.ehc,a);
      expect(0.65);
      t.hurtEnemy(q,q.ehc,a);
      expect(1);
      const later=weights(calc({...snap(),eAll:t.edbAll()},"u"));
      eq([en,p,q,z].map(e=>Math.round(initial[e.id]/later[e.id]*100)),[50,50,50,100],"群攻独立减伤");
      eq(before-en.ehc,amount+q.ehx,"同步扣血不二次减伤");
      eq(calc(old).coreM,0.5,"出手快照");
      p.zcS=null;p.ehc=p.ehx;expect(0.65);
      q.zcS=null;q.ehc=q.ehx;expect(0.5);
    },([en])=>{en.ehp=1000000000});
    probe([boss+"（承露天人）",...parts.map(n=>n+"（承露天人）")],(t,...targets)=>{
      for(const z of targets)eq(t.edbSnap(z).some(x=>x[0]==="coreDR"),false,"承露天人不套用");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
