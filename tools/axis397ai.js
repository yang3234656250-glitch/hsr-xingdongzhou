// node tools/axis397ai.js index.html
const fs=require("node:fs"),assert=require("node:assert/strict"),{chromium}=require("playwright");
async function run(browser,path) {
 const page=await browser.newPage(),errors=[];
 page.on("pageerror",e=>errors.push(e.message));
 let html=fs.readFileSync(path,"utf8");
 function add(anchor,code){
   assert.equal(html.split(anchor).length,2,anchor);
   html=html.replace(anchor,()=>code+"\n"+anchor);
 }
 add("  syncInfoRows(S);   // 说明行","  window.axis={aiSeq397,simulate,applyMon,MON,get:()=>S,set:s=>S=s};");
 add("    return { actions, marks, END, punch","    window.ctx={byId,killEnemy,spdOf,eAtkOf,doBreak,hurtEnemy,bearer,attackable,configured397,settleDmg,actions,swRe};");
 add("    while (guard++ < 3000 && U.length)","    if(window.initCase) window.initCase({byId,doBreak,hurtEnemy});");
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
   function fight(enemies,end=125,silver=false){
     const ally={id:"a",name:"a",kind:"ally",spd:10,base:100,effects:[],autoUlt:false};
     const cards=enemies.map(([name,extra],i)=>{
       const z={id:"e"+i,kind:"enemy",effects:[]};
       applyMon(z,MON.m.findIndex(m=>m.n===name));
       return Object.assign(z,{spd:100,base:100,opening:0,atkWho:"rot",eatk:100,ehp:500},extra);
     });
     set({...structuredClone(init),spStart:1,spMax:5,cycles:1,c0:end,cn:100,dg:{...init.dg,eHp:true,eHit:false,noBrk:false},units:[ally,...cards],events:[]});
     if(silver) get().sw.uid="a";
     const r=simulate(),ctx=window.ctx;
     return {...ctx,...ctx.byId,r,acts:id=>r.actions.filter(v=>v.uid===id).map(v=>v.eskill)};
   }
   for (const [name,seqs] of Object.entries(window.axis.aiSeq397)) {
     const f=fight([[name]],5);
     for(const [id,q] of Object.entries(seqs)){
       const e=f.e0;e.ai397=id;
       eq(q.map((v,i)=>{e.turns=i+1;return f.configured397(e,e.seq)}),q,"配置循环 "+name+" "+id);
     }
   }
   eq(fight([["史瓦罗",{ai397:"101401018"}]],425).acts("e0"),[193,194,193,196].map(i=>MON.sk[i].n),"关卡覆盖重复招");
   eq(fight([["史瓦罗",{ai397:"101401018",seq:[194]}]],225).acts("e0"),["延烧光束","延烧光束"],"手填优先");
   eq(fight([["蚕食者之影（错误）",{shadow397:true}]],425).acts("e0"),[865,867,873,866].map(i=>MON.sk[i].n),"配置 A 按 AIFlag");
   eq(fight([["兵戈扰攘的常胜军",{phs:"500,500",seq:[274]}]]).acts("e0"),["本阶段无可用招式"],"无招时不穿透阶段");
   const ge="杰帕德（幻象）（与布洛妮娅）";
   for(const pct of [3,5]) {
     const z=fight([[ge,{steel397:String(pct)}],["布洛妮娅"]],218);
     eq(z.spdOf(z.e0),100+pct*2,"钢铁意志速度");
     eq(Math.round(z.eAtkOf(z.e0)),100+pct*2,"钢铁意志攻击");
     z.doBreak(z.e0,z.a,"物",60);
     eq(z.spdOf(z.e0),100,"击破解除");
     z.killEnemy(z.e1,z.a);
     eq(z.spdOf(z.e0),130,"同进同退");
   }
   for (const suffix of ["","（完整）"]) {
     const team=[["昔在、今在、永在的剧目"+suffix,{figure397:"e1",phs:suffix?"500,600,700":"500,600"}],["「同音共律的来日」"+suffix],["「身陷樊笼的往昔」"+suffix]];
     const z=fight(team,101);
     const {e0:b,e1:x,e2:y,a}=z;
     eq(z.attackable().map(v=>v.id),["e1","e2"],"本体不上场");
     eq(z.acts("e1").length,2,"指定司律双动");
     eq(z.acts("e2").length,1,"未指定不双动");
     z.hurtEnemy(x,170,a);
     eq([x.ehc,y.ehc,b.ehc],[330,330,330],"攻击共用生命");
     const d=x.dist;z.doBreak(x,a,"物",60);
     eq(x.dist-d,suffix?14500:20000,"司律额外延后");
     eq(z.spdOf(x),100,"司律解除");
     eq(z.spdOf(y),110,"唯一可接任司律");
     const pending=[];
     z.hurtEnemy(y,410,a,false,pending);z.hurtEnemy(x,900,a,false,pending);
     eq(pending.map(v=>v.id),["e0"],"共同等待一次转阶段");
     z.hurtEnemy(b,b.ehc+1e-6,a,true);
     eq([x.ehc,y.ehc,b.ehc],[600,600,600],"共享新阶段");
     eq(z.spdOf(y),110,"阶段二全体司律");
     eq(x.broken,false,"阶段二恢复韧性");
     if(suffix) z.hurtEnemy(y,700,a);
     z.hurtEnemy(x,850,a);
     eq(z.attackable().length,0,"共享生命归零退场");
     const solo=fight([[team[1][0]]],106);
     eq(solo.acts("e0").length,1,"单独傀儡不改");
     const sw=fight(team,1,true);
     const rec={uid:"a",act:"ebasic",ult:true,t:0,score:10,__dmg:{total:1500,mult:1,tw:[["e1",.5],["e2",.5]]}};
     sw.actions.push(rec);sw.settleDmg();
     eq(sw.swRe.length,1,"强普转阶段只续一次");
     eq(Math.round(rec.cut*1500),1000,"共用血条只消耗500伤害");
     eq([sw.e0.ehc,sw.e1.ehc,sw.e2.ehc],[600,600,600],"强普不连穿两管");
   }
   const sunday=fight([["「齐响诗班」神主日",{waitCharge:true}]],905);
   eq(sunday.e0.waitUntil?.source397,14,"太初有道计时");
   sunday.doBreak(sunday.e0,sunday.a,"物",60);
   eq(sunday.e0.restartSunday397,true,"弱点击破撤销原倒计时");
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
