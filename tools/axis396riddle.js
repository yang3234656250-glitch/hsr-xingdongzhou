// node tools/axis396riddle.js index.html
const fs=require("node:fs"), assert=require("node:assert/strict"), {chromium}=require("playwright");
(async()=>{
 const h=fs.readFileSync(process.argv[2]||"index.html","utf8");
 const hook="  syncInfoRows(S);   // 说明行",loop="    while (guard++ < 3000 && U.length)";
 const html=h.replace(hook,'  window.T={get:()=>S,simulate,applyMon,MON};\n'+hook).replace(loop,'    if(window.probe)return window.probe({ENo,byId,atkAct,settleDmg,killEnemy});\n'+loop);
 const b=await chromium.launch();
 try {
  const p=await b.newPage();
  await p.route("**/*",r=>r.request().isNavigationRequest()?r.fulfill({contentType:"text/html; charset=utf-8",body:html}):r.abort());
  await p.goto("http://localhost/");
  const n=await p.evaluate(()=>{
    const {get,simulate,applyMon,MON}=window.T,s=get();
    let n=0;
    const eq=(x,y)=>{if(JSON.stringify(x)!==JSON.stringify(y))throw Error(JSON.stringify([x,y]));n++};
    s.events=[];s.dg={...s.dg,eHp:true,mt:2};
    s.units=[{id:"a",kind:"ally",name:"A",base:100,spd:100,maxE:100,startE:0,autoUlt:false,effects:[]}];
    for (const [i,name] of ["前一","「贼灵」巴特鲁斯（狮震八方）","前二","流星铁鹰（狮震八方）","「贼灵」巴特鲁斯"].entries()){
      const z={id:"z"+i,kind:"enemy",name,effects:[],base:100,spd:100,ehp:10000};
      if(i!==0&&i!==2)applyMon(z,MON.m.findIndex(m=>m.n===name));
      s.units.push(z);
    }
    window.probe=t=>{
      const {z1:m,a,z4:v}=t.byId,ens=t.ENo();
      eq(ens.map(x=>x.id),["z0","z2","z4","z1","z3"]);eq(ens.na,1);
      m.riddle396="战终";m.riddleHalf=true;v.riddle396="普战终";a.e=0;
      t.atkAct(a,false,"basic");t.settleDmg();eq(v.ehc,6500);eq(m.ehc,10000);
      t.atkAct(a,false,"skill");t.settleDmg();eq(m.ehc,5000);eq(v.ehc,3000);
      t.atkAct(a,false,"skill");t.settleDmg();eq(m.ehc,5000);
      v.riddle396="";
      t.atkAct(a,false,"ult");t.settleDmg();eq(m.gone,true);eq(v.ehc,3000);eq(a.e,30);
      t.killEnemy(m,a);eq(a.e,30);
    };
    simulate();return n;
  });
  assert(n>=11);console.log("axis396riddle",n,"passed");
 }finally{await b.close()}
})().catch(e=>{console.error(e.message.slice(0,600));process.exitCode=1;});
