// node tools/axis364.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({eH,hasSt,yunStrike,checkUlts,chainCast,castOther,ultMarks,byId,apply,atkAct,marks});\n"+call);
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
    const {MON,applyMon,ultDmgOf,fuaDmgOf}=window.axis;
    const hit=(t,en)=>t.apply({id:"hit",type:"hit",target:"a",value:5},en,en.color);
    for(const eid of [0,1,2,6])probe(1221,eid,(t,a,{x,y,z,b})=>{
      const card=get().units[0];
      const counters=()=>t.marks.filter(m=>m.uid==="a" && m.label==="追击");
      x.tcur=y.tcur=z.tcur=300;
      t.castOther(a,"测试");
      eq(t.hasSt(a,"格挡"),true,"格挡");
      eq(ultDmgOf(t.ultMarks[0],card),null,"开大无伤害");
      eq([counters().length,x.tcur,y.tcur],[0,300,300],"不开大削韧");
      const energy=a.e;
      hit(t,x);
      eq(t.hasSt(a,"格挡"),false,"受击结束格挡");
      eq(counters().length,1,"只反击一次");
      const m=counters()[0],d=fuaDmgOf(m,card);
      eq([m.yunKind,m.counterId,m.eAll.ord[0]],["mie","x","x"],"反击攻击者");
      eq([x.tcur,y.tcur,z.tcur],[240,270,300],"勘破削韧");
      eq(a.e-energy,30,"受击5+天赋15+追击10");
      eq(m.db.filter(z=>z[0]==="cd"&&z[1]==="u").length,1,"暴伤");
      eq(m.db.filter(z=>z[0]==="atkP"&&z[2]===30).length,1,"真刚");
      eq(Math.round(d.rnd*100),Math.round((eid>=1?9:6)*(eid>=5?77.76:72)),"灭弹射");
      hit(t,z);
      eq([counters().length,counters()[1].yunKind,counters()[1].counterId],[2,undefined,"z"],"普通反击");
      eq(z.tcur,270,"普通反击削韧");
    });
    probe(1221,0,(t,a,{x})=>{
      for(const [expired,kind] of [[true,"zhan"],[false,"mie"],[true,"mie"],[true,"zhan"]]){
        a.e=120;t.castOther(a,"测试");
        t.yunStrike(a,expired?null:x,expired);
        const m=t.marks.filter(m=>m.yunKind).at(-1);
        eq(m.yunKind,kind,"灼毂交替");
        eq(fuaDmgOf(m,get().units[0]).rnd,kind==="mie"?4.32:0,"斩没有额外伤害");
      }
    });
    probe(1221,0,(t,a,{x})=>{
      a.e=240;t.castOther(a,"测试");t.chainCast(a,"测试",2);t.checkUlts();
      eq(t.ultMarks.length,1,"格挡时不能连开");
      t.yunStrike(a,x);t.checkUlts();
      eq(t.ultMarks.length,2,"结束后继续连开");
    });
    function battle(eid,action,options={}) {
      const a=setup(1221,eid),b=get().units[1],x=get().units[3];
      Object.assign(a,{base:50,spd:50,autoUlt:true,startE:100,...options});
      Object.assign(b,{base:1,spd:1,maxE:200,startE:0,effects:[{id:"listen",trigger:"aFua",allyWho:"others",target:"self",type:"energy",mode:"fixed",value:7,note:"追击联动"}]});
      if(action==="charge"){
        applyMon(x,MON.m.findIndex(m=>m.n==="蚕食者之影"));x.seq=[867];
      }
      Object.assign(x,{base:100,spd:100,atkWho:action==="skip"?"":"a"});
      get().units=[a,b,x];get().cycles=1;
      const r=simulate();
      return {r,ms:r.marks.filter(m=>m.uid==="a" && m.label==="追击")};
    }
    for (const [eid,act,k] of [[0,"charge","zhan"],[6,"charge","mie"],[6,"hit","mie"],[0,"hit","mie"],[6,"skip","zhan"]]){
      const {r,ms}=battle(eid,act);
      eq(r.ultMarks[0].t,0,"开局开大");
      eq(ms.map(m=>[m.t,m.yunKind]),[[100,k]],"实战 "+act+eid);
      eq(r.eH.b.filter(e=>e.why==="追击联动").map(e=>[e.t,e.w]),[[100,7]],"队友联动");
      eq(r.eH.a.filter(e=>e.why==="追加攻击回能").map(e=>[e.t,e.w]),[[100,10]],"追击回能");
    }
    const custom=battle(0,"hit",{fuaE:0,mult:{u:3.5}});
    eq(custom.r.eH.a.some(e=>e.why==="追加攻击回能"),false,"手动零回能");
    eq(fuaDmgOf(custom.ms[0],get().units[0]).v,3.5,"手填倍率");
    probe(1221,0,(t,a,{x})=>{
      a.e=240;t.castOther(a,"测试");
      hit(t,x);
      eq(t.ultMarks.length,2,"第一次反击后开大");
      eq(t.hasSt(a,"格挡"),true,"新格挡不能被上次受击移除");
    },a=>{a.ultAfter=["a#f1"]});
    {
      const a=setup(1221),e=a.effects.find(z=>z.bk==="ult");
      e.note=e.note.replace("在反击时结算","勘破的伤害显示在开大上");
      e.off=true;e.value=77;a.fuaE=4;get().tv=363;
      migrateTpl(get());migrateTpl(get());
      eq([e.value,e.off,a.fuaE,e.note.includes("在反击时结算")],[77,true,4,true],"保存用户设置");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
