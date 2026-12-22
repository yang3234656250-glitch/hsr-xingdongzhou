// node tools/axis357.js index.html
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
    .replace(call,"    if(window.prepare) window.prepare(U,summonOn); if(window.testCase) return window.testCase({summonOn,summonOff,spdOf,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const dragon=b=>Object.values(b).find(u=>u.sm?.key==="dragon");
    probe(1407,0,(t,a,b)=>{
      const u=dragon(b);
      const talent=t.fx(a,"hpLoss").filter(e=>e.bk==="tal");
      eq(talent.length,2,"天赋");
      const own=talent.find(e=>e.target==="self"||e.target==="a");
      t.apply(own,a,a.color);t.apply(own,a,a.color);
      t.summonOn(u,a,a.color);
      const buff=z=>z.buffs.find(f=>f.key==="a:tal:ddmg");
      eq(buff(a)?.n,2,"本体");
      eq(buff(u)?.n,2,"继承 "+talent.map(e=>e.target)+" "+u.id);
      eq(buff(a)===buff(u),false,"独立副本");
      t.summonOn(u,a,a.color);
      eq(buff(u).n,2,"重复召唤");
    });
    function breath(hps,eid=0,on=true){
      probe(1407,eid,(t,a,b)=>{
        const u=dragon(b);
        t.summonOn(u,a,a.color);
        const speed=t.spdOf(u);
        t.advanceTurn(u);
        const rec={uid:u.id,t:0,act:"basic"};
        t.annRec(rec);
        for(const e of t.fx(a,"smTurn"))t.apply(e,a,a.color);
        const stop=on&&hps.every(h=>h===1);
        eq(rec.selfCost?.boom,!stop,"自爆 "+JSON.stringify(rec.selfCost));
        eq(t.marks.some(m=>m.label.includes("倒置的火炬")),stop,"火炬");
        if(stop){
          eq(rec.selfCost.n,1,"致命后停手");
          eq(t.spdOf(u),speed+u.base,"速度");
          t.endTurn(u);
          eq(t.spdOf(u),speed+u.base,"当前回合保留");
          t.advanceTurn(u);t.endTurn(u);
          eq(t.spdOf(u),speed,"下一回合结束");
        }
      },()=>{get().dg={eHp:on};get().units.slice(3).forEach((z,i)=>z.ehp=hps[i])});
    }
    breath([1,1,1]);breath([1,1,1],2);breath([1,1,1],0,false);breath([1,1,1e9]);
    const {MON,applyMon}=window.axis;
    const m=MON.m.findIndex(m=>m.w?.length&&!m.w.includes("量")&&!m.p?.length);
    for(const [active,pts,expected] of [[false,10,0],[true,undefined,30],[true,20,60],[true,0,0]]){
      probe(1006,0,(t,a,b)=>{
        eq(b.x.oCut||0,expected,"银狼开战削韧");
        eq(b.y.oCut||0,0,"韧性保护");
      },a=>{
        get().dg={oAtk:true,oCutPts:pts};
        a.effects.find(e=>e.type==="hitd"&&e.trigger==="start"&&/^秘技/.test(e.note)).off=!active;
        applyMon(get().units[3],m);
        get().units[4].tpr=true;
      });
    }
    // 真实推进，先打穿第一阶段，再在加速回合耗尽生命。
    setup(1407);
    get().units.splice(4,2);
    Object.assign(get().units[3],{phs:"1,1000000000",spd:1});
    get().dg={eHp:true};
    window.prepare=(U,on)=>{
      const u=dragon(U);
      on(u,U.find(z=>z.id==="a"),u.color);
      u.dist=0;
    };
    const battle=simulate();
    window.prepare=null;
    const flames=battle.actions.filter(r=>r.selfCost);
    eq(flames.slice(0,2).map(r=>r.selfCost.boom),[false,true],"换阶段后继续行动 "+JSON.stringify(flames.map(r=>[r.t,r.selfCost])));
    eq(battle.marks.filter(m=>m.label.includes("倒置的火炬")).length,1,"只触发一次");
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
