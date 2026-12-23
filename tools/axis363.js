// node tools/axis363.js index.html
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
  const html=src.replace(hook,"  window.axis={ultDmgOf,applyMon,MON,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.testCase) return window.testCase({redAdd,redLeave,skWrap,negAdd,castOther,ultMarks,byId,apply,atkAct,marks});\n"+call);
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
    const prep=a=>{get().dg={...get().dg,mt:1};a.startE=0};
    probe(1308,2,(t,a,{x,y,z,b})=>{
      eq(a.redMap?.get(x),5,"赤鬼");
      t.apply(a.effects.find(e=>e.trigger==="skill"&&e.type==="energy"),a,a.color);
      eq(a.redMap.get(x),6,"战技");
      t.redAdd(a,2,[z],false);
      t.skWrap(b,"s",()=>{t.negAdd(b,"dot",y);t.negAdd(b,"spd",z)});
      eq([a.redMap.get(z),a.redMap.get(y),a.e],[3,undefined,7],"多目标负面单次");
      z.gone=true;t.redLeave(z);
      eq([a.redMap.has(z),a.redMap.get(x)],[false,9],"离场转移");
      t.apply(a.effects.find(e=>e.trigger==="turn"&&e.type==="energy"),a,a.color);
      eq(a.redMap.get(x),10,"二魂");
    },prep);
    for(let n=0;n<=9;n++)probe(1308,0,(t,a,{x,y})=>{
      a.redMap=new Map([[x,n],[y,9-n]]);
      a.e=11;
      t.castOther(a,"测试");
      const m=t.ultMarks.at(-1),d=ultDmgOf(m,get().units[0]);
      const hits=Math.ceil(n/3);
      eq(m.red.reduce((s,x)=>s+x,0),n,"三刀消层");
      eq([a.redMap.get(x),a.redMap.has(y),a.e],[2,false,2],"返渡清场，四相断我");
      eq(a.buffs.find(b=>b.key.includes(":lx:"))?.v||0,hits*30,"雷心");
      eq([Math.round(d.v*100),Math.round(d.adj*100)],[192+15*(n+hits),120+15*(n+hits)],"终结技倍率");
      const custom=ultDmgOf(m,{...get().units[0],mult:{u:5}});
      eq(custom.v,5,"手填倍率");
    },prep);
    probe(1308,0,(t,a,{x,y,b})=>{
      const count=()=>t.marks.filter(m=>m.uid==="a" && m.label==="追击").length;
      const start=a.e; a.redMap=new Map([[y,3]]);
      t.atkAct(b,false,"basic");
      eq(count(),0,"没打中带层目标不追击");
      t.atkAct(b,false,"skill");
      eq([count(),a.redMap.get(y),a.e],[1,4,start+1],"命中带层目标追加并加层");
      t.atkAct(b,false,"skill");
      eq(count(),1,"每回合一次");
    },a=>{
      prep(a);a.ex=true;applyEquip(a);
      const b=get().units[1]; applyDb(b,1003);applyEquip(b);
    });
    {
      const a=setup(1308,2);prep(a);
      a.autoUlt=true;a.spd=150;get().cycles=5;
      const r=simulate(),m=r.ultMarks.find(m=>m.uid==="a");
      eq(m?.red,[3,3,3],"完整模拟九层");
    }
    for (const i of [228,229]){
      const a=setup(1003),en=get().units[3];
      applyMon(en,i);
      const m=MON.m[i];
      eq(en.seq.includes(870),false,"默认无空招");
      for(const custom of [false,true]){
        en.seq=custom?[867,870]:m.oldSeq363.slice();get().tv=362;
        migrateTpl(get());migrateTpl(get());
        eq(en.seq,custom?[867,870]:m.q,"保留自编顺序");
      }
    }
    for(const speed of [1,150,1050]){
      const a=setup(1003),en=get().units[3];
      applyMon(en,228);
      Object.assign(en,{seq:[867,868],spd:100,base:100,atkWho:"a"});
      Object.assign(a,{act:"basic",autoUlt:false,base:speed,spd:speed});
      Object.assign(get(),{cycles:3,units:[a,en]});
      const r=simulate(),acts=r.actions.filter(z=>z.uid===en.id);
      const hits=r.actions.filter(z=>z.uid==="a" && r.actions.indexOf(z)>r.actions.indexOf(acts[0]) && r.actions.indexOf(z)<r.actions.indexOf(acts[1])).length;
      eq(acts[1].recall,Math.max(0,9-hits),"追忆刻度 "+speed);
      eq(r.log.some(l=>l.text.includes("没有剩余追忆刻度")),speed>1000,"耗尽后失败");
    }
    function guardian(custom,brk=false) {
      const a=setup(brk?1002:1003),[_,b,c,en]=get().units;
      applyMon(en,MON.m.findIndex(m=>m.n==="千星戍卫"));
      Object.assign(en,{base:100,spd:100,atkWho:"rot",tough:30,...custom});
      for (const w of [a,b]) Object.assign(w,{act:"basic",autoUlt:false,base:1,spd:1,startE:0});
      if(brk) a.base=a.spd=70;
      Object.assign(get(),{cycles:4,units:[a,b,en],dg:{...get().dg,brk:true}});
      const r=simulate(),acts=r.actions.filter(z=>z.uid===en.id);
      return {r,acts};
    }
    {
      const {r,acts}=guardian({});
      eq(guardian({},true).acts.slice(0,2).map(z=>[z.t,z.eNat]),[[100,1019],[225,1019]],"击破解除正义执行");
      eq(acts.slice(0,5).map(z=>[z.t,z.eNat]),[[100,1019],[200,1016],[200,1017],[300,1016],[300,1017]],"正义执行连击");
      eq(guardian({seq:[1016]}).acts.slice(0,3).map(z=>z.t),[100,200,300],"手填顺序");
      eq(guardian({skOv:{3:1016}}).acts[2].eskill,MON.sk[1016].n,"逐次指定优先");
      eq(r.eH.a.filter(z=>z.t===200).length,0,"连击不换人");
      eq(r.eH.a.filter(z=>z.t===300).map(z=>z.w),[5,10],"连击回能");
    }
    {
      const a=setup(1308);
      a.ex=true;applyEquip(a);
      const e=a.effects.find(e=>e.bk==="lx");
      e.note=e.note.replace("按三刀实际消层次数叠加","按开大直接叠满");
      e.off=true;e.value=66;e.duration=8;
      get().tv=362;migrateTpl(get());migrateTpl(get());
      eq([e.value,e.duration,e.off,e.note.includes("实际消层")],[66,8,true,true],"雷心保留手调");
    }
    {
      const a=setup(1308);prep(a);
      get().units=[a];get().cycles=7;a.spd=150;a.autoUlt=true;
      eq(simulate().ultMarks[0]?.red,[3,3,3],"无敌人卡");
    }
    {
      const a=setup(1003),en=get().units[3];
      applyMon(en,228);en.seq=MON.m[228].oldSeq363.slice();en.skOv={4:870};
      get().tv=362;migrateTpl(get());
      eq(en.seq,MON.m[228].oldSeq363,"保留逐次指定的原顺序");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
