// node tools/axis373.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,actOf,fx,atkAct,teamFire,hpCur,spdOf,onAction,fireEv,fireAll,endTurn,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const run=(t,a,k)=>{for(const e of t.fx(a,k))t.apply(e,a,a.color)};
    for(const eid of [0,6])for(const who of ["a","b"])probe(1314,eid,(t,a,all)=>{
      const h=all[who],self=h===a,spd=t.spdOf(h),hp=t.hpCur(h);
      const n=()=>a.buffs.find(b=>b.key==="a:dp:dcd")?.n||0;
      a.skTargets=[who];a.skN=1;run(t,a,"skill");
      eq(t.spdOf(h),spd+(self?0:30),"收债人加速 "+who);
      const before=n();run(t,a,"turn");t.teamFire("aTurn",a);
      eq(n()-before,self||eid===6?3:0,"翡翠自身回合只计一份 "+who+eid);
      if(!self){const v=n();t.teamFire("aTurn",h);eq(n()-v,3,"队友当品")}
      h.lastAct="basic";t.atkAct(h,false,"basic");
      eq(t.hpCur(h),hp*(self?1:0.98),"自己攻击不扣血 "+who);
      eq(h.buffs.some(b=>b.key==="a:rx:drx"),true,"关联附伤");
      eq(["x1",1,2].map(key=>t.actOf(a,key,false)),["basic","basic","basic"],"额外回合不提前解除限制");
      t.endSt(h,"收债人");
      eq(t.actOf(a,3,false),"skill","状态消失恢复战技");
      eq([t.spdOf(h),!!a.force,h.buffs.some(b=>b.key==="a:rx:drx")],[spd,false,false],"提前解除");
    });
    probe(1314,0,(t,a,{b})=>{
      a.skN=1;run(t,a,"skill");b.hc=0;t.fatalOf(b);
      eq(!!a.force,false,"持有者倒下不再强制普攻");
    });
    probe(1006,0,(t,a,{x})=>{
      t.fireEv("break",x);
      const deb=()=>x.buffs.find(b=>b.key==="a:qx:ddefRed");
      eq(deb()?.left,4,"银狼击破缺陷");
      t.endTurn(a);eq(deb()?.left,4,"施放者不扣");
      t.endTurn(x);eq(deb()?.left,3,"敌人回合扣一次");
    });
    for(const eid of [0,6])probe(1225,eid,(t,a,{b,y})=>{
      a.skN=1;run(t,a,"skill");b.lastAct="basic";t.atkAct(b,false,"basic");
      const deb=()=>y.buffs.filter(z=>z.key==="a:zz:ddefRed").map(z=>z.left);
      eq(deb(),[2],"减防只有一份");
      t.endTurn(y);eq(deb(),[1],"按目标回合");
      t.atkAct(b,false,"basic");eq(deb(),[2],"刷新两回合");
      t.endTurn(y);t.endTurn(y);eq(deb(),[],"减防结束");
    });
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
