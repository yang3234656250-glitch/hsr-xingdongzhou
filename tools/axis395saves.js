// node tools/axis395saves.js index.html
// 直接执行页面里的迁移、载入、方案按钮和云端合并函数，内存模拟存储配额，无网络。
const fs = require("node:fs"), vm = require("node:vm"), assert = require("node:assert/strict");
const src = fs.readFileSync(process.argv[2] || "index.html", "utf8").replaceAll("\r\n","\n");
function section(start, end) {
  const i = src.indexOf(start), j = src.indexOf(end, i + start.length);
  assert.ok(i >= 0 && j > i, start);
  return src.slice(i, j);
}
const body = [
  section("  function migrateX(s)", "\n  // 角色 / 光锥"),
  section("  function loadConfig(d, keepPanels)", '  $("io-load").onclick'),
  section("  const SAVED_KEY =", "  // the artifact viewer"),
  section("    const mergeSchemes = snap =>", "    try { col.onSnapshot"),
  "schemeSync = name => pushes.push(name); Object.assign(api, {loadConfig, get:()=>S, readSaved, readMeta, mergeSchemes, META_KEY, SAVED_KEY});"
].join("\n");
let n = 0, failed = 0;
function run(name, check) {
  const data = new Map(), api = {}, pushes = [], nodes = Object.create(null);
  const $ = id => (nodes[id] ||= {value:""});
  const localStorage = {
    getItem: k => data.get(k) ?? null,
    setItem(k, v) { if (k === this.fail) throw new Error("quota"); data.set(k, v); },
    removeItem(k) { data.delete(k); }
  };
  const globals = { $, trIdx:-1, S:{units:[],cycles:5}, STORE:"axis", SCHEMES:{}, esc:x=>x, localStorage, api, pushes,
    DGC:{}, G:{}, GDEF:{}, example:()=>({}), defaultAha:()=>({}), defaultSw:()=>({e2rev:2,e2when:"after"}),
    migrateTpl(){}, panelSync(){}, renderEditor(){}, update(){}, bumpIds(){for (const v of globals.S.events) void v.id;} };
  vm.runInNewContext(body, globals);
  const save = name => { $("save-name").value = name; $("scheme-save").onclick(); };
  const del = name => { $("scheme").value = "s:" + name; $("scheme-del").onclick(); };
  const msg = () => $("scheme-msg").textContent;
  try { check({...api, pushes, save, del, msg, localStorage, data}); n++; }
  catch (e) { failed++; console.error(name, e.message); }
}
for (const xv of [1,2]) for (const rev of [1,2]) {
  run("二魂迁移 xv=" + xv + " e2rev=" + rev, ({loadConfig,get}) => {
    const obj = {units:[], xv, sw:{e2rev:rev,e2when:"before"}};
    loadConfig(obj,true);
    assert.equal(get().sw.e2when,rev===1?"after":"before");
    assert.equal(get().sw.e2rev,2); assert.equal(obj.sw.e2when,"before");
    get().sw.e2when = "before"; loadConfig(get()); assert.equal(get().sw.e2when,"before");
  });
}
for (const bad of [{events:{}},{events:[null]},{units:[null]},{units:[{id:"a",effects:{}}]},{units:[{}]},{units:[{id:"a"},{id:"a"}]}]) {
  run("错误导入不替换当前方案 " + JSON.stringify(bad), ({loadConfig,get}) => {
    const original = get();
    assert.throws(()=>loadConfig({units:[],xv:2,...bad},true));
    assert.equal(get(),original);
  });
}
for (const name of ["行动轴","constructor","__proto__","toString"]) {
  run("方案名 " + name,({save,del,msg,readSaved,readMeta,pushes})=>{
    save(name); assert.match(msg(),/已保存/); assert.equal(readSaved()[name].cycles,5);
    save(name); assert.match(msg(),/已覆盖/);
    del(name); assert.equal(readSaved()[name],undefined); assert.equal(readMeta()[name].del,true);
    assert.deepEqual(pushes,[name,name,name]);
  });
}
for (const key of ["SAVED_KEY","META_KEY"]) for (const op of ["save","del","cloud"]) {
  run("存储失败 " + key + " " + op, a => {
    a.save("旧方案");
    const old = new Map(a.data);
    a.localStorage.fail = a[key];
    if (op === "cloud") a.mergeSchemes({docs:[{data:()=>({name:"新方案",ts:100,cfg:'{"units":[]}'})}]});
    else if (op === "del") a.del("旧方案");
    else a.save("新方案");
    assert.deepEqual(a.data,old); assert.deepEqual(a.pushes,["旧方案"]); assert.match(a.msg(),/失败|未能/);
  });
}
console.log("axis395saves:",n,"passed,",failed,"failed");
if (failed) process.exitCode = 1;
