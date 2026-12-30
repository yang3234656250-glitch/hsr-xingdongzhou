// node tools/axis396bonus.js index.html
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
 add("    while (guard++ < 3000 && U.length)","    if(window.testCase) return window.testCase({byId,doBreak,points:()=>sp});");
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
   function fight(k,extra={},spStart=1,c0=150){
     const x={name:"x",id:"x",kind:"enemy",effects:[]};
     applyMon(x,MON.m.findIndex(m=>m.k?.includes(k)||m.p?.includes(k)));
     Object.assign(x,{seq:[k],spd:100,base:100,opening:0,atkWho:"rot",...extra});
     const allies=["a","b","c","d"].map(id=>({id,name:id,kind:"ally",spd:50,base:100,effects:[],autoUlt:false}));
     set({...structuredClone(init),spStart,spMax:5,cycles:1,c0,cn:100,dg:{...init.dg,eHp:false,eHit:false,noBrk:false},units:[...allies,x],events:[]});
     return simulate();
   }
   for(const [k,n] of [[329,3],[330,2],[332,8],[1227,3],[1228,2],[1230,8],[1388,3],[1389,2],[1391,8],[384,0],[385,0],[387,0]]) {
     const r=fight(k);
     eq(r.punch.filter(p=>p.t===100 && p.d).map(p=>p.d),n?[n]:[],"笑点 "+k);
   }
   for(const k of [490,495]){
     const r=fight(k);
     eq(r.actions.map(a=>[a.uid,a.t]),[["x",100],["a",100]],"赞达尔 "+k);
   }
   const r=fight(1152),m=MON.m.find(m=>m.p?.includes(1152));
   eq(m.k.includes(1152)&&!m.q.includes(1152),true,"仅手动频道");
   eq(r.actions.filter(x=>x.uid!=="x").length,0,"不能多拉");
   eq(fight(1152,{},1,170).actions.filter(x=>x.uid!=="x").map(a=>a.t),[160,160,160,160],"四名队友均提前20%");
   const pair=fight(495,{targetCount396:true});
   if(pair.marks.filter(m=>m.label==="行动提前至 0").length===2)
     eq(pair.actions.map(x=>[x.uid,x.t]),[["x",100],["a",100],["b",100]],"双目标拉条");
   for(const k of [122,412,522]){
     window.testCase=t=>{
       const {x,a}=t.byId,before=x.dist;
       t.doBreak(x,a,"物",60);
       return [t.points(),x.dist-before];
     };
     eq(fight(k,{breakSp396:"2",breakDelay396:"150"}),[3,17500],"按手填恢复 "+k);
     eq(fight(k,{breakSp396:"2"},4),[5,2500],"回点上限 "+k);
     eq(fight(k),[1,2500],"空白保留 "+k);
     delete window.testCase;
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
