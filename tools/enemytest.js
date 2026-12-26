// 敌人实跑：用模板队伍 + 指定敌人卡跑一份或两份页面，打印行动顺序表里和敌人有关的行，或比较改前 / 改后（每日敌人任务用，敌人第 32 批）。
// 用法：node tools/enemytest.js 场景.json 新.html [旧.html]
// 场景.json：[{"name":"…","team":["1506","1511","1504","1505"],"dg":{"eHp":true},"cycles":2,"enemies":[{"mon":"丰饶玄鹿","smw":true,"phs":"1,2","u":{…直接写到卡上的字段}}]}]
// 给了旧.html：只报 SAME / DIFF 和前几处不同；没给：打印行动顺序。旧页面没有的模板自动跳过那张卡。
const { chromium } = require('playwright'); const fs = require('fs'), path = require('path');
const [scF, newF, oldF] = process.argv.slice(2); const SC = JSON.parse(fs.readFileSync(scF, 'utf8'));
const monOf = f => { const m = /\n\s*const MON ?= ?(\{.*?\});\n/s.exec(fs.readFileSync(f, 'utf8').replace(/\r\n/g, '\n')); return JSON.parse(m[1]); };
async function run(b, file, MON, sc) {
  const cx = await b.newContext({ viewport: { width: 1400, height: 1000 } }), p = await cx.newPage(), errs = []; p.on('pageerror', e => errs.push(e.message));
  await p.goto('file://' + path.resolve(file)); await p.waitForTimeout(900);
  for (let i = 0; i < 4; i++) { const v = 'db:' + sc.team[i], q = p.locator(`[data-preset="${i}"]`); if (!await q.isVisible()) await p.locator(`#unit-picker [data-slot="${i}"]`).click(); await q.selectOption(v); await p.waitForTimeout(250); }
  await p.waitForTimeout(400);
  const cfg = JSON.parse(await p.evaluate(() => localStorage.getItem('hsr-av-timeline-v1'))); const S = cfg.units ? cfg : (cfg.S || cfg.cfg);
  const hg = lv => MON.hg.reduce((r, [l, x]) => lv >= l ? x : r, 1);
  S.units = S.units.filter(u => u.kind !== 'enemy'); let n = 0;
  for (const e of sc.enemies) { const m = MON.m.find(x => x.n === e.mon); if (!m) { errs.push('没有模板 ' + e.mon); continue; }
    const sp = Math.round(m.s * hg(95) * 1000) / 1000;
    S.units.push(Object.assign({ id: 'te' + n++, name: m.n, color: '#c66', kind: 'enemy', mon: m.n, monS: m.s, lv: 95, spd: sp, base: sp, opening: m.d ? Math.round((1 - m.d) * 100) : 0, seq: (m.q || []).slice(), atkWho: 'rot', effects: [], elation: false, maxE: 0, er: 100, startE: 0, turnE: 0 }, m.s === 0 ? { noAct: true } : {}, e.smw ? { smw: true } : {}, e.phs ? { phs: e.phs } : {}, e.u || {})); }
  if (sc.cycles) S.cycles = sc.cycles; S.dg = Object.assign({}, S.dg, sc.dg || {}); Object.assign(S, sc.s || {});
  await p.evaluate(c => localStorage.setItem('hsr-av-timeline-v1', c), JSON.stringify(cfg));
  await p.addInitScript(c => { if (!sessionStorage.x) { sessionStorage.x = 1; localStorage.setItem('hsr-av-timeline-v1', c); } }, JSON.stringify(cfg));
  await p.reload(); await p.waitForTimeout(1500);
  const out = await p.evaluate(() => { const t = document.querySelector('#t-order').cloneNode(true); t.querySelectorAll('.dmg-cell').forEach(c => c.remove()); return [...t.querySelectorAll('tr')].map(r => [...r.children].map(c => c.innerText.trim()).join(' | ').replace(/\s+/g, ' ')).filter(Boolean); });
  const nEn = await p.evaluate(() => (JSON.parse(localStorage.getItem('hsr-av-timeline-v1')).units || []).filter(u => u.kind === 'enemy').length);
  await cx.close(); return { out, errs, nEn };
}
(async () => { const b = await chromium.launch(), Mn = monOf(newF), Mo = oldF ? monOf(oldF) : null;
  for (const sc of SC) { const N = await run(b, newF, Mn, sc), bad = N.out.filter(l => /NaN|undefined|Infinity/.test(l));
    if (!oldF) { console.log(`\n===== ${sc.name}  敌人 ${N.nEn}  报错 ${JSON.stringify(N.errs)}  NaN ${bad.length}`); const re = sc.show ? new RegExp(sc.show) : /./; N.out.filter(l => re.test(l)).slice(0, sc.max || 60).forEach(l => console.log('  ' + l.slice(0, 260))); continue; }
    const O = await run(b, oldF, Mo, sc), same = N.out.join('\n') === O.out.join('\n'); console.log(sc.name, same ? 'SAME' : 'DIFF', N.out.length, '行  报错', JSON.stringify(N.errs.concat(O.errs)), 'NaN', bad.length);
    if (!same) { let c = 0; for (let i = 0; i < Math.max(N.out.length, O.out.length) && c < 4; i++) if (N.out[i] !== O.out[i]) { c++; console.log('   旧', (O.out[i] || '').slice(0, 200)); console.log('   新', (N.out[i] || '').slice(0, 200)); } } }
  await b.close(); })();
