// node tools/axis365.js index.html —— tv 365：万敌 E4 受击后回复、E2 / E4 跟着【血仇】、秘技嘲讽；流萤开局能量补到 50%；旧存档开关迁移
const fs = require("node:fs");
const assert = require("node:assert/strict");
const { chromium } = require("playwright");

async function run(browser, path) {
  const page = await browser.newPage();
  const errors = [];
  page.on("pageerror", e => errors.push(e.message));
  const hook = "  syncInfoRows(S);   // 说明行";
  const src = fs.readFileSync(path, "utf8");
  assert.equal(src.split(hook).length, 2);
  const call = "    while (guard++ < 3000 && U.length)";
  assert.equal(src.split(call).length, 2);
  const html = src.replace(hook, "  window.axis={simulate,applyDb,applyEquip,migrateTpl,get:()=>S,set:s=>{S=s}};\n" + hook)
    .replace(call, "    if(window.testCase) return window.testCase({hasSt,byId,apply,marks,eH,hpCur});\n" + call);
  await page.route("**/*", r => r.request().isNavigationRequest() ? r.fulfill({ contentType: "text/html; charset=utf-8", body: html }) : r.abort());
  await page.goto("http://localhost/");
  const n = await page.evaluate(() => {
    const { get, set, simulate, applyDb, applyEquip, migrateTpl } = window.axis, init = structuredClone(get());
    let checks = 0;
    const eq = (a, b, name) => { if (JSON.stringify(a) !== JSON.stringify(b)) throw Error(name + " " + JSON.stringify(a) + " != " + JSON.stringify(b)); checks++; };
    function setup(id, eid = 0, prep) {
      const units = ["a", "b", "x"].map((id, i) => ({ id, name: id, kind: i < 2 ? "ally" : "enemy", spd: i === 2 ? 90 : 100, base: 100, effects: [], hp: 4000, atk: 1500, def: 500, autoUlt: false, atkWho: i === 2 ? "b" : undefined }));
      set({ ...structuredClone(init), cycles: 2, units, events: [] });
      const a = units[0]; applyDb(a, id); Object.assign(a, { eid, autoUlt: false }); applyEquip(a);
      if (prep) prep(a);
      return a;
    }
    const probe = (id, eid, fn, prep) => { setup(id, eid, prep); let out; window.testCase = t => { out = fn(t, t.byId.a, t.byId); }; simulate(); window.testCase = null; return out; };
    // ① 万敌 E4：受到攻击后回复（满血挨打后能回上来）
    const lossOf = on => probe(1404, 4, (t, a, { x }) => {
      t.apply({ type: "state", target: "a", stKey: "血仇", value: 1, duration: 0 }, a, a.color);
      const h0 = t.hpCur(a);
      t.apply({ type: "hit", target: "a", value: 5, dmg: 1000 }, x, x.color);
      return h0 - t.hpCur(a);
    }, a => { const e = a.effects.find(z => z.eq && /^E4 号角/.test(z.note)); eq(e.trigger, "hit2", "E4 触发"); if (!on) e.off = true; });
    const L0 = lossOf(false), L1 = lossOf(true);
    eq(L0 > 0 && L0 - L1 > 0, true, "受击后回复生效 " + L0 + " / " + L1);
    // ② 万敌 E2 / E4：退出【血仇】时移除
    probe(1404, 6, (t, a) => {
      for (const e of a.effects.filter(z => z.eq && /^E[24]：【血仇】期间/.test(z.note))) t.apply(e, a, a.color);
      eq(a.buffs.filter(b => String(b.key).includes(":st:血仇#d")).length, 2, "血仇中挂上两条");
      t.apply({ type: "state", target: "a", stKey: "血仇", value: 0 }, a, a.color);
      eq(a.buffs.filter(b => String(b.key).includes(":st:血仇#d")).length, 0, "退出血仇后移除");
    });
    // ③ 万敌秘技嘲讽：开局敌人被嘲讽，第一次攻击打万敌（卡片设置打 b）
    setup(1404, 0, a => { for (const e of a.effects) if (/^秘技折戟臣服的监牢/.test(e.note)) delete e.off; });
    const R = simulate();
    const tz = R.marks.filter(m => m.uid === "x" && /嘲讽/.test(m.label)).map(m => [Math.round(m.t * 10) / 10, m.label]);
    eq(tz[0], [0, "嘲讽"], "开局嘲讽");
    eq(tz.some(m => m[1] === "嘲讽结束"), true, "嘲讽结束 " + JSON.stringify(tz));
    const hitA = R.eH.a.filter(e => e.why === "受到攻击回能"), hitB = R.eH.b.filter(e => e.why === "受到攻击回能");
    eq(hitA.length >= 1 && hitA[0].t < (hitB[0]?.t ?? 1e9), true, "第一次被打的是万敌");
    // 默认关：没开秘技时开局不嘲讽
    setup(1404, 0);
    eq(simulate().marks.some(m => m.uid === "x" && m.label === "嘲讽"), false, "默认关");
    // ④ 流萤：开局能量 20% → 50%
    const e0 = probe(1310, 0, (t, a) => a.e, a => { a.startE = 20; });
    eq(e0, 120, "流萤开局补到 50%");
    const e1 = probe(1310, 0, (t, a) => a.e, a => { a.startE = 80; });
    eq(e1, 192, "流萤开局高于 50% 不变");
    // ⑤ 迁移：旧说明关掉的 E4 新条目也关着；E2 bk 换成 st:血仇；新加秘技嘲讽（关）和流萤天赋
    {
      const a = setup(1404, 6);
      const o = a.effects.find(z => z.eq && /^E4 号角/.test(z.note));
      o.note = "E4 号角惊觉缄默的狂狮：【血仇】期间受到敌人攻击后回复自身 10% 生命上限"; o.trigger = "hit"; o.off = true;
      const e2 = a.effects.find(z => z.eq && /^E2：【血仇】期间/.test(z.note)); e2.note = "E2：【血仇】期间无视敌方 15% 防御力（血仇中的回合开始时挂上）"; e2.bk = "e2";
      a.effects = a.effects.filter(z => !/^秘技折戟臣服的监牢：进入战斗后使敌方全体陷入嘲讽/.test(z.note));
      get().tv = 364; migrateTpl(get());
      const n4 = a.effects.find(z => z.eq && /^E4 号角/.test(z.note));
      eq([n4.trigger, !!n4.off], ["hit2", true], "E4 开关保留");
      eq(a.effects.find(z => z.eq && /^E2：【血仇】期间/.test(z.note)).bk, "st:血仇", "E2 bk");
      const tz2 = a.effects.filter(z => /^秘技折戟臣服的监牢：进入战斗后使敌方全体陷入嘲讽/.test(z.note));
      eq([tz2.length, !!tz2[0].off], [1, true], "秘技嘲讽补上且关着");
    }
    {
      const a = setup(1310, 0);
      a.effects = a.effects.filter(z => !/战斗开始时若能量不足 50%/.test(z.note));
      get().tv = 364; migrateTpl(get());
      eq(a.effects.filter(z => /战斗开始时若能量不足 50%/.test(z.note)).length, 1, "流萤补上");
    }
    return checks;
  });
  assert.deepEqual(errors, []);
  console.log(n, "checks passed");
}
(async () => { const b = await chromium.launch({ args: ["--no-sandbox"] }); try { await run(b, process.argv[2] || "index.html"); } finally { await b.close(); } })().catch(e => { console.error(e); process.exitCode = 1; });
