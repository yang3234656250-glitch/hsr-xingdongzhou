// node tools/axis398ui.js index.html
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
    choose("g",6);choose("f",0);choose("w",0);
    const out=[!q("#stg-wave-row").hidden,!q("#stg-hp-row").hidden];
    q('#stg-hp397').checked=q('#stg-wave397').checked=true;
    q('#stg-go').click();await wait();
    const enemy=()=>get().units.filter(u=>u.kind==="enemy")[0];
    const field=k=>q('[data-u="'+get().units.indexOf(enemy())+'"][data-f="'+k+'"]');
    const change=(k,v)=>{
      let el=field(k);
      if(!el)throw Error("没有控件 "+k);
      if(el.type==="checkbox")el.click();
      else {el.value=v;el.dispatchEvent(new Event(el.tagName==="SELECT"?"change":"input",{bubbles:true}));}
    };
    out.push(get().units.filter(u=>u.kind==="enemy").map(z=>z.wave397),enemy().ehp>0,!!enemy().mid398);
    out.push(field("pick398").closest("details").textContent.includes(String(enemy().mid398)));
    applyMon(enemy(),MON.m.findIndex(z=>z.n==="「齐响诗班」神主日"));renderEditor();update();
    out.push(!enemy().mid398,!enemy().ehp);
    change("pick398","3025015");await wait();
    out.push(field("pick398").closest("details").open,field("pick398").closest("details").textContent.includes("9 层韧性"));
    change("useLayers398");await wait();out.push(field("layers396").disabled,field("layers396").value);
    change("missing398");change("check398","65/30/50,100/0/10");change("layerShield398","1500");await wait();
    loadConfig(structuredClone(get()),false);await wait();
    out.push(enemy().pick398,enemy().check398,enemy().missing398,+enemy().layerShield398);
    change("useLayers398");out.push(+field("layers396").value);
    applyMon(enemy(),MON.m.findIndex(z=>z.n==="自动机兵•齿狼"));renderEditor();update();
    change("pick398","1013020");await wait();change("timing398");
    out.push(!!enemy().timing398,!enemy().layerShield398,field("pick398").closest("details").textContent.includes("× 1.25"));
    change("pick398","");out.push(!enemy().timing398,!field("check398"));
    choose("g",2);choose("h",0);choose("w",0);q("#stg-hp397").checked=true;
    q("#stg-go").click();await wait();
    out.push(!!enemy().ehp,!!enemy().mid398,!enemy().wave397);
    choose("f",1);choose("h",1);choose("w",0);
    out.push(!q("#stg-pf-row").hidden,q("#stg-pf-info").textContent.includes("冲突"));
    q("#stg-pf398").click();out.push(!q("#stg-wave-row").hidden);
    q("#stg-wave397").checked=true;q("#stg-go").click();await wait();
    const units=get().units.filter(u=>u.kind==="enemy");
    out.push(units.length,units.filter(u=>!u.pfReserve398).length,units.every(u=>u.ehp>0 && u.pfWave398 && u.wave397));
    const i=get().units.indexOf(units[5]);
    q('[data-slot="'+i+'"]').click();await wait();
    out.push(!!q('#unit-card-'+i+' [data-f="pick398"]'));
    loadConfig(structuredClone(get()),false);await wait();
    out.push(get().units.filter(u=>u.pfReserve398).length);
    choose("g",6);out.push(q("#stg-pf-row").hidden,!q("#stg-pf398").checked);
    return out;
  });
  assert.deepEqual(errors,[]);
  assert.deepEqual(values,[true,true,[1,1,2],true,true,true,true,true,true,true,true,"9","3025015","65/30/50,100/0/10",true,1500,1,true,true,true,true,true,true,true,true,true,true,true,111,15,true,true,96,true,true]);
  console.log("TV398 手机端关卡与配置通过",values.length,"项");
 }finally{await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
