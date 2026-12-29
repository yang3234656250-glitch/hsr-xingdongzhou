// node tools/axis371.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,fx,skillTargets,fireEv,onAction,hasSt,endTurn,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const hit=(t,src,target)=>t.apply({id:"hit1",type:"hit",target,value:10},src,src.color);
    const crit=a=>a.buffs.some(b=>b.key==="a:hz:dcd");
    probe(1408,0,(t,a,{x,b})=>{
      a.e=0;
      hit(t,x,"a");eq([a.e,crit(a)],[1,false],"敌人单攻不给暴伤");
      hit(t,x,"allies");eq([a.e,crit(a)],[2,false],"群攻一次");
      hit(t,x,"b");eq(a.e,2,"打别人");
      a.st["变身"]={by:"a"};hit(t,x,"a");eq(a.e,2,"变身不充能");
      delete a.st["变身"];
      t.skillTargets(a,"skill",a);eq(a.e,2,"自己不是其他目标");
    });
    for(const [targets,n] of [[["allies","others","a"],1],[["a"],1],[["skpick","allies"],1],[["c"],0]]){
      probe(1408,0,(t,a,{b})=>{
        a.e=0;t.onAction(b,"skill");
        eq([a.e,crit(a)],[n,!!n],"队友技能只结算一次 "+targets);
      },()=>Object.assign(get().units[1],{skTargets:["a"],effects:targets.map((target,i)=>({id:"q"+i,target,trigger:"skill",type:"dbuf",mode:"atk",value:5}))}));
    }
    probe(1408,0,(t,a,{b})=>{
      a.e=0;b.e=t.eCfg(b).maxE;t.plannedCast(b,"测试");
      eq([a.e,crit(a)],[1,true],"艾丝妲群体终结技");
    },()=>applyDb(get().units[1],1009));
    probe(1414,0,(t,a,{b,c})=>{
      const dragon=Object.values(t.byId).find(z=>z.sm?.key==="long");
      const skill=()=>{for(const e of t.fx(a,"skill"))t.apply(e,a,a.color)};
      a.skN=1;skill();eq([t.hasSt(b,"同袍"),dragon.gone],[true,false],"召唤龙灵");
      a.skN=2;skill();eq([t.hasSt(c,"同袍"),dragon.gone],[true,false],"换人不离场");
      b.hc=0;t.fatalOf(b);eq(dragon.gone,false,"前同袍倒下");
      c.hc=0;t.fatalOf(c);eq(dragon.gone,true,"当前同袍倒下");
    });
    probe(1409,2,(t,a,{b,c})=>{
      const hp=z=>z.buffs.some(e=>e.kind==="hp"&&e.own&&e.src===a.id);
      eq([hp(b),hp(c)],[true,true],"风堇秘技各自计时");
      const fast=()=>b.buffs.find(e=>e.own&&e.v===30)?.left;
      b.turns=1;t.fireEv("hpLoss",b);t.endTurn(b);eq(fast(),2,"获得当回合不扣");
      b.turns++;t.endTurn(b);eq([fast(),hp(b),hp(c)],[1,false,true],"计时独立");
      b.turns++;t.endTurn(b);eq(fast(),undefined,"第二个完整回合结束");
    },a=>{a.effects.find(e=>e.type==="hpup"&&e.trigger==="start"&&e.target==="allies").off=false});
    for(const who of ["a","all","b"]){
      const a=setup(1408),x=get().units.find(u=>u.id==="x");
      get().cycles=1;get().units=get().units.filter(u=>u.kind==="ally"||u===x);
      Object.assign(x,{atkWho:who,hitE:10,spd:120,base:120});
      const r=simulate();
      eq(r.eH.a.filter(e=>e.why?.includes("被敌人攻击")).length,who==="b"?0:1,"实际攻击 "+who);
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
