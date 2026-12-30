// node tools/axis396ui.js index.html
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const hook="  syncInfoRows(S);   // 说明行", source=fs.readFileSync(process.argv[2]||"index.html","utf8");
 assert.equal(source.split(hook).length,2);
 const html=source.replace(hook,'  window.T396={applyMon,MON,renderEditor,update,get:()=>S,loadConfig};\n'+hook);
 const browser=await chromium.launch();
 try {
  const page=await browser.newPage({viewport:{width:390,height:780}}),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const values=await page.evaluate(async()=>{
    const {applyMon,MON,renderEditor,update,get,loadConfig}=window.T396;
    const q=s=>document.querySelector(s), wait=()=>new Promise(r=>setTimeout(r,80));
    q('#mtabs [data-mt="set"]').click();
    const u={kind:"enemy",id:"enemy396",effects:[],base:100,spd:100};
    const i=get().units.push(u)-1;
    applyMon(u,MON.m.findIndex(m=>m.n==="勾魂摄魄的支配者"));
    renderEditor(); update();
    const f=k=>q('[data-u="'+i+'"][data-f="'+k+'"]');
    for(const [k,v] of [['layers396','3'],['res396','冰40 雷20'],['monWeak','冰冰风']]){
      const e=f(k);e.value=v;e.dispatchEvent(new Event('input',{bubbles:true}));
    }
    f('shock396').click();
    const shock=!!q('[data-f^="shock396_"]');
    q('#dmg-set').open=true;q('.rules396').open=true;
    q('[data-dg="fixedEnergy"]').click();await wait();
    const pop=q('.dmg-pop'),r=pop.getBoundingClientRect();
    const fits=r.left>=0 && r.right<=innerWidth+1 && r.top>=0 && r.bottom<=innerHeight+1;
    pop.scrollTop=pop.scrollHeight;
    const scroll=pop.scrollTop>0 || pop.scrollHeight<=pop.clientHeight;
    const cfg=structuredClone(get());loadConfig(cfg,false);
    const z=get().units.find(y=>y.id==="enemy396");
    const out=[shock,z.layers396,z.res396,z.monWeak,get().dg.fixedEnergy,fits,scroll];
    applyMon(z,0);out.push(!z.shock396&&!z.layers396&&!z.res396&&!z.monWeak);
    return out;
  });
  assert.deepEqual(errors,[]);
  assert.deepEqual(values,[true,3,"冰40 雷20","冰风",true,true,true,true]);
  console.log("移动界面及重载通过",values.length,"项");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
