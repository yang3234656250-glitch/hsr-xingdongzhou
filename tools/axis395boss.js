// node tools/axis395boss.js index.html
const fs = require("node:fs");
const assert = require("node:assert/strict");
const {chromium} = require("playwright");

async function run(browser, path) {
  const page = await browser.newPage(), errors=[];
  page.on("pageerror", e=>errors.push(e.message));
  const hook="  syncInfoRows(S);   // 说明行", loop="    while (guard++ < 3000 && U.length)";
  const src=fs.readFileSync(path,"utf8");
  for (const token of [hook,loop]) assert.equal(src.split(token).length,2);
  const html=src.replace(hook,"  window.axis={applyMon,MON,applyDb,simulate,elationDmgOf,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(loop,"    if(window.testCase) return window.testCase({byId,actions,settleDmg,hurtEnemy,dotRecs,dotDmgOf});\n"+loop);
  await page.route("**/*",route=>route.request().isNavigationRequest()
    ?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const result=await page.evaluate(()=>{
    const {applyMon,MON,applyDb,simulate,elationDmgOf,get,set}=window.axis;
    const init=structuredClone(get()), failures=[];
    let checks=0;
    function eq(actual,expected,name) {
      checks++;
      if(JSON.stringify(actual)!==JSON.stringify(expected)) failures.push({name,actual,expected});
    }
    const beast="诛尽杀绝的灭星兽", hand="灾虐的右手";
    function setup(names,ids=[1003]) {
      const units=[...ids,...names].map((x,i)=>({
        kind:i<ids.length?"ally":"enemy",name:"z"+i,id:"z"+i,
        effects:[],base:100,spd:100,ehp:10000,hp:4000,atk:1500,autoUlt:false
      }));
      set({...structuredClone(init),cycles:2,dg:{...init.dg,eHp:true,mt:1},units,events:[]});
      ids.forEach((id,i)=>applyDb(units[i],id));
      names.forEach((name,i)=>{
        if(!name)return;
        const z=units[i+ids.length];
        applyMon(z,MON.m.findIndex(m=>m.n===name));
        if(z.mon!==name)throw Error(name);
      });
    }
    function probe(names,fn) {
      setup(names);
      window.testCase=t=>{
        const enemies=names.map((_,i)=>t.byId["z"+(i+1)]);
        for(const z of enemies) z.ehc=z.ehx=10000;
        fn(t,...enemies);
      };
      try{simulate()}finally{window.testCase=null}
    }
    for (const stat of ["atk","brk"]) {
      function queue(t,z) {
        t.dotRecs.push({uid:"z0",en:z.id,k:"目标绑定",mult:0.1,stat,db:[],edb:[],t:0,seq:1});
      }
      probe(["",""],(t,x,y)=>{
        queue(t,x);t.hurtEnemy(x,11000,t.byId.z0);t.settleDmg();
        eq([!!x.gone,y.ehc],[true,10000],stat+" 原目标退场不转嫁");
      });
      probe([beast,hand],(t,x,y)=>{
        queue(t,x);t.settleDmg();
        eq([x.ehc,y.ehc],[10000,10000],stat+" 本体不可选时不转嫁到部件");
      });
      probe(["",""],(t,x,y)=>{
        queue(t,y);t.settleDmg();
        eq([x.ehc,y.ehc<10000],[10000,true],stat+" 在场非主目标照常扣血");
      });
    }
    const moon=t=>{
      t.actions.push({uid:"aha",t:0,__el:{parts:[{r:{total:120,trueAmt:120}}]}});
      t.settleDmg();
    };
    probe([beast,hand,""],(t,x,y,z)=>{
      moon(t);
      eq([x.ehc,y.ehc,z.ehc],[9940,9940,9940],"本体隐藏时只分两份，本体仅承受部件联动");
    });
    probe(["",""],(t,x,y)=>{
      moon(t);eq([x.ehc,y.ehc],[9940,9940],"无隐藏目标时均分");
    });
    for(const ids of [[1511,1502],[1502,1511]]){
      setup([""],ids);
      const d=elationDmgOf({uid:"aha",t:0,db:[],edb:[],seq:1});
      eq(d?.parts.map(p=>Number(p.u.tplId)),[1502,1511],"满月总在最后结算 "+ids);
    }
    return {checks,failures};
  });
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify(result));
  assert.equal(result.failures.length,0);
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
  try {await run(browser,process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
