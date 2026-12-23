// node tools/axis362.js index.html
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
    .replace(call,"    if(window.prepare) window.prepare(U,summonOn); if(window.testCase) return window.testCase({setEvent:z=>{evTarget=z},TEAM0,doDBuf,fatalOf,hpNow,reSnap,batchFx,summonOn,summonOff,spdOf,endTurn,tickSt,hasSt,advanceTurn:u=>{turnSeq++;u.turns++},hurtEnemy,smnDo,dotDmgOf,settleDmg,actions,annRec,onAction,actE,getSP:()=>sp,byId,edbAll,dmgCalc,dmgEntry,resolve,apply,fx,dbAmt,dbSnap,negOf,fireEv,fireAll,dotHit,dotRecs,shOf,hpCur,endSt,marks,fuaEnergy,atkAct,doFua,teamFire});\n"+call);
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
    const groups={1101:4,1210:1,1217:1,1222:1,1307:1,1317:1,1502:1,1512:5,1513:2,8005:1,8006:1,8009:1,8010:1};
    for(const [id,n] of Object.entries(groups)){
      const a=setup(+id,6);
      const es=a.effects.filter(e=>e.type==="dbuf" && (e.skipBorn || (+id===1101 && ["ulta","ultc"].includes(e.bk))));
      eq(es.length,n,"计时条数 "+id);
      for(const e of es){
        eq(e.count,"own","持有者 "+id);
        const old={...e};delete old.count;delete old.skipBorn;
        const custom={...old,duration:9},other={...old,target:"self"};
        a.effects=[old,custom,other];get().tv=361;migrateTpl(get());migrateTpl(get());
        eq([old.count,old.skipBorn,old.off,custom.count,other.count],["own",e.skipBorn,e.off,undefined,undefined],"旧档 "+id+e.bk+JSON.stringify(e));
      }
    }
    const buff=(z,k)=>z.buffs.find(b=>b.key.startsWith("a:"+k+":d"));
    const turn=(t,z)=>{t.advanceTurn(z);t.endTurn(z)};
    probe(1101,0,(t,a,{b,c})=>{
      const ult=a.effects.filter(e=>["ulta","ultc"].includes(e.bk));
      eq(ult.length,2,"攻暴双增益");
      for(const e of ult)t.apply(e,a,a.color);
      eq(t.TEAM0.buffs.some(b=>b.key.includes(":ulta:")),false,"无共享倒计时");
      eq(t.dbSnap(b).filter(z=>z[0]==="atkP"&&z[2]===55).length,1,"只计一次");
      t.endTurn(b);turn(t,b);
      for(const k of ["ulta","ultc"]){
        eq([buff(a,k).left,!!buff(b,k),buff(c,k).left],[2,false,2],"快队友先结束");
      }
      turn(t,a);turn(t,a);
      eq([!!buff(a,"ulta"),buff(c,"ulta").left],[false,2],"慢队友独立");
      turn(t,c);
      for(const e of ult)t.apply(e,a,a.color);
      eq([buff(c,"ulta").left,c.buffs.filter(z=>z.key.includes(":ulta:")).length],[2,1],"刷新不叠加");
    });
    for(const [id,k,target,d] of [[1210,"th","x",3],[1217,"e6","b",2],[1307,"fd","x",3],[1317,"ky","x",2]]){
      probe(id,6,(t,a,u)=>{
        const z=u[target],e=a.effects.find(e=>e.bk===k && e.target==="evt" && e.skipBorn);
        z.buffs=[];t.setEvent(z);t.doDBuf(e,a,a.color,e.value);t.setEvent(null);
        t.endTurn(z);
        for(let i=0;i<5;i++)turn(t,a);
        eq(buff(z,k)?.left,d,"获得当回合不扣 "+id);
        for(let i=1;i<=d;i++){
          turn(t,z);eq(buff(z,k)?.left,i===d?undefined:d-i,"目标倒计时 "+id);
        }
      });
    }
    return checks;
  });
  assert.deepEqual(errors,[]);
  console.log(n,"checks passed");
}
(async()=>{const browser=await chromium.launch({args:["--no-sandbox"]});
  try {await run(browser, process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
