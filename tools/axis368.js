// node tools/axis368.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({byId,castOther,plannedCast,chainCast,checkUlts,hasSt,endSt,tickSt,stats,ultMarks,ultQ,TEAM0,apply,eCfg});\n"+call);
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
    for(const [id,k] of [[1310,"完全燃烧"],[1317,"结印"],[1221,"格挡"]]){
      probe(id,0,(t,a)=>{
        const max=t.eCfg(a).maxE;
        a.e=max;t.plannedCast(a,"测试");
        eq(t.hasSt(a,k),true,k+"进入");
        a.e=max;a.autoUlt=true;t.checkUlts();
        eq(t.ultMarks.length,1,k+"自动");
        t.plannedCast(a,"测试");
        eq(t.stats.fails,1,k+"手动");
        t.chainCast(a,"测试",2);t.checkUlts();
        eq(t.ultQ[a.id].length,1,k+"连开排队");
        eq(a.e,max,k+"未扣能量");
        a.autoUlt=false;t.endSt(a,k);t.checkUlts();
        eq(t.ultMarks.length,2,k+"退出后施放");
        eq(t.ultQ[a.id].length,0,k+"不重复消费");
      });
    }
    const buff=(z,key)=>z.buffs.some(b=>b.key.startsWith("a:"+key+":d"));
    const cast=(t,a)=>{a.e=t.eCfg(a).maxE;t.plannedCast(a,"测试")};
    probe(1313,2,(t,a,{b,c})=>{
      a.ultTargets=["b","c"];cast(t,a);
      eq([t.hasSt(b,"蒙福者"),buff(b,"mf"),buff(b,"e2")],[true,true,true],"星期日施加");
      cast(t,a);
      eq([buff(b,"mf"),buff(c,"mf"),buff(c,"e2")],[false,true,true],"转移");
      t.endSt(c,"蒙福者");
      eq([buff(c,"mf"),buff(c,"e2")],[false,false],"蒙福者结束");
    });
    probe(1403,4,(t,a,{x})=>{
      const active=()=>[t.hasSt(a,"结界"),buff(x,"jj"),buff(t.TEAM0,"rx")];
      cast(t,a);eq(active(),[true,true,true],"缇宝结界");
      t.tickSt(a,"start");eq(active(),[true,true,true],"缇宝首回合");
      t.tickSt(a,"start");eq(active(),[false,false,false],"缇宝第二回合");
      for(const key of ["sq","e4"])eq(t.TEAM0.buffs.find(b=>b.key.startsWith("a:"+key+":d"))?.expire,3,"秘技神启 "+key);
    },a=>{for(const e of a.effects)if(e.trigger==="start"&&["sq","e4"].includes(e.bk))e.off=false});
    probe(1410,4,(t,a,{x,b})=>{
      const active=()=>[t.hasSt(a,"结界"),buff(x,"ultd"),buff(x,"e4"),buff(b,"e2")];
      eq(active(),[true,true,true,true],"海瑟音开局结界");
      t.endSt(a,"结界");eq(active(),[false,false,false,false],"提前解除");
      cast(t,a);eq(active(),[true,true,true,true],"海瑟音终结技");
      for(let i=0;i<3;i++)t.tickSt(a,"start");
      eq(active(),[false,false,false,false],"海瑟音第三回合");
    },a=>{for(const e of a.effects)if(e.bk==="e2")e.off=false});
    for(const id of [1317,1310]){
      const a=setup(id);
      Object.assign(a,{base:100,spd:100,autoUlt:true,startE:100});
      for(const trigger of ["ebasic","skill","fskill"])a.effects.push({id:"test"+trigger,trigger,type:"energy",mode:"fixed",value:250,target:"self",note:"测试充能"});
      get().units=get().units.filter(u=>u===a||u.id==="x"||u.sm);get().cycles=3;
      const r=simulate();
      const ends=r.marks.filter(m=>m.label===(id===1317?"结印结束":"完全燃烧结束")).map(m=>m.t);
      eq(ends.length>0,true,"正常退出 "+id);
      eq(r.ultMarks.map(m=>m.t),[0,...ends],"满能量仅在退出后开大 "+id);
      eq(r.actions.filter(m=>m.uid==="a").slice(0,3).map(m=>m.t),id===1317?[0,100,200]:[0,62.5,125],"无重复额外回合 "+id);
    }
    for(const id of [1313,1403,1410]){
      const a=setup(id,4),b=get().units[1];
      Object.assign(a,{base:100,spd:100,autoUlt:false,startE:100,ultAfter:["b#1"],ultTargets:["b"]});
      Object.assign(b,{base:120,spd:120,act:"basic"});
      get().units=[a,b,get().units[3]];get().cycles=5;
      const r=simulate();
      const rows=r.actions.filter(m=>m.uid==="b");
      const has=(at,key)=>{const m=rows.find(z=>Math.round(z.t)===at);return [...m.db,...m.edb].some(v=>v[0]===key)};
      const [before,after,keys]=id===1313?[283,300,["cd"]]:id===1403?[167,250,["vuln","rx"]]:[250,333,["defRed","resRed"]];
      for(const key of keys)eq([has(before,key),has(after,key)],[true,false],"回合外开大快照 "+id+" "+key);
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
