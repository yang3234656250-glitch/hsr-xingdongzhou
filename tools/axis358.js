// node tools/axis358.js index.html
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
  const html=src.replace(hook,"  window.axis={applyMon,MON,renderEditor,renderTurnActs,renderSkTargets,dmgOf,simulate,applyDb,applyEquip,migrateTpl,DB,get:()=>S,set:s=>{S=s}};\n"+hook)
    .replace(call,"    if(window.prepare) window.prepare(U,summonOn); if(window.testCase) return window.testCase({batchFx,summonOn,summonOff,spdOf,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html",body:html}):route.abort());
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
    const direct=v=>({kind:"d",st:"cd",sc:"",v});
    const converted={...direct(80),converted:true};
    const amount=(t,u)=>t.dbSnap(u).filter(r=>r[0]==="cd").reduce((n,r)=>n+r[2],0);
    for(const eid of [0,6]){
      probe(1313,eid,(t,a,b)=>{
        a.cd=100;
        const e=t.fx(a,"ult").find(e=>e.bk==="mf"&&e.mode==="cd");
        t.apply({...e,target:"b"},a,a.color);
        const expected=x=>Math.round((e.value*x/100+e.flat)*100);
        eq(Math.round(100*amount(t,b.b)),expected(100),"星期日基础");
        a.buffs.push(direct(20),converted);
        eq(Math.round(100*amount(t,b.b)),expected(120),"蒙福者随动且排除换算");
        a.buffs.pop();a.buffs.pop();
        eq(Math.round(100*amount(t,b.b)),expected(100),"直接增益到期");
      });
      for(const id of [8007,8008])probe(id,eid,(t,a,b)=>{
        a.cd=100;
        const m=Object.values(b).find(z=>z.sm?.key==="mimi");
        const e=t.fx(a,"smOn").find(e=>e.bk==="mimi");
        const expected=x=>Math.round((e.value*x/100+e.flat)*100);
        t.summonOn(m,a,a.color);
        const bonus=()=>Math.round(100*amount(t,b.b));
        eq(bonus(),expected(100),"迷迷基础");
        a.buffs.push(direct(40));
        eq(bonus(),expected(100),"单独加给开拓者");
        m.buffs.push(direct(20),converted);
        eq(bonus(),expected(120),"只取迷迷直接加成");
        t.summonOff(m);
        eq(bonus(),0,"离场");
        t.summonOn(m,a,a.color);
        eq(bonus(),expected(100+m.buffs.filter(z=>z.st==="cd"&&!z.converted).reduce((n,z)=>n+z.v,0)),"重新登场不重复");
      });
      probe(1001,eid,(t,a,b)=>{
        const marks=()=>t.marks.filter(m=>m.label==="追击"&&m.uid==="a");
        const shield=u=>u.shd={test:{v:10,left:3}};
        const hit=(u,enemy=b.z)=>t.apply({id:"hit",type:"hit",target:u.id,dmg:100,value:0},enemy,enemy.color);
        for(let i=0;i<4;i++)hit(b.c);
        eq(marks().length,0,"无盾不消耗次数");
        shield(b.b);shield(b.c);
        t.batchFx(()=>{
          hit(b.b);hit(b.c);
          eq(t.shOf(b.b),0,"当次破盾");
          eq(marks().length,0,"攻击尚未结束");
        });
        eq(marks().length,1,"群攻反击一次");
        eq(marks()[0].eAll.ord[0],"z","反击来源");
        eq(t.edbAll().ord[0],"y","主目标恢复");
        t.settleDmg();
        eq([b.x,b.y,b.z].map(z=>z.ehc<z.ehx),[false,false,true],"伤害归属");
        eq([b.x,b.y,b.z].map(z=>z.tcur<300&&z.tcur!=null),[false,false,true],"削韧归属");
        for(let i=0;i<5;i++){shield(b.b);hit(b.b,b.x)}
        eq(marks().length,eid?3:2,"回合上限");
      },()=>{
        get().dg={eHit:true,eHp:true};
        get().units.slice(3).forEach(z=>z.ehp=1000000);
      });
    }
    for (const id of [1313,8007,8008]){
      const a=setup(id);
      const e=a.effects.find(e=>e.srcS==="cd"&&e.mode==="cd");
      e.note=e.note.replace("随星期日直接暴伤增益变化，不计换算暴伤","按卡片面板暴伤").replace("按开拓者面板加迷迷的直接暴伤增益，不计换算暴伤","按开拓者面板暴伤算");
      e.off=true;e.value=17;e.target="b";
      const s=get();s.tv=357;
      migrateTpl(s);migrateTpl(s);
      eq([s.tv,e.off,e.value,e.target,e.note.includes("不计换算暴伤")],[init.tv,true,17,"b",true],"旧配置 "+id);
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
