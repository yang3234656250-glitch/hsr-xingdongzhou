// node tools/axis372.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,edbAll,fx,eAtkOf,dbSnap,hasWk,endTurn,smnIn,reviveEnemy,endBar,edbSnap,apply,plannedCast,eCfg,endSt,fatalOf,summonOn,summonOff});\n"+call);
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
    const {MON,applyMon,ultDmgOf}=window.axis;
    const cast=(t,a)=>{a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试")};
    for(const eid of [0,3,6])probe(1410,eid,(t,a,{x,y})=>{
      x.eatk=1000;
      eq(t.eAtkOf(x),850,"开局结界");
      cast(t,a);eq(t.eAtkOf(x),850,"刷新不叠加");
      x.gone=true;t.smnIn(x,1);eq(t.eAtkOf(x),850,"新敌人减攻");
      t.endSt(a,"结界");eq(t.eAtkOf(x),1000,"结界结束");
      for(const e of t.fx(a,"skill"))t.apply(e,a,a.color);
      const vuln=z=>z.buffs.some(b=>b.key==="a:skv:dvuln");
      for(let i=0;i<2;i++)t.endTurn(x);
      eq([vuln(x),vuln(y)],[true,true],"两个敌人易伤");
      t.endTurn(x);eq([vuln(x),vuln(y)],[false,true],"敌人独立计时");
    });
    for(const tech of [true,false])for(const active of [true,false])probe(1405,0,(t,a,{x,y})=>{
      const enabled=tech&&active;
      eq(t.hasWk(x,"风"),enabled,"普通开怪添加风弱点");
      eq(t.hasWk(y,"风"),enabled,"全体");
      eq(x.oCut||0,enabled?30:0,"无原生弱点开战削韧");
      if(enabled)eq(x.wk.find(w=>w.key==="a:fearOpen").left,3,"持续三回合");
    },a=>{
      const s=get();s.dg={...s.dg,oAtk:active,oCutPts:10,noBrk:false};
      applyMon(s.units.find(u=>u.id==="x"),2);
      a.effects.find(e=>e.bk==="fearOpen").off=!tech;
    });
    probe(1405,0,(t,a,{x})=>{
      eq(t.hasWk(x,"火"),true,"跟随实际开怪角色");
      eq(t.hasWk(x,"风"),false,"不是那刻夏自身属性");
    },a=>{
      const s=get(),b=s.units[1];applyDb(b,1003);
      b.effects.push({id:"op",trigger:"start",type:"hitd",note:"秘技测试",target:"enemies",value:0});
      s.opener="b";a.effects.find(e=>e.bk==="fearOpen").off=false;
    });
    for(const eid of [3,4,6])probe(1312,eid,(t,a)=>{
      for(const oc of [0,2,7]){
        const d=ultDmgOf({uid:a.id,oc,db:t.dbSnap(a),edb:[],eAll:t.edbAll()},get().units[0]);
        eq(+d.v.toFixed(5),+((6+oc)*(eid>=4?0.708:0.648)).toFixed(5),"米沙每段倍率 "+eid+" "+oc);
      }
    });
    for(const [id,bk] of [[1405,"fearOpen"],[1410,"haloAtk"]]){
      const a=setup(id),s=get();
      a.effects=a.effects.filter(e=>e.bk!==bk);
      const sk=a.effects.find(e=>e.bk==="skv");
      if(sk)delete sk.count;
      s.tv=371;migrateTpl(s);migrateTpl(s);
      eq(a.effects.filter(e=>e.bk===bk).map(e=>!!e.off),[id===1405],"迁移只补一次");
      if(sk)eq(sk.count,"own","旧战技计时");
    }
    {
      const a=setup(1312,4),s=get();
      Object.assign(a.effects.find(e=>e.bk==="e4x"),{note:"E4：终结技每段倍率 +6%（每段 60% → 66%）",value:10,mode:"xtra",off:true});
      s.tv=371;migrateTpl(s);
      eq(a.effects.filter(e=>e.bk==="e4x").map(e=>[e.mode,e.value,e.off]),[["mltHit",6,true]],"米沙迁移保留开关");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
