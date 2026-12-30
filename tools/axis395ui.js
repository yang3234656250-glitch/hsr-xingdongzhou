// node tools/axis395ui.js index.html  （临时浏览器上下文，不访问外网）
const fs = require("node:fs"), assert = require("node:assert/strict");
const { chromium } = require("playwright");
(async()=>{
  const file = process.argv[2] || "index.html", source = fs.readFileSync(file, "utf8");
  const hook = "  syncInfoRows(S);   // 说明行";
  assert.equal(source.split(hook).length,2);
  const html = source.replace(hook,'  window.uiTest={applyDb,renderEditor,update,get:()=>S,loadConfig,example};\n'+hook);
  const browser = await chromium.launch();
  try {
    const page = await browser.newPage({viewport:{width:390,height:780}});
    const errors=[];
    page.on("pageerror", e=>errors.push(e.message));
    await page.route("**/*",route=>route.request().isNavigationRequest()
      ? route.fulfill({contentType:"text/html; charset=utf-8",body:html}) : route.abort());
    await page.goto("http://localhost/");
    page.setDefaultTimeout(5000);
    const results = await page.evaluate(async () => {
      const {applyDb,renderEditor,update,get,loadConfig,example} = window.uiTest;
      const result = {}, q=s=>document.querySelector(s), click=s=>q(s).click();
      click('#mtabs [data-mt="set"]');
      const u=get().units[0]; applyDb(u,1003);
      const arr=u.effects.filter(e=>e.note?.startsWith("行迹"));
      if(arr.length<3)throw new Error("姬子行迹数据不完整");
      for (const e of arr) e.off=false;
      arr.find(e=>e.note.includes("道标")).off=true;
      renderEditor(); update();
      click('[data-slot="0"]'); click('#unit-card-0 .tr-btn');
      result.mixed = q('#tr-effs [data-grp="trace"]').indeterminate;
      click('#tr-skills [data-ab="0"]');
      const old = arr.map(e=>!!e.off);
      result.ability = q("#tr-title").textContent === "星火";
      click('#tr-effs [data-grp="trace"]');
      await new Promise(resolve=>setTimeout(resolve,10));
      result.onlySelected = arr.every((e,i)=>!!e.off===(e.note.includes("星火")?!old[i]:old[i]));
      click("#tr-reset"); click('#tr-effs [data-grp="trace"]');
      await new Promise(resolve=>setTimeout(resolve,10));
      result.wholeGroup = arr.every(e=>!e.off);
      const sheet=q("#tr-modal .tr-sheet");
      sheet.scrollTop=sheet.scrollHeight;
      result.mobileOverflow=sheet.scrollTop>0;
      click('#tr-party [data-member="1"]');
      result.scrollReset=sheet.scrollTop===0;
      result.sameTeam=get().units[0]===u;
      q("#tr-party button").focus();
      return result;
    });
    await page.keyboard.press("Shift+Tab");
    results.focusBack=await page.evaluate(()=>!!document.activeElement.closest("#tr-modal"));
    await page.keyboard.press("Tab");
    results.focusForward=await page.evaluate(()=>document.activeElement===document.querySelector("#tr-party button"));
    await page.keyboard.press("Escape");
    results.escape=await page.evaluate(()=>document.querySelector("#tr-modal").hidden && document.activeElement.matches("#unit-card-0 .tr-btn"));
    await page.setViewportSize({width:1366,height:850});
    results.replace=await page.evaluate(()=>{
      document.querySelector("#unit-card-0 .tr-btn").click();
      window.uiTest.loadConfig(window.uiTest.example());
      return document.querySelector("#tr-modal").hidden && !document.body.classList.contains("tr-lock");
    });
    assert.deepEqual(errors,[]);
    const failed=Object.keys(results).filter(k=>!results[k]);
    console.log("axis395ui",Object.keys(results).length-failed.length,"passed", failed);
    assert.deepEqual(failed,[]);
  } finally { await browser.close(); }
})().catch(err=>{console.error(err);process.exitCode=1;});
