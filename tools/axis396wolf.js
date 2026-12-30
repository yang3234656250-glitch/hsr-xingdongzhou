// node tools/axis396wolf.js index.html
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
 add('        if (ev.type === "bg") {','        if(ev.type==="testBreak"){doBreak(byId.x,byId.a,"物",60);continue;}');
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
   function fight(name,doubleAV396="",br=false) {
     const x={name:"x",id:"x",kind:"enemy",effects:[]};
     applyMon(x,MON.m.findIndex(m=>m.n===name));
     if(x.mon!==name)throw Error(name);
     Object.assign(x,{spd:100,base:100,opening:0,atkWho:"rot",doubleAV396});
     const a={id:"a",name:"a",kind:"ally",spd:1,base:100,effects:[],autoUlt:false};
     set({...structuredClone(init),cycles:2,c0:150,cn:100,dg:{...init.dg,eHp:false,eHit:false,noBrk:false},units:[a,x],events:br?[{target:"x",av:50,type:"testBreak"}]:[]});
     const r=simulate();
     return r.actions.filter(a=>a.uid==="x").map(a=>Math.round(a.t*100)/100);
   }
   for(const name of ["玄爪狼卒","蚀月狼卒"]) {
     eq(fight(name),[100,200],"留空 "+name);
     eq(fight(name,"0-120"),[100,100,200],"仅首回合 "+name);
     eq(fight(name,"0-100"),[100,200],"区间终点不生效 "+name);
     eq(fight(name,"0-115,170-240"),[100,100,200,200],"双区间 "+name);
     eq(fight(name,"0-240",true),[125,225],"击破解除 "+name);
     eq(fight(name,"120-30"),[100,200],"错误区间 "+name);
   }
   for(const name of ["「同音共律的来日」","「身陷樊笼的往昔」","「醉于盛会的此刻」","「醉于盛会的此刻」（完整）"]) {
     eq(fight(name),[100,200],"无司律 "+name);
     eq(fight(name,"0-250"),[90.91,90.91,181.82,181.82],"司律 +10% "+name);
     eq(fight(name,"50-150"),[95.45,95.45,190],"中途进入与结束 "+name);
   }
   eq(fight("末度","0-250"),[100,200],"同技能异名不套用");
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
