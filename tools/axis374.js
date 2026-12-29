// node tools/axis374.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    probe(1107,0,(t,a,{b,x,y,z})=>{
      const hit=(src,target)=>t.apply({id:"hit1",type:"hit",target,value:10},src,src.color);
      const snap=(id,enh,mult,tw,tc,jd)=>{
        const m=t.marks.filter(m=>m.counterId).at(-1),d=window.axis.fuaDmgOf(m,get().units[0]);
        eq([m.counterId,m.eAll.ord[0],m.claraEnhanced],[id,id,enh],"反击对象");
        eq(Math.round(d.mult*100),mult,"倍率");
        eq(d.tw?.map(([i,w])=>[i,Math.round(w*100)])??null,tw,"实际伤害分配");
        eq([x,y,z].map(e=>e.tcur??300),tc,"削韧");
        eq([x,y,z].map(e=>e.jd),jd,"解读");
      };
      hit(z,"a");snap("z",false,160,null,[300,300,270],[26,1,2]);
      a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试");
      hit(x,"b");snap("x",true,480,[["x",67],["y",33]],[270,270,270],[27,2,2]);
      eq(a.cnt,1,"队友受击");
      t.next();hit(y,"a");snap("y",true,640,[["y",50],["x",25],["z",25]],[240,240,240],[28,3,3]);
      eq(a.cnt,0,"末次");
      get().units[0].xr={ca1:false};
      snap("y",true,480,[["y",67],["z",33]],[240,240,240],[28,3,3]);
      t.next();hit(x,"a");snap("x",false,160,null,[210,240,240],[29,3,3]);
    },()=>{get().dg={...get().dg,mt:2,eHp:true};const b=get().units[1];applyDb(b,1401);applyEquip(b)});
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
