// node tools/axis397params.js index.html
const fs=require("node:fs"),assert=require("node:assert/strict"),{chromium}=require("playwright");
async function run(browser,path) {
 const page=await browser.newPage(),errors=[];
 page.on("pageerror",e=>errors.push(e.message));
 let html=fs.readFileSync(path,"utf8");
 function add(anchor,code){
   assert.equal(html.split(anchor).length,2,anchor);
   html=html.replace(anchor,()=>code+"\n"+anchor);
 }
 add("  syncInfoRows(S);   // 说明行","  window.axis={simulate,applyMon,MON,get:()=>S,set:s=>S=s};");
 add("    return { actions, marks, END, punch","    window.ctx={byId,killEnemy,spdOf,eAtkOf,eDmgM,sp,dist:a=>a.dist};");
 add("    while (guard++ < 3000 && U.length)","    if(window.initCase) window.initCase({byId,doBreak,points:()=>sp,edbSnap,getEnergy:eCfg});");
 await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
 await page.goto("http://localhost/");
 const result=await page.evaluate(()=>{
   const {get,set,MON,applyMon,simulate}=window.axis,init=structuredClone(get());
   let checks=0;
   const failures=[];
   function eq(actual,expected,name){
     checks++;
     if(JSON.stringify(actual)!==JSON.stringify(expected)) failures.push({name,actual,expected});
   }
   function fight(k,extra={},c0=132,p=0,n=null) {
     const x={name:"x",id:"x",kind:"enemy",effects:[]};
     applyMon(x,MON.m.findIndex(m=>n?m.n===n:m.k?.includes(k)||m.p?.includes(k)));
     Object.assign(x,{seq:[k],spd:100,base:100,opening:0,atkWho:"rot",eatk:100,...extra});
     const allies=["a","b","c","d"].map((id,i)=>({id,name:id,kind:"ally",spd:33,base:100,hp:10000,def:i?800:0,effects:[],autoUlt:false}));
     const y={id:"y",name:"y",kind:"enemy",spd:40,base:100,eatk:100,effects:[]};
     set({...structuredClone(init),spStart:extra.spStart397??5,spMax:5,cycles:1,c0,cn:100,aha:{...init.aha,startPunch:p},dg:{...init.dg,eHp:false,eHit:true,noBrk:false},units:[...allies,x,y],events:[]});
     const r=simulate(),ctx=window.ctx;
     return {...ctx,...ctx.byId,r};
   }
   for (const [k,v] of [[963,130],[370,120],[489,130],[367,100]]) {
     const {eAtkOf,eDmgM,y}=fight(k,{assist396:"y"});
     eq(y.turns,1,"援助立即行动 "+k);
     eq(Math.round(eAtkOf(y)*eDmgM(y)),v,"增益 "+k);
     y.turns=2; if(k===963) eq(eAtkOf(y),130,"鼓舞第2回合");
     y.turns=3; if(k!==489) eq(eAtkOf(y)*eDmgM(y),100,"增益到期 "+k);
   }
   for(const [k,n,e,v] of [[344,null,"",6000],[344,null,"0",8000],[558,null,"n4",-1],[558,null,"2",4000],[558,"颁赐者，千军首，天谴之矛（完整）","n4",500]]) {
     const {a,b}=fight(k,{enhance397:e},132,0,n);
     eq([Math.round(a.hc),Math.round(b.hc)],[Math.max(0,v),Math.max(0,v)],"每人上限无视防御 "+k+" "+e);
   }
   for (const n of [0,1,3,5]) {
     const {x,a,killEnemy,r}=fight(1267,{},132,n);
     eq(x.stolen397||0,Math.min(n,3),"夺取 "+n);
     eq(Math.round(a.hc),10000-120-Math.max(0,3-n)*1000,"缺口失血 "+n);
     killEnemy(x,null);
     eq(r.punch.at(-1)?.v||0,n+Math.min(n,3),"双倍返还 "+n);
   }
   for (const [name,d,c] of [["乐变化天人",30,1],["乐变化天人•始",25,1],["乐变化天人•终",30,1],["乐变化天人（错误）",40,2],["乐变化天人•始（错误）",30,2],["乐变化天人•终（错误）",25,2]]) {
     const {sp,a,b}=fight(619,{elationDelay397:true,elation397_a:true,elation397_c:true},130,0,name);
     eq(sp,5-2*c,"按持有人扣点 "+name);
     eq(Math.round(a.dist-b.dist),d*100,"仅持有人推条 "+name);
     eq(fight(619,{elation397_a:true},230,0,name).sp,5-c,"极乐消耗一次 "+name);
   }
   for(const d of [0,30,50]){
     const {a,b}=fight(194,{svarog397:String(d)},132,0,"史瓦罗");
     eq(Math.round(a.dist-b.dist),d*100,"延烧光束 "+d);
   }
   for(const [k,i,j] of [[390,388,391],[1294,1293,1295]]) {
     const {x,spdOf}=fight(k,{seq:[k,i,i,j]});
     eq(spdOf(x),150,"罪血眈视 "+k);
     const z=fight(k,{seq:[k,i,i,j]},249);
     eq(z.x.turns,4,"三次攻击 "+k);
     eq(z.spdOf(z.x),100,"罪血锯刑解除 "+k);
     eq([z.b.hc??10000,z.c.hc??10000,z.d.hc??10000],[10000,10000,10000],"持续锁定 "+k);
   }
   for(const [k,v] of [[838,180],[1343,145]]) {
     const z=fight(k,{ph:2},108);
     eq(z.spdOf(z.x),v,"第三阶段作战加速 "+k);
     const w=fight(k,{ph:1},108);
     eq(w.spdOf(w.x),100,"第二阶段不叠加 "+k);
   }
   for(const k of [122,412,522]) for(const manual of [true,false]){
     window.initCase=({byId,doBreak,points,edbSnap,getEnergy})=>{
       const {x,a}=byId,before=x.dist;
       a.e=0;
       doBreak(x,a,"物",60);
       eq(points(),manual?1:4,"破竹回点 "+k);
       eq(x.dist-before,manual?2500:17500,"破竹延后 "+k);
       eq(a.e,Math.min(120,getEnergy(a).capE),"破竹回能 "+k);
       eq(edbSnap(x).some(z=>z[0]==="vuln" && z[2]===100),true,"破竹易伤 "+k);
     };
     fight(k,{breakAuto397:true,spStart397:1,...(manual?{breakSp396:"0",breakDelay396:"0"}:{})},55);
   }
   window.initCase=({byId,doBreak})=>{
     const {x,a}=byId,before=a.dist;
     doBreak(x,a,"物",60);
     eq(before-a.dist,2000,"弱点击破时插入下课铃");
   };
   const clock=fight(1152,{seq:[1151,1153],clockBreak397:true},240);
   eq(clock.r.actions.filter(r=>r.uid==="x").map(r=>r.eskill),["下课铃响，赶紧散场！","更换蕉程"],"课间频道顺序");
   delete window.initCase;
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
