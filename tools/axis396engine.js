// node tools/axis396engine.js index.html
const fs=require("node:fs"),assert=require("node:assert/strict"),{chromium}=require("playwright");
async function run(browser,path) {
  const page=await browser.newPage(),errors=[];
  page.on("pageerror",e=>errors.push(e.message));
  let html=fs.readFileSync(path,"utf8");
  function inject(anchor,code){
    assert.equal(html.split(anchor).length,2,anchor);
    html=html.replace(anchor,()=>code+"\n"+anchor);
  }
  inject("  syncInfoRows(S);   // 说明行","  window.axis={simulate,applyMon,MON,get:()=>S,set:s=>S=s};");
  inject("    while (guard++ < 3000 && U.length)","    window.boot?.({byId,monOf,aiPick,eAtkOf,endBar,arm:typeof armBuff396==='function'?armBuff396:()=>{}});");
  inject("    return { actions, marks, END, punch","    window.final={byId,monOf,eAtkOf};");
  inject("          const skIdx = skI;","          rec.testK=skI;rec.testAtk=eAtkOf(actor);");
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const result=await page.evaluate(()=>{
    const {get,set,MON,applyMon,simulate}=window.axis,init=structuredClone(get());
    let checks=0;
    const failures=[];
    function eq(actual,expected,name) {
      checks++;
      if(JSON.stringify(actual)!==JSON.stringify(expected)) failures.push({name,actual,expected});
    }
    const names=["反物质引擎（末日兽）","灾虐的右手（末日兽）","黎明的左手（末日兽）","灾虐的右手"];
    function battle(k,fn=()=>{},cycles=1){
      const enemies=names.map((name,i)=>{
        const id=["e","r","l","o"][i],z={kind:"enemy",id,effects:[]};
        applyMon(z,MON.m.findIndex(m=>m.n===name));
        return Object.assign(z,{phs:"100000,100000",spd:1,base:100,eatk:1000,atkWho:"rot"});
      });
      Object.assign(enemies[0],{seq:[k],spd:100,phs:""});
      const a={kind:"ally",id:"a",name:"a",effects:[],base:1,spd:1,hp:100000,autoUlt:false};
      set({...structuredClone(init),cycles,c0:150,cn:100,dg:{...init.dg,eHp:true,noBrk:false,eHit:true},units:[a,...enemies],events:[]});
      window.boot=fn;
      try{return simulate()}finally{delete window.boot}
    }
    for (const [k,pair] of [[1487,"r"],[1488,"l"],[1489,"rl"]]) {
      battle(k,({byId})=>{
        for(const id of ["r","l","o"])Object.assign(byId[id],{broken:true,tcur:0,cmz:"a",yh:34});
      });
      const {byId,eAtkOf}=window.final;
      for(const id of ["r","l","o"]){
        const z=byId[id];
        eq([eAtkOf(z),z.broken,z.tcur,z.cmz,z.yh],pair.includes(id)?[1600,false,120,null,0]:[1000,true,0,"a",34],k+" "+id);
      }
    }
    battle(1487,({byId})=>{byId.r.tcur=30});
    eq(window.final.byId.r.tcur,30,"未击破不凭空补韧性");
    for(const phase of [0,1]){
      const r=battle(1489,({byId,arm})=>{
        const {r,l,e}=byId;
        e.spd=1;
        for(const z of [r,l]) {z.ph=phase; z.spd=100;}
        arm(e,1489); arm(e,1489);
      },3);
      for(const [id,key] of [["r",1481],["l",1484]]){
        const base=key+phase;
        eq(r.actions.filter(x=>x.uid===id).map(x=>[x.testK,x.testAtk]),[[base+1,1600],[base+1,1600],[base,1000]],"两回合刷新 "+phase+id);
      }
    }
    battle(1487,({byId})=>{byId.r.gone=true;});
    eq(window.final.eAtkOf(window.final.byId.r),1000,"离场不增幅");
    battle(1487,({byId})=>{byId.o.mon=names[1];});
    eq(window.final.eAtkOf(window.final.byId.r),1000,"多个同名不猜归属");
    const alt=battle(1487,({byId,arm})=>{
      byId.r.spd=100;byId.r.seq=[1481];arm(byId.e,1487);
    });
    eq(alt.actions.find(x=>x.uid==="r")?.testK,1481,"手填出招不覆盖");
    for(const [seq,expected] of [["","物火"],["火冰,物风","火冰"],["123","物火"]]){
      battle(1487,({byId})=>{Object.assign(byId.e,{engineWeak396:seq,broken:true,tcur:0})});
      eq(window.final.monOf(window.final.byId.e).w,expected,"击破恢复弱点 "+seq);
      eq(MON.m.find(x=>x.n===names[0]).w,"物火","不改模板");
    }
    return {checks,failures};
  });
  assert.deepEqual(errors,[]);
  console.log(JSON.stringify(result));
  assert.equal(result.failures.length,0);
}
(async()=>{
  const browser=await chromium.launch({executablePath:process.env.CHROMIUM_PATH||undefined});
  try {await run(browser,process.argv[2]||"index.html")}finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
