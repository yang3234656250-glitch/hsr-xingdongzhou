// node tools/axis384.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,castOther,ENo,edbAll,settleDmg,marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    for(const id of [1001,1107,1221])for(const enhanced of (id===1001?[false]:[false,true]))probe(id,0,(t,a,{x,y,z,b})=>{
      z.hid=true;
      eq(t.ENo()[0].id,"y","主动选敌避开潜伏");
      if(enhanced){a.e=t.eCfg(a).maxE;t.castOther(a,"测试")}
      if(id===1001)b.shd={test:{v:10,left:3}};
      t.apply({id:"hit1",type:"hit",target:id===1001?"b":"a",dmg:100,value:10},z,z.color);
      const m=t.marks.find(m=>m.counterId);
      eq([m.counterId,m.eAll.ord[0]],["z","z"],"反击锁定攻击者 "+id);
      eq(t.edbAll().ord[0],"y","主动目标恢复");
      eq([x,y,z].map(e=>!!(e.tcur<300)),[false,id===1221||enhanced,true],"边位削韧 "+id);
      t.settleDmg();
      eq(z.ehc<z.ehx,true,"命中潜伏的来源");
      if(id!==1221&&!enhanced)eq([x.ehc===x.ehx,y.ehc===y.ehx],[true,true],"单体不误伤");
    },()=>{get().dg={...get().dg,mt:3,eHit:true,eHp:true};get().units.slice(3).forEach(z=>z.ehp=1000000)});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
