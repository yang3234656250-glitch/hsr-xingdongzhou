// node tools/axis370.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,atkAct,fx,addCnt,fireAll,fireEv,hasSt,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const has=(u,k)=>u.buffs.some(b=>b.key.startsWith("a:"+k+":d"));
    const cast=(t,a)=>{a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试")};
    const run=(t,a,k)=>{for(const e of t.fx(a,k))t.apply(e,a,a.color)};
    for(const eid of [5,6])probe(1314,eid,(t,a,{b})=>{
      b.st["收债人"]={by:a.id};a.cnt=0;a.lastAct="basic";
      t.atkAct(a,false,"basic");eq(a.cnt,eid===6?6:3,"六魂本人也持有收债人");
      t.atkAct(a,true,"fua");eq(a.cnt,eid===6?6:3,"本人天赋追击不充能");
    });
    for(const event of ["break","ekill"])probe(1315,4,(t,a,{x,y,z})=>{
      run(t,a,"skill");
      const active=()=>[t.hasSt(a,"绝命对峙"),t.hasSt(y,"嘲讽"),has(y,"jm"),has(y,"e4"),has(a,"jmdr")];
      eq(active(),[true,true,true,true,true],"对峙");
      x.st["嘲讽"]={by:"b"};
      t.fireAll(event,z);eq(t.hasSt(a,"绝命对峙"),true,"非对峙目标");
      t.fireAll(event,y);eq(active(),[false,false,false,false,false],"对峙解除 "+event);
      eq(t.hasSt(x,"嘲讽"),true,"保留其他来源嘲讽");
    });
    probe(1321,6,(t,a,{b,c})=>{
      eq(a.dlP,"c","开怪队友");
      eq([has(c,"e1g"),has(c,"e6"),has(b,"e6")],[true,true,false],"共舞者星魂");
      b.dist=c.dist=10000;run(t,a,"fua");
      eq([b.dist,c.dist],[10000,8000],"共舞者拉条");
      c.hc=0;t.fatalOf(c);
      eq([a.dlP,has(b,"e1g"),has(b,"e6")],["b",true,true],"伙伴更换");
    },a=>{get().units[2].effects.push({trigger:"start",type:"hitd",note:"秘技测试",target:"enemies",value:0});get().opener="c"});
    probe(1412,1,(t,a,{b,c})=>{
      a.cnt=4;cast(t,a);
      eq([t.hasSt(a,"军功"),t.hasSt(a,"爵位"),t.hasSt(b,"爵位")],[true,true,false],"终结技默认首位");
      for(const k of ["jw","jwp","e1j"])eq(has(a,k),true,"爵位 "+k);
    },a=>{a.effects.find(e=>e.trigger==="start"&&e.type==="cast").off=true});
    probe(1412,1,(t,a,{b})=>{
      run(t,a,"skill");a.cnt=5;
      eq(t.hasSt(b,"军功"),true,"战技目标");
      b.hc=0;t.fatalOf(b);cast(t,a);
      eq([a.cnt,t.hasSt(a,"军功"),t.hasSt(a,"爵位")],[2,true,false],"原持有者倒下后重置");
    });
    for(const eid of [1,2])for(const tech of [false,true])probe(1407,eid,(t,a)=>{
      eq(a.dist===0,tech&&eid===2,"死龙秘技 "+eid+tech);
    },a=>{for(const e of a.effects)if(e.type==="summon"&&e.trigger==="start")e.off=!tech});
    {
      const a=setup(1412,1),s=get();
      for(const e of a.effects)if(e.trigger==="cntUp"&&e.target==="st:军功")e.target="skpick";
      const i=a.effects.findIndex(e=>e.trigger==="ult"&&e.stKey==="军功");
      a.effects.splice(i+1,0,a.effects.splice(i,1)[0]);
      s.tv=369;migrateTpl(s);
      eq(a.effects.filter(e=>e.trigger==="cntUp"&&e.target==="st:军功").length,4,"旧爵位升级");
      eq(a.effects.filter(e=>e.trigger==="ult").slice(0,2).map(e=>e.type),["state","count"],"旧存档授予顺序");
    }
    {
      const a=setup(1321,6),s=get();
      const p=a.effects.filter(e=>e.eq&&e.target==="dlp");
      for(const e of p){e.target="b";e.off=true}
      s.tv=369;migrateTpl(s);
      eq(p.map(e=>[e.target,e.off]),Array(3).fill(["dlp",true]),"旧存档共舞者保留开关");
    }
    {
      const a=setup(1314,6),s=get();
      const note="E6：场上有【收债人】时翡翠自己施放攻击后，每击中 1 名敌方目标也获得 1 点充能（按敌人卡数量）";
      a.effects.push({note,eq:"e6",type:"count"},{note,type:"count"});
      s.tv=369;migrateTpl(s);
      eq(a.effects.filter(e=>e.note===note).map(e=>!!e.eq),[false],"只移除旧星魂重复项");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
