// node tools/axis397ui.js index.html
const fs=require('node:fs'),assert=require('node:assert/strict'),{chromium}=require('playwright');
(async()=>{
 const hook="  syncInfoRows(S);   // 说明行", source=fs.readFileSync(process.argv[2]||"index.html","utf8");
 assert.equal(source.split(hook).length,2);
 const html=source.replace(hook,'  window.T397={applyMon,MON,renderEditor,update,get:()=>S,loadConfig};\n'+hook);
 const browser=await chromium.launch();
 try {
  const page=await browser.newPage({viewport:{width:390,height:780}}),errors=[];
  page.on('pageerror',e=>errors.push(e.message));
  await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
  await page.goto("http://localhost/");
  const values=await page.evaluate(async()=>{
    const {applyMon,MON,renderEditor,update,get,loadConfig}=window.T397;
    const q=s=>document.querySelector(s),wait=()=>new Promise(r=>setTimeout(r,65));
    q('#mtabs [data-mt="set"]').click();
    q('#stg-open').click();
    const choose=(k,v)=>{const a=q('#stg-'+k);a.value=String(v);a.dispatchEvent(new Event('change',{bubbles:true}));};
    choose('g',0);choose('f',11);choose('h',0);choose('w',0);
    const out=[!q('#stg-hp-row').hidden,!q('#stg-wave-row').hidden];
    q('#stg-hp397').checked=q('#stg-wave397').checked=true;
    q('#stg-go').click();await wait();
    let enemies=get().units.filter(u=>u.kind==='enemy');
    out.push(enemies.map(z=>z.wave397),enemies.at(-1)?.ehp,!!get().dg.eHp);
    const last=get().units.indexOf(enemies.at(-1));
    const input=q('#ph-'+enemies.at(-1).id),tip=()=>q('[data-phase397="'+last+'"]')?.textContent||'';
    out.push(tip().includes("当前只有一阶段"));
    input.value='200,300,400';input.dispatchEvent(new Event('input',{bubbles:true}));
    out.push(tip().includes("当前 3 阶段"));
    loadConfig(structuredClone(get()),false);
    out.push(get().units.filter(u=>u.kind==="enemy").map(z=>z.wave397));
    choose('g',2);out.push(q('#stg-wave-row').hidden,q('#stg-hp-row').hidden);
    choose('g',4);choose('h',1);choose('f',3);q('#stg-hp397').checked=true;
    q('#stg-go').click();await wait();
    enemies=get().units.filter(u=>u.kind==='enemy');
    out.push(enemies.length,enemies[0]?.ehp,!!enemies[0]?.wave397);
    return out;
  });
  assert.deepEqual(errors,[]);
  assert.deepEqual(values,[true,true,[1,1,2],19832163,true,true,true,[1,1,2],true,false,1,29696933,false]);
  console.log("关卡与波次界面通过",values.length,"项");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
