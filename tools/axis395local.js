// node tools/axis395local.js index.html
// 模拟浏览器空间不足，检查正文、时间戳、历史记录和失败后的恢复。
const assert=require("node:assert/strict"), fs=require("node:fs"), {chromium}=require("playwright");
(async()=>{
  const browser=await chromium.launch();
  try {
    const page=await browser.newPage(),errors=[];
    page.on("pageerror",e=>errors.push(e.message));
    const src=fs.readFileSync(process.argv[2]||"index.html","utf8");
    const hook="  syncInfoRows(S);   // 说明行";
    assert.equal(src.split(hook).length,2);
    const html=src.replace(hook,"  window.saving={STORE,TSKEY,HIST_KEY,save,get:()=>S,cloudMsg,edited:()=>localEdited};\n"+hook);
    await page.route("**/*",route=>route.request().isNavigationRequest()?route.fulfill({contentType:"text/html; charset=utf-8",body:html}):route.abort());
    await page.goto("http://localhost/");
    const results=await page.evaluate(()=>{
      const {STORE,TSKEY,HIST_KEY,save,get,cloudMsg,edited}=window.saving;
      const read=()=>[localStorage.getItem(STORE),localStorage.getItem(TSKEY)],status=()=>document.getElementById("local-warning").hidden;
      const ok=[!edited(),status()];
      const put=Storage.prototype.setItem;
      let fail;
      Storage.prototype.setItem=function(k,v){if(k===fail) throw new DOMException("quota","QuotaExceededError");return put.call(this,k,v)};
      get().cycles=4;save();
      for(const key of [STORE,TSKEY]){
        const before=read();
        fail=key;get().cycles++;save();
        cloudMsg("只存在本机");
        ok.push(!status(),JSON.stringify(read())===JSON.stringify(before),document.getElementById("cloud").textContent.includes("本机未保存"));
        fail=null;save();
        ok.push(status(),JSON.parse(read()[0]).cycles===get().cycles,+read()[1]>+before[1]);
      }
      fail=HIST_KEY;
      document.getElementById("hist-now").click();
      ok.push(document.getElementById("hist-msg").textContent.includes("失败"));
      fail=null;document.getElementById("hist-now").click();
      ok.push(JSON.parse(localStorage.getItem(HIST_KEY))[0].cfg===JSON.stringify(get()));
      return ok;
    });
    assert.deepEqual(errors,[]);
    assert.deepEqual(results,Array(16).fill(true));
    console.log("本机自动保存与历史记录通过",results.length,"项");
  } finally {await browser.close()}
})().catch(e=>{console.error(e);process.exitCode=1});
