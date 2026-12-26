// 「从游戏导入角色」回归：node tools/gi_test.js index.html [HSR-Scanner 的 sample_output.json]
// 样本 = api.mihomo.me 2026-12-27 的一份真实遐蝶 / 风堇；同一套装备写成扫描格式，按 PNL 算出来的面板要和它的 statistics 一样。
const { chromium } = require('playwright'), path = require('path'), fs = require('fs'), assert = require('assert');
const R = (loc, set, slot, main, subs) => ({ set_id: set, slot, rarity: 5, level: 15, mainstat: main, location: loc, substats: subs.map(([key, value]) => ({ key, value, count: 1, step: 0 })) });
const T = {}; for (let i = 1; i <= 10; i++) T['stat_' + i] = true;
const scan = { source: 'reliquary_archiver', version: 4, light_cones: [{ id: 23040, level: 80, ascension: 6, superimposition: 1, location: '1407' }, { id: 23042, level: 80, ascension: 6, superimposition: 1, location: '1409' }],
  characters: [{ id: 1407, level: 80, ascension: 6, eidolon: 2, traces: T }, { id: 1409, level: 80, ascension: 6, eidolon: 2, traces: T }],
  relics: [
    R('1407', 124, 'Head', 'HP', [['HP_', 3.888], ['DEF_', 9.72], ['CRIT Rate_', 9.396], ['CRIT DMG_', 16.848]]), R('1407', 124, 'Hands', 'ATK', [['HP_', 4.32], ['ATK_', 10.8], ['CRIT Rate_', 9.072], ['CRIT DMG_', 11.664]]),
    R('1407', 124, 'Body', 'CRIT DMG', [['HP', 76.20759], ['HP_', 12.528], ['CRIT Rate_', 5.184], ['Break Effect_', 11.016]]), R('1407', 124, 'Feet', 'HP', [['ATK', 19.051896], ['DEF_', 8.64], ['SPD', 2.3], ['CRIT DMG_', 21.384]]),
    R('1407', 319, 'Planar Sphere', 'HP', [['ATK', 16.935019], ['DEF', 38.103792], ['CRIT Rate_', 12.636], ['CRIT DMG_', 6.48]]), R('1407', 319, 'Link Rope', 'HP', [['ATK', 40.220669], ['DEF_', 15.12], ['CRIT Rate_', 6.156], ['CRIT DMG_', 12.312]]),
    R('1409', 125, 'Head', 'HP', [['DEF_', 9.72], ['SPD', 9.8], ['CRIT Rate_', 6.156], ['CRIT DMG_', 6.48]]), R('1409', 125, 'Hands', 'ATK', [['HP_', 7.776], ['ATK_', 7.344], ['SPD', 7.2], ['CRIT DMG_', 5.832]]),
    R('1409', 125, 'Body', 'Outgoing Healing Boost', [['ATK', 16.935019], ['DEF_', 9.72], ['SPD', 2.3], ['CRIT DMG_', 22.68]]), R('1409', 125, 'Feet', 'SPD', [['ATK', 19.051896], ['DEF_', 9.18], ['CRIT Rate_', 3.24], ['CRIT DMG_', 22.68]]),
    R('1409', 320, 'Planar Sphere', 'HP', [['DEF', 16.935019], ['SPD', 6.3], ['CRIT Rate_', 5.832], ['Break Effect_', 12.312]]), R('1409', 320, 'Link Rope', 'Energy Regeneration Rate', [['ATK', 33.870038], ['HP_', 8.208], ['CRIT DMG_', 5.184], ['Effect RES_', 11.232]])] };
const st = o => Object.entries(o).map(([field, value]) => ({ field, value })), rl = (a, b) => [a, a, a, a, b, b].map(set_id => ({ set_id: String(set_id) }));
const uid = { player: { uid: '800000000' }, characters: [
  { id: '1407', rank: 2, level: 80, element: { id: 'Quantum' }, light_cone: { id: '23040', rank: 1 }, relics: rl(124, 319), statistics: st({ hp: 9259.5984, atk: 1595.85125, def: 1215.39739, spd: 89.7, crit_rate: 0.66144, crit_dmg: 1.96788, quantum_dmg: 0.244, break_dmg: 0.11016 }) },
  { id: '1409', rank: 2, level: 80, element: { id: 'Wind' }, light_cone: { id: '23042', rank: 1 }, relics: rl(125, 320), statistics: st({ hp: 4513.70177, atk: 1350.49556, def: 1508.70837, spd: 207.632, crit_rate: 0.20228, crit_dmg: 1.12856, effect_res: 0.29232, heal_rate: 0.345606, break_dmg: 0.12312, sp_rate: 0.194394 }) }] };
(async () => {
  const b = await chromium.launch(), errs = [];
  const run = async (txt, w) => {
    const p = await b.newPage({ viewport: { width: w || 1400, height: 1000 } }); p.on('pageerror', e => errs.push(e.message));
    await p.goto('file://' + path.resolve(process.argv[2])); await p.waitForTimeout(1200);
    await p.locator(w && w < 900 ? '#mt-ros' : '#pgtabs [data-pg="ros"]').click(); if (!await p.locator('#gi-txt').isVisible()) await p.locator('#gi summary').click();
    txt = typeof txt === 'string' ? txt : JSON.stringify(txt);
    if (txt.length > 2e5) await p.locator('#gi-file').setInputFiles({ name: 'scan.json', mimeType: 'application/json', buffer: Buffer.from(txt) });
    else if (w) await p.locator('#gi-txt').fill(txt);
    else await p.locator('#gi-txt').evaluate((el, x) => { const d = new DataTransfer(); d.setData('text', x); el.dispatchEvent(new ClipboardEvent('paste', { clipboardData: d, bubbles: true, cancelable: true })); }, txt); await p.waitForTimeout(200);
    return p;
  };
  const lib = async p => { await p.locator('[data-gia="all"]').click(); await p.locator('[data-gia="go"]').click(); await p.waitForTimeout(900); return p.evaluate(() => JSON.parse(localStorage.getItem('hsr-av-timeline-v1')).panels); };
  const p1 = await run(uid), A = await lib(p1), p2 = await run(scan), B = await lib(p2);
  for (const k of ['t1407', 't1409']) { console.log(k, JSON.stringify(A[k])); assert.deepStrictEqual(Object.entries(B[k]).sort(), Object.entries(A[k]).sort(), k); }
  // 加入方案：卡片拿到导入的面板和击破特攻
  await p1.locator('[data-ract="join"][data-rk="t1409"]').click(); await p1.waitForTimeout(900);
  const u = await p1.evaluate(() => JSON.parse(localStorage.getItem('hsr-av-timeline-v1')).units.find(z => String(z.tplId) === '1409'));
  assert.deepStrictEqual([u.spd, u.hp, u.hb, u.er, u.be, u.lc, u.r4, u.rP], [207.632, 4513, 34.6, 119.4, 12.3, 23042, true, 320]);
  // 坏数据
  for (const [t, re] of [['abc', /JSON/], ['{"units":[]}', /方案文件/], ['{"characters":[{"id":1}],"relics":[]}', /光锥和遗器/], ['{"detail":"Invalid uid"}', /Invalid uid/], ['{"player":{},"characters":[]}', /展柜/]]) { const p = await run(t, 1400); assert.match(await p.locator('.gi-msg').innerText(), re); await p.close(); }
  if (process.argv[3]) {
    const t = fs.readFileSync(process.argv[3], 'utf8');
    for (const w of [1400, 390]) { const p = await run(t, w); console.log(w, await p.locator('.gi-msg').innerText(), await p.evaluate(() => document.documentElement.scrollWidth));  await p.screenshot({ path: `/tmp/gi${w}.png` }); await lib(p); const x = await p.locator('#roster').innerText(); assert(!/NaN|undefined/.test(x)); await p.close(); }
  }
  assert.deepStrictEqual(errs, []); console.log('ok'); await b.close();
})().catch(e => { console.error(String(e.stack || e).slice(0, 1500)); process.exit(1); });
