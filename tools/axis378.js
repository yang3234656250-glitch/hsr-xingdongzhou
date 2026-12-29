// node tools/axis378.js index.html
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
  const html=src.replace(hook,"  window.axis={allUnits,dmgOf,memDmgOf,fuaDmgOf,ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({byId,addCnt,mimiAct,hasSt,dbSnap,endTurn,fx,doFua,hitN,at:(u,k)=>{atkCtx={u,k}},hitEns,atkAct,ultMarks,setRec:r=>{curRec=r},marks,next:()=>{t++},smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    for(const id of [8007,8008])for(const eid of [0,1])probe(id,eid,(t,a,{b,c,x,y,z})=>{
      const m=Object.values(t.byId).find(o=>o.sm?.key==="mimi");
      const buff=()=>t.dbSnap(b).filter(v=>["cr","rx"].includes(v[0])).map(v=>v.slice(0,3));
      if(m.gone)t.summonOn(m);
      a.cnt=95;b.e=0;
      const r={};t.mimiAct(m,r);
      eq([r.mimiSupport,t.hasSt(a,"迷迷充能满"),buff()],[false,true,[]],"普通攻击充满后等待");
      const before=[x.jd,y.jd,z.jd,b.e,a.cnt];
      const sr={};t.mimiAct(m,sr);
      eq([sr.mimiSupport,t.hasSt(a,"迷迷充能满")],[true,false],"辅助结束");
      eq(window.axis.memDmgOf(sr,m),null,"声援无伤害");
      eq([x.jd,y.jd,z.jd,b.e,a.cnt],before,"辅助不触发攻击或5%充能");
      const expected=eid?[["cr","",10],["rx","mimi",1]]:[["rx","mimi",1]];
      eq(buff(),expected,"声援与一魂");
      for(let i=1;i<=3;i++){a.turns++;t.endTurn(a)}
      eq(buff(),expected,"开拓者行动不消耗声援");
      for(let i=1;i<=3;i++){b.turns++;t.endTurn(b);eq(buff(),i<3?expected:[],"持有者 "+i)}
    },()=>{const b=get().units[1];applyDb(b,1401);applyEquip(b)});
    for(const id of [8007,8008]){
      const a=setup(id,1);
      const e=a.effects.find(x=>x.note?.includes("声援")&&x.bk==="rx"&&!x.eq);
      Object.assign(e,{off:true,target:"c",trigger:"cnt",count:"",needSt:null});
      const s=get();s.tv=377;migrateTpl(s);migrateTpl(s);
      eq([e.trigger,e.off,e.target,e.needSt,e.count],["ally",true,"c","迷迷充能满","own"],"迁移");
    }
    {
      const a=setup(8007,1);a.act="skill";get().cycles=5;
      const r=simulate(), mem=r.actions.filter(x=>x.mimiSupport!=null);
      eq(mem.slice(0,3).map(x=>x.mimiSupport),[false,true,false],"连续行动");
      const u=window.axis.allUnits().find(y=>y.id===mem[0].uid);
      eq(mem.slice(0,3).map(x=>!!window.axis.dmgOf(x,u)),[true,false,true],"回放伤害");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
