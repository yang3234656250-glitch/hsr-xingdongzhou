// node tools/axis399ui.js index.html
const assert=require("node:assert/strict"),fs=require("node:fs"),{chromium}=require("playwright");
(async()=>{
 const html=fs.readFileSync(process.argv[2]||"index.html","utf8");
 const hook="  syncInfoRows(S);   // 说明行";assert.equal(html.split(hook).length,2);
 const browser=await chromium.launch();
 let checks=0;
 try{
  for(const width of [390,1440]){
   const page=await browser.newPage({viewport:{width,height:840}}),errors=[];
   page.on('pageerror',e=>errors.push(e.message));
   await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html.replace(hook,'  window.T399={get:()=>S,update,loadConfig,simulate,applyDb,applyMon,MON,renderEditor,getR:()=>R_REF,simOf,first399,explain399,search399,resetSearch399};\n'+hook)}):route.abort());
   await page.goto("http://localhost/");
   const result=await page.evaluate(async()=>{
    const {get,update,loadConfig,simulate,applyDb,applyMon,MON,renderEditor,getR,simOf,first399,explain399,search399,resetSearch399}=window.T399;
    const q=s=>document.querySelector(s), wait=()=>new Promise(r=>setTimeout(r,90));
    const a={kind:"ally",id:"a",effects:[],name:"a",color:"#986633",base:120,spd:120},x={kind:"enemy",id:"x",name:"x",effects:[],color:"#cf2222",base:100,spd:100};
    const s=get();s.units=[a,x];s.events=[];s.cycles=2;s.spStart=4;s.dg={...s.dg,eHp:true,strict399:true,seed399:42};
    applyDb(a,1002);applyMon(x,MON.m.findIndex(m=>m.n==="银鬃近卫"));
    Object.assign(a,{atk:3000,spd:120,act:"basic",autoUlt:false});
    Object.assign(x,{ehp:200000,spd:55,monWeak:"风",tough:300,phs:"500,200000"});
    renderEditor();update();await wait();
    q("#inspect399").open=true;await wait();
    const out=[];
    const ok=(v,n)=>{if(!v)throw Error(n);out.push(n)};
    const change=(e,v)=>{e.value=v;e.dispatchEvent(new Event("change",{bubbles:true}))};
    for(const k of ["行动值","增益覆盖","回能","阶段","伤害","优先级","削韧"]){
     change(q("#kind399"),k);ok(q("#rows399 tbody tr"),k);
    }
    change(q("#from399"),9000);ok(!q("#rows399 tbody tr"),"范围");
    q("#clear399").click();ok(q("#rows399 tbody tr"),"恢复");
    q("#cal399").open=true;await wait();ok(q("#cResult399").textContent.includes("225.0000"),"间隔候选");q("#cNext399").value=180;q("#cNext399").dispatchEvent(new Event("input",{bubbles:true}));ok(q("#cResult399").textContent.includes("实测倍率 0.80000"),"倍率校对");
    const save=structuredClone(get()),aa=simOf(save);const changed=structuredClone(save);changed.units[0].ownSpd=true;changed.units[0].spd=140;
    const bb=simOf(changed);ok(first399(aa.order399,bb.order399)?.cause==="行动值","方案对比"+JSON.stringify([aa.order399.slice(0,2),bb.order399.slice(0,2)]));
    ok(explain399(first399(aa.order399,bb.order399)).includes("首次差异"),"差异显示");
    const state=JSON.stringify(get());q("#search399").open=true;await wait();q("#cycles399").value=2;
    await search399();ok(q("#result399").textContent.includes("已试"),"搜索 "+q("#result399").textContent.slice(0,42));
    ok(state===JSON.stringify(get()),"仅预览");
    const pick=q("[data-pick399]");ok(pick,"有候选");pick.click();await wait();
    ok(Object.keys(get().units[0].actOv||{}).length>0,"应用");ok(!q("#undo399").hidden,"有撤销");
    q("#undo399").click();await wait();ok(JSON.stringify(get())===state,"恢复原方案");
    q("#minUlt399").value=99;await search399();ok(!q("[data-pick399]") && q("#result399").textContent.includes("未找到"),"不可达目标");
    const running=search399();q("#stop399").click();await running;ok(q("#result399").textContent.includes("停止"),"中止");
    q("#minUlt399").value=0;
    const m=q('#tl-svg [data-inspect399="a"]');
    if(m){q("#focus399").checked=true;m.dispatchEvent(new MouseEvent("click",{bubbles:true}));ok(q("#from399").value===m.dataset.time399 && q("#who399").value==="a","行动定位");}
    loadConfig(structuredClone(save),false);await wait();
    ok(get().dg.seed399===42 && get().dg.strict399,"重载");
    ok(getR().trace399.length>0,"明细更新");
    return out;
   });
   assert.deepEqual(errors,[]);checks+=result.length;await page.close();
  }
  console.log("TV399 手机与桌面诊断、搜索通过",checks,"项");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
