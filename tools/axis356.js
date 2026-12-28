// node tools/axis356.js index.html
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
    .replace(call,"    if(window.testCase) return window.testCase({endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html",body:html}):route.abort());
  await page.goto("http://localhost/");
  const n=await page.evaluate(()=>{
    const {get,set,simulate,applyDb,applyEquip,migrateTpl}=window.axis,init=structuredClone(get());
    let checks=0;
    const eq=(actual,expected,name)=>{
      if(JSON.stringify(actual)!==JSON.stringify(expected)) throw Error(name+" "+JSON.stringify(actual)+" != "+JSON.stringify(expected));
      checks++;
    };
    const {MON,applyMon}=window.axis;
    const dice="「所有或一无所有」",prize=dice+"（诡弈砂金·败罚）",pony="月夜天马（狮震八方）",lion="狮震八方•皎阳似火的飞翼兽",echo="旧梦的回声",boss="万籁齐响的指挥家";
    function setup(names,mt=1){
      const a={kind:"ally",id:"a",name:"a",effects:[],base:100,spd:100};
      const enemies=names.map((name,i)=>{
        const z={kind:"enemy",id:"e"+i,name,effects:[],base:100,spd:100,ehp:10000};
        if(name)applyMon(z,MON.m.findIndex(m=>m.n===name));
        if(name && z.mon!==name)throw Error(name);
        return z;
      });
      set({...structuredClone(init),cycles:3,dg:{...init.dg,eHp:true,mt},units:[a,...enemies],events:[]});
      applyDb(a,1003);Object.assign(a,{act:"basic",atk:1200,autoUlt:false});
      return enemies;
    }
    function probe(names,fn,prep) {
      const enemies=setup(names);
      if(prep) prep(enemies);
      window.testCase=t=>fn(t,...enemies.map(z=>t.byId[z.id]));
      try {simulate()}finally{window.testCase=null}
    }
    probe([dice,prize],({hurtEnemy,marks,dotDmgOf},x,y)=>{
      hurtEnemy(x,20000,null);hurtEnemy(y,20000,null);hurtEnemy(y,100,null);
      eq([x.ehc,y.ehc,!!x.gone,!!y.gone],[10000,1,false,false],"骰子免伤与保底");
      eq(marks.filter(m=>m.label==="时来").length,1,"时来");
      eq(dotDmgOf({en:x.id,mult:1},get().units[0]),null,"免伤持续伤害");
    });
    for(const [pet,owner] of [[pony,lion],[echo,boss],[echo,"「齐响诗班」神主日"]]){
      probe([pet,owner],({hurtEnemy},z,o)=>{
        hurtEnemy(z,500,null);eq([z.ehc,o.ehc],[10000,9500],"承伤");
        o.gone=true;hurtEnemy(z,500,null);eq(z.ehc,9500,"首领已离场");
      });
    }
    probe([dice,"",""],({edbAll,dmgCalc,settleDmg,actions},x,y,z)=>{
      const a=get().units[0], eAll=edbAll(), rec={uid:a.id,act:"basic",t:0,db:[],edb:[],eAll};
      const calc=tg=>dmgCalc(a,{v:1,key:"b",adj:0,rnd:0,tg,stat:"atk"},rec);
      eq(calc(1).total,0,"单攻");
      const aoe=calc(3);
      eq(aoe.targets,2,"群攻目标");
      eq(aoe.tw.map(r=>r[0]),[y.id,z.id],"免伤分配");
      eq(Math.round(aoe.tw.reduce((p,r)=>p+r[1],0)*100),100,"伤害占比");
      actions.push({...rec,__dmg:aoe});settleDmg();
      eq(Math.round(30000-x.ehc-y.ehc-z.ehc),Math.round(aoe.total),"显示与扣血一致");
    });
    for(const [parent,pet] of [["自动机兵•灰熊","自动机兵•蜘蛛（灰熊）"],...["肃风","缃叶","繁花","嘉实"].map(k=>["弗有垂暮的不老仙",k+"之杪（不老仙）"])]){
      probe([parent,pet],({smnDo},o,z)=>{
        if(parent==="弗有垂暮的不老仙" && MON.m.find(m=>m.n===parent).smP){
          eq([!!z.gone,!!z.smwW],[false,false],"被动召唤开局在场 "+pet);
          // tv 366 起不会自动待召。另设离场状态，独立验证召唤映射。
          z.gone=z.smwW=true;
        }else eq(!!z.gone,true,"等召唤");
        const idx=Object.keys(MON.m.find(m=>m.n===parent).smn).find(i=>MON.sk[i].d.includes(pet.split("（")[0]));
        smnDo(o,+idx,MON.sk[idx]);eq(!!z.gone,false,"召唤 "+pet);
      },es=>es[1].smw=true);
    }
    for(const m of MON.m.slice(530,542)){
      setup([m.n]);
      const r=simulate();eq(!!(r.stats.loop||r.stats.cap),false,m.n);
    }
    for(const name of ["被囚禁的秘所思（承露天人）","被操弄的逻各斯（承露天人）"]){
      probe([name],({hurtEnemy,byId},z)=>{hurtEnemy(z,20000,byId.a);eq([!!z.zcS,!!z.gone],[true,false],"重创")});
    }
    const [o,z]=setup([boss,echo]);o.spd=150;z.spd=50;z.broken=true;
    eq(simulate().marks.some(m=>m.uid===z.id&&m.label==="韧性恢复"&&m.from===boss),true,"回声韧性");
    for(const [id,bk,state,turns] of [[1202,"rx","赐福",3],[1306,"mys","梦游鱼",2]]){
      const [x]=setup([""]);
      const [a]=get().units;
      const b={id:"b",kind:"ally",spd:150,base:100,name:"b",effects:[],hp:3000};
      get().units.push(b);
      applyDb(a,id);a.skTargets=["b"];a.autoUlt=false;
      const e=a.effects.find(e=>e.bk===bk),st=a.effects.find(e=>e.stKey===state);
      eq(e.count,"own","新计时");
      delete e.count;st.stTick="src";st.note=st.note.replace("按持有者的回合","按停云的回合");
      const custom={...e,id:"custom",duration:9};a.effects.push(custom);
      get().tv=355;migrateTpl(get());migrateTpl(get());
      eq([e.count,st.stTick,custom.count],["own",undefined,undefined],"旧档和自定义");
      window.testCase=({byId,endTurn,tickSt,apply,hasSt,advanceTurn})=>{
        const src=byId.a,t=byId.b;
        for(const z of [e,st]) apply(z,src,src.color);
        const live=()=>[hasSt(t,state),t.buffs.some(x=>x.key.startsWith("a:"+bk+":"))];
        for(let i=0;i<5;i++){advanceTurn(src);endTurn(src);tickSt(src,"end")}
        eq(live(),[true,true],"施放者不扣次数");
        for(let i=1;i<=turns;i++){
          advanceTurn(t);endTurn(t);tickSt(t,"end");
          eq(live(),[i<turns,i<turns],"状态和数值同步");
        }
      };
      simulate();window.testCase=null;
    }
    for(const eid of [0,6]){
      setup([""]);
      const s=get(),u=s.units[0];
      applyDb(u,1015);u.eid=eid;applyEquip(u);
      Object.assign(u,{act:"skill",autoUlt:false,spd:150});
      s.spStart=7;s.spMax=9;s.dg.eHp=false;
      const r=simulate(), rows=r.actions.filter(a=>a.uid==="a");
      const chain=rows.filter(a=>a.t===rows[0].t), first=rows.filter(a=>!a.extra);
      eq(chain.slice(0,3).map(a=>a.linkBonus||0),eid?[0,108,216]:[0,100,200],"回路连接前3次");
      eq(first.length>=2&&first.every(a=>!a.linkBonus),true,"正常行动清层");
      if(eid)eq(chain[3]?.linkBonus,324,"六魂第4次");
      for(const a of chain)eq(a.db.filter(x=>x[0]==="dmg"&&x[1]==="s").reduce((v,x)=>v+x[2],0),a.linkBonus||0,"战技快照");
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
