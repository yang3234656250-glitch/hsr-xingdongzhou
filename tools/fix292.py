"""tv 292（2026-12-06）：用户要求删掉银狼卡上单独的「隐藏分」设置块，改成和其他角色一样。
- 卡片能量区：和别人一样的一行（隐藏分上限 / 开局 / 开大门槛 / 每次开大扣 / 达到门槛自动开大），下面照常是「终结技 开大时机」。
  “隐藏分达到 X 时自动开大”的单独数值去掉，改成达到开大门槛就开（和别人的“满能量自动开大”一样）。
- 其余规则变成普通效果行（type "swr"，sk = 规则键，swv = 数值，swt / sws = 文本 / 下拉），按说明开头归到 战技 / 终结技 / 秘技 / 行迹 / 星魂 等组，
  行迹类自动进行迹面板；勾选框 = 开关。模拟开始时 syncSw() 把这些效果写回 S.sw（引擎照旧读 S.sw）。
- 迁移：被追踪的银狼卡按现有 S.sw 的数值补上这些效果（开关、数值原样带过来）。
- 资料库：去掉两条说明行（隐藏关卡全成就、秘技怪味豆），它们现在是可勾的效果。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 292
F = Fix(sys.argv[1], TV, sys.argv[2])
c = next(x for x in F.DB['chars'] if x['id'] == 1506)
n0 = len(c['eff'])
c['eff'] = [e for e in c['eff'] if not (e.get('y') == 'info' and (e['n'].startswith('行迹【隐藏关卡全成就】') or e['n'].startswith('秘技：召唤【怪怪怪味豆】')))]
assert n0 - len(c['eff']) == 2

SWR = r'''
  // 银狼LV.999 隐藏分规则（tv 292 起是卡片上的普通效果行，type "swr"）：f = 写回 S.sw 的数值字段，tog = 开关字段，t / s = 文本 / 下拉字段；nocb = 不能关
  const SWR = {
    skp: { n: "战技：未开大时我方获得 {0} 个笑点", f: ["skillPunch"] },
    ult: { n: "终结技：进入【无敌玩家】，行动提前 {0}%，可施放 {1} 次强化普攻", f: ["adv", "charges"], nocb: 1 },
    bean: { n: "普攻【狼尊时刻】：每次强化普攻按 {0} 个【怪怪怪味豆】算（每个 +3 笑点），逐次 {t}", f: ["bean"], t: "beanL" },
    swq: { n: "秘技【怪怪怪味豆】：每个波次开始时（进战、敌人转阶段）触发 1 次【头号补给盲盒】（固定计入 99 点【好活当赏】，只算伤害）", tog: "swq" },
    base: { n: "欢愉技【殿堂级操作回放】：结界外施放获得 {0} 点【隐藏分】", f: ["base"] },
    tier: { n: "行迹真结局解锁条件：欢愉技计入的笑点每达到一档高亮阈值，额外获得 {0} 点【隐藏分】", f: ["tierBonus"] },
    jh: { n: "固有行迹（阿哈升格后）：获得【绝活共赏】时【隐藏分】+ 获得量的 {0}%（阿哈 2 魂起 {1}%）；【隐藏分】上限可溢出到 {2}（阿哈 2 魂起 {3}）；升格期间暴击伤害 +{4}%（阿哈 2 魂起 {5}%）", tog: "jh", f: ["jhPct", "jhPct2", "capUp", "capUp2", "cdUp", "cdUp2"] },
    ach: { n: "行迹【隐藏关卡全成就】：进入【无敌玩家】后另加 {0} 点【隐藏分】（默认不勾：开大扣 40 是录像里的净值，已含这 20；勾上时把开大扣改成 60）", tog: "ach", f: ["achV"] },
    sig: { n: "专武：开大时笑点 +{0}", tog: "sig", f: ["sigPunch"] },
    e1: { n: "E1：【无敌玩家】结束清空后，回复清空前【隐藏分】的 {0}%", tog: "e1", f: ["e1pct"] },
    e2: { n: "E2：开大时每有 {0} 点【隐藏分】+1 额外回合和 +1 次强普，按 {s} 的【隐藏分】算；【无敌玩家】期间隐藏分每达到新的一档也再 +1；开启时自身限时效果（加速、充能效率等）持续 +1 回合", tog: "e2", f: ["e2step"], s: ["e2when", [["before", "扣分前"], ["after", "扣分后"]]] }
  };
  const swOn = (W, R) => R.nocb ? true : R.tog === "swq" ? W.swq !== false : R.tog === "ach" ? W.ach === true : R.tog ? !!W[R.tog] : true;
  // 被追踪的银狼卡：按现有 S.sw 补上缺的规则效果（只加缺的）
  function ensureSwEff(u) {
    const W = S.sw, D = Object.assign({ bean: 1, beanL: "" }, defaultSw());
    for (const k of Object.keys(SWR)) {
      if ((u.effects || []).some(e => e.type === "swr" && e.sk === k)) continue;
      const R = SWR[k];
      u.effects.push({ id: nid(), trigger: "start", every: 1, target: "self", type: "swr", sk: k, value: 0, duration: 0, note: R.n.replace(/\{\w\}/g, "N"),
        swv: (R.f || []).map(f => W[f] ?? D[f]), ...(R.t ? { swt: String(W[R.t] ?? "") } : {}), ...(R.s ? { sws: W[R.s[0]] || D[R.s[0]] } : {}), ...(swOn(W, R) ? {} : { off: true }) });
    }
  }
  // 模拟开始时：被追踪的银狼卡上的规则效果写回 S.sw（关掉的：有开关字段的关开关，没有的数值按 0）
  function syncSw() {
    const W = S.sw, u = S.units.find(x => x.id === W.uid);
    if (!u) return;
    for (const e of u.effects || []) {
      const R = e.type === "swr" && SWR[e.sk]; if (!R) continue;
      const on = R.nocb || !e.off;
      if (R.tog) W[R.tog] = on;
      (R.f || []).forEach((f, x) => { W[f] = on || R.tog ? num((e.swv || [])[x]) : 0; });
      if (R.t) W[R.t] = on ? String(e.swt || "") : "";
      if (R.s) W[R.s[0]] = e.sws || W[R.s[0]];
    }
  }
  const swrTxt = e => { const R = SWR[e.sk]; if (!R) return ""; return R.n.replace(/\{(\d)\}/g, (m, d) => num((e.swv || [])[+d])).replace("{t}", e.swt ? e.swt : "（没填）").replace("{s}", R.s ? ((R.s[1].find(o => o[0] === e.sws) || [0, ""])[1]) : ""); };
  const swrHtml = (e, i, j) => {
    const R = SWR[e.sk]; if (!R) return "";
    const body = esc(R.n).replace(/\{(\d)\}/g, (m, d) => `<input type="number" step="1" value="${num((e.swv || [])[+d])}" data-u="${i}" data-e="${j}" data-f="swv${d}" aria-label="数值" style="width:58px">`)
      .replace("{t}", `<input type="text" value="${esc(String(e.swt || ""))}" data-u="${i}" data-e="${j}" data-f="swt" placeholder="如 2,1,1" aria-label="逐次" style="width:84px">`)
      .replace("{s}", R.s ? `<select data-u="${i}" data-e="${j}" data-f="sws" aria-label="判定时机">${opt(R.s[1], e.sws)}</select>` : "");
    const off = !R.nocb && e.off;
    return `<div class="effect swr"${off ? ` style="opacity:.55"` : ""}>${R.nocb ? "" : `<input type="checkbox" id="eon-${e.id}" ${off ? "" : "checked"} data-u="${i}" data-e="${j}" data-f="off" aria-label="启用">`}<span class="hint" style="white-space:normal">${body}</span></div>`;
  };
  // 银狼的能量区：和别人一样，只是能量是【隐藏分】
  const swEnergyHtml = (u, i) => { const W = S.sw; return `<div class="sec-t">隐藏分 <em>上限 / 开大</em></div><div class="row en-row">
          <label for="s-cap">隐藏分上限 <input type="number" id="s-cap" value="${W.cap}" data-s="cap" min="1" step="1"></label>
          <label for="s-start">开局隐藏分 <input type="number" id="s-start" value="${W.start}" data-s="start" min="0" step="1"></label>
          <label for="s-gate">开大门槛 <input type="number" id="s-gate" value="${W.gate}" data-s="gate" min="0" step="1"></label>
          <label for="s-cost">每次开大扣 <input type="number" id="s-cost" value="${W.cost}" data-s="cost" min="0" step="1"></label>
          <label for="s-auto" title="和其他人的“满能量自动开大”同一个时机：每次行动结束后检查；开着时“开大时机”里安排的也照开"><input type="checkbox" id="s-auto" ${W.auto ? "checked" : ""} data-s="auto">达到门槛自动开大</label>
        </div>
        <p class="hint">能量条显示为【隐藏分】（虚线是开大门槛）。队伍每获得 1 点笑点 +1 隐藏分；其余规则在下面的效果和行迹面板里，和别的效果一样可以开关、改数值。</p>
        <p class="hint" id="sw-stats"></p>
        <div class="sec-t">终结技 <em>开大时机</em></div>
        <div class="ult-list ult-when"><span class="hint">开大时机：</span>${ultChips(ultKeysOf(u), `data-act="del-uult" data-u="${i}"`, "")}</div>`; };
'''
F.rep('  // ult cast points, keyed "unitId#turn" = right after that unit\'s Nth action\n', SWR.lstrip('\n') + '  // ult cast points, keyed "unitId#turn" = right after that unit\'s Nth action\n')
# 删掉旧设置块
a = F.s.index('  // 银狼隐藏分设置：直接放在被追踪的银狼自己的角色卡里（原来是单独一个区块）\n  function swBlockHtml() {')
b = F.s.index('    </div>`;\n  }\n', a) + len('    </div>`;\n  }\n')
F.s = F.s[:a] + F.s[b:]
F.rep('        ${u.kind !== "ally" || u.sm ? "" : S.sw.uid === u.id && u.elation\n          ? swBlockHtml()\n          : (c => `',
      '        ${u.kind !== "ally" || u.sm ? "" : S.sw.uid === u.id && u.elation\n          ? swEnergyHtml(u, i)\n          : (c => `')
F.rep('    if (t.dataset.swpick !== undefined) { S.sw.uid = t.checked ? S.units[+t.dataset.u].id : ""; renderEditor(); update(); return; }',
      '    if (t.dataset.swpick !== undefined) { syncSw(); for (const x of S.units) if (x.effects) x.effects = x.effects.filter(e => e.type !== "swr"); S.sw.uid = t.checked ? S.units[+t.dataset.u].id : ""; if (t.checked) ensureSwEff(S.units[+t.dataset.u]); renderEditor(); update(); return; }')
F.rep('const swAt = Math.max(num(W.gate, 60), num(W.autoAt, 60)), ', 'const swAt = num(W.gate, 60), ')
F.rep('  function simulate() {\n    const END = maxAV();', '  function simulate() {\n    syncSw();   // 银狼卡上的隐藏分规则效果 → S.sw（tv 292）\n    const END = maxAV();')
F.rep('      const u = S.units[+el.dataset.u], e = u.effects[+el.dataset.e]; e[f] = val;\n',
      '      const u = S.units[+el.dataset.u], e = u.effects[+el.dataset.e]; e[f] = val;\n'
      '      if (/^swv\\d$/.test(f)) { e.swv = (e.swv || []).slice(); e.swv[+f.slice(3)] = num(el.value); delete e[f]; }\n')
F.rep('      if (eff.type === "info") return;   // 只说明的行（不参与计算）', '      if (eff.type === "info" || eff.type === "swr") return;   // 只说明的行（不参与计算）；银狼规则行由 syncSw 读')
F.rep('    if (e.type === "info") return String(e.note || "");\n', '    if (e.type === "info") return String(e.note || "");\n    if (e.type === "swr") return swrTxt(e);\n')
F.rep('  const effFold = (e, i, j) => e.type === "info"\n', '  const effFold = (e, i, j) => e.type === "swr" ? swrHtml(e, i, j) : e.type === "info"\n')
F.rep('  const effFull = (u, e, i, j) => e.type === "info"\n', '  const effFull = (u, e, i, j) => e.type === "swr" ? swrHtml(e, i, j) : e.type === "info"\n')
F.rep('    delete u.capE; delete u.maxE2; delete u.ultCost; delete u.skillSP; delete u.ultRefund; delete u.punchAt; delete u.wxTurns; delete u.wxRegain; delete u.ne; delete u.eLabel;\n    applyEquip(u);\n  }\n\n  const NUMF',
      '    delete u.capE; delete u.maxE2; delete u.ultCost; delete u.skillSP; delete u.ultRefund; delete u.punchAt; delete u.wxTurns; delete u.wxRegain; delete u.ne; delete u.eLabel;\n    applyEquip(u);\n    if (key === "silverwolf") { for (const x of S.units) if (x.effects) x.effects = x.effects.filter(e => e.type !== "swr"); ensureSwEff(u); }   // 隐藏分规则效果（tv 292）\n  }\n\n  const NUMF')
F.rep('title="勾选后这张卡里会出现隐藏分设置，行动轴上也会画隐藏分曲线"', 'title="勾选后这张卡的能量就是隐藏分，隐藏分规则作为效果加到这张卡上，行动轴上也会画隐藏分曲线"')
log = """<li><b>2026-12-06：tv 292（tools/fix292.py）</b>。按你的要求删掉银狼卡上单独的「隐藏分」设置块，改成和其他角色一样：能量区是一行“隐藏分上限 / 开局隐藏分 / 开大门槛 / 每次开大扣 / 达到门槛自动开大”，下面照常是「终结技 开大时机」；其余规则（战技笑点、终结技拉条和强普次数、怪味豆、秘技盲盒、殿堂级操作回放、真结局阈值、固有行迹、隐藏关卡全成就、专武、1 魂、2 魂）变成普通效果行，按来源进各组 / 行迹面板，可以勾选开关、直接改数值。<b>对已有配置</b>：数值和开关原样搬过来，模拟结果不变；只有“隐藏分达到 X 时自动开大”的单独数值去掉了，改成达到开大门槛就开（以前默认两个都是 60）。</li>"""
record = """2026-12-06：tv 292（tools/fix292.py）。银狼隐藏分设置块 → 普通能量行 + swr 效果（用户要求）。"""
F.finish('银狼隐藏分设置改成普通效果', log, record)
p = sys.argv[1]
s = open(p, encoding='utf-8', newline='').read()
o = 'function fixTpl292(s) { const keep = S; S = s; try { fixTpl(s, TPLFIX292); }'
assert s.count(o) == 1
s = s.replace(o, 'function fixTpl292(s) { const keep = S; S = s; try { fixTpl(s, TPLFIX292); const sw = s.sw && s.units.find(u => u.id === s.sw.uid && u.kind === "ally" && u.elation); if (sw) ensureSwEff(sw); }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
