// node tools/axis369.js index.html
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
  const html=src.replace(hook,"  window.axis={fuaDmgOf,ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({byId,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const n=await page.evaluate(()=>{
    const {get,set,simulate,applyDb,applyEquip,migrateTpl}=window.axis,init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    function setup(id,eid=0) {
      const units=["a","b","c","x","y","z"].map((id,i)=>({id,name:id,kind:i<3?"ally":"enemy",spd:100,base:100,effects:[],hp:4000,atk:1500,def:500,autoUlt:false,tough:300}));
      set({...structuredClone(init),cycles:2,units,events:[]});
      const a=units[0];
      applyDb(a,id);
      Object.assign(a,{eid,act:"skill",hp:4000,atk:1500,def:500,autoUlt:false,skTargets:["b","c"]});
      applyEquip(a);
      return a;
    }
    function probe(id,eid,fn,prep) {
      const a=setup(id,eid);
      if(prep) prep(a);
      window.testCase=t=>fn(t,t.byId.a,t.byId);
      simulate();
      window.testCase=null;
    }
    const count=(x,k)=>x.buffs.filter(b=>b.key.startsWith("a:"+k+":d")).length;
    const enter=(t,x)=>{x.gone=true;t.smnIn(x,1)};
    const revive=(t,x)=>{x.gone=true;t.reviveEnemy(x);eq(x.gone,false,"重新登场")};
    const phase=(t,x)=>{Object.assign(x,{ph:0,phs:[1000,1000],ehc:0});t.endBar(x,null);eq(x.ph,1,"转阶段")};
    for(const [id,eid,keys] of [[1406,0,["trv"]],[1321,2,["e2"]],[1504,6,["se","e1","e1b","e6"]],[1222,1,["e1"]],[1004,0,["hm"]]]){
      probe(id,eid,(t,a,{x,y})=>{
        const active=()=>keys.map(k=>count(x,k));
        const ones=keys.map(()=>1);
        eq(active(),ones,"开场 "+id);
        for(const reset of [enter,revive,phase,enter]){
          x.buffs.push({key:"temp",kind:"d",st:"vuln",v:20,src:"a",expire:Infinity});
          x.dots=[{v:1}];x.wk=[{v:1,testOld:true}];x.st={测试:{}};
          reset(t,x);
          eq(active(),ones,reset.name+id);
          eq([x.buffs.some(b=>b.key==="temp"),x.dots.length,x.wk.filter(w=>w.testOld).length,Object.keys(x.st).length],[false,0,0,0],"清空目标独有效果");
          eq(keys.map(k=>count(y,k)),ones,"其他敌人不叠加");
        }
        if(id===1222){
          const reduced=()=>t.edbSnap(x).some(b=>b[0]==="defRed"&&b[2]===20);
          eq(reduced(),false,"灵砂未击破");
          x.broken=true;eq(reduced(),true,"灵砂击破生效");
          enter(t,x);eq(reduced(),false,"新敌人不继承击破");
        }
        if(id===1504){
          const low=()=>t.edbSnap(x).some(b=>b[0]==="vuln"&&b[2]===12);
          x.ehc=400;eq(low(),true,"不死途半血追加易伤");
          enter(t,x);eq(low(),false,"新敌人重新判定血量");
        }
        if(id===1406){
          eq(t.edbSnap(x).some(b=>b[0]==="vuln"&&b[2]===40),true,"易伤快照");
          a.hc=0;t.fatalOf(a);eq(a.gone,true,"施放者倒下");
          eq(count(y,"trv"),0,"倒下移除");
          enter(t,x);eq(count(x,"trv"),0,"不再恢复");
        }
      },a=>{get().dg={...get().dg,eHp:true};if(id===1004){a.lc=23047;applyEquip(a)}});
    }
    for(const [id,key] of [[1403,"jj"],[1410,"ultd"]])probe(id,0,(t,a,{x})=>{
      a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试");
      enter(t,x);eq(count(x,key),1,"结界中召唤");
      phase(t,x);eq(count(x,key),1,"结界中换阶段");
      t.endSt(a,"结界");eq(count(x,key),0,"解除结界");
      revive(t,x);eq(count(x,key),0,"过期结界不补发");
    });
    probe(1407,0,(t,a,{x})=>{
      const dragon=Object.values(t.byId).find(z=>z.sm?.key==="dragon");
      t.summonOn(dragon,a,a.color);enter(t,x);eq(count(x,"realm"),1,"遗世冥域");
      t.summonOff(dragon);enter(t,x);eq(count(x,"realm"),0,"死龙离场");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
