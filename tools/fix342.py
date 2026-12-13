"""tv 342（2026-12-13，差异清单第 204 批：角色三条）
1. 卡芙卡【强化版】E1（官方 1100501“施放攻击时，有100%的基础概率使目标受到的持续伤害提高30%，持续2回合”）：
   原来写成 t atk（攻击结算之后才挂），同一次攻击里的引爆（战技 / 终结技 / 天赋追击的 dotx）吃不到。
   改成三条“施放时”：t skill o basic / t ult / t fua，pri 1（同一触发里排在引爆前面），目标 ehit（按这次攻击的击中范围）。
   另：onAction（施放普攻 / 战技时）以前按效果列表顺序结算、不看 pri（fx / mkTk 看），现在也按 pri 降序（稳定）；
   受影响的只有带 pri 的普攻 / 战技效果：卡芙卡 E1（这次）、卢卡 E1（按出手前目标有没有裂伤，以前其实在战技挂裂伤之后判断）、罗刹 E2（护盾按治疗前生命值）。
   终结技引爆那条说明里的“+ 行迹折磨”删掉（折磨是攻击力行迹，和引爆无关）。只影响伤害显示。
2. 银狼【强化版】天赋后半（官方 1100604“敌方目标被消灭时，银狼对其添加的弱点会转移给场上存活的未被银狼添加弱点的敌人，
   优先转移给精英级别及以上的目标”）：新字段 DB `wmv` → 效果 `wkMv`（weak 效果添加的弱点记 `mv`）；killEnemy 里被消灭敌人身上
   带 mv 的弱点（剩余回合不变）转给 ENo() 顺序里第一个没有同一组（同一个 key）弱点的在场敌人，精英级别及以上（B / L / E）优先。
   跟着弱点的“对应属性抗性 −20%”（skw）原文没说转移，不转（存疑）。
3. 椒丘 E6（官方 121806“敌方目标被消灭时，其持有的【烬煨】会叠加给场上存活的【烬煨】层数最低的敌人”）：
   dot 新方式 `kmv`（t ekill tg evt）：被消灭的敌人身上这组持续伤害的层数加到在场敌人里这组层数最低的那个（同层取 ENo() 顺序靠前的），
   不超过叠层上限；对方原来没有就照抄（剩余回合 = 被消灭敌人剩下的回合），原来有就不刷新回合（原文没写回合，存疑）。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 342
F = Fix(sys.argv[1], TV, sys.argv[2])

# ---- 引擎 ----
F.rep('      if (x.wel) e.wel = x.wel; if (x.ws) e.wst = x.ws;',
      '      if (x.wmv) e.wkMv = 1;   // 添加的弱点在敌人被消灭时转移（银狼【强化版】天赋，tv 342）\n'
      '      if (x.wel) e.wel = x.wel; if (x.ws) e.wst = x.ws;')
F.rep('tg.wk.push({ key, el: wl, left: dur > 0 ? dur : Infinity, st: eff.wst || "", own: own.id });',
      'tg.wk.push({ key, el: wl, left: dur > 0 ? dur : Infinity, st: eff.wst || "", own: own.id, ...(eff.wkMv ? { mv: 1 } : {}) });')
F.rep('          if (eff.mode === "ext") { const d = tg.dots.find(z => z.key === key0);',
      '          if (eff.mode === "kmv") {   // 被消灭的敌人（事件对象）身上这组持续伤害叠加给在场敌人里层数最低的（椒丘 E6，tv 342）\n'
      '            const d0 = tg.dots.find(z => z.key === key0); if (!d0 || !(num(d0.n) > 0)) continue;\n'
      '            const L = ENo().filter(z => z !== tg); if (!L.length) continue;\n'
      '            const nOf = z => { const d = (z.dots || []).find(q => q.key === key0); return d ? num(d.n) : 0; }, to = L.reduce((b, z) => nOf(z) < nOf(b) ? z : b, L[0]);\n'
      '            to.dots = to.dots || []; let d = to.dots.find(z => z.key === key0); if (!d) to.dots.push(d = Object.assign({}, d0, { n: 0 }));\n'
      '            const n0 = num(d.n); d.n = Math.min(Math.max(lim, num(d.cap)), n0 + num(d0.n));\n'
      '            marks.push({ t, uid: to.id, label: (eff.dk || d0.k) + " " + d.n + " 层", color: own.color, from: own.name });\n'
      '            addLog(`${own.name}：${tg.name} 被消灭，【${d0.k}】${num(d0.n)} 层叠加给 ${to.name}（${n0} → ${d.n} 层）`, false, own.color); continue;\n'
      '          }\n'
      '          if (eff.mode === "ext") { const d = tg.dots.find(z => z.key === key0);')
F.rep('      if (en.xqOn && !U.some(z => z.xqOn && !z.gone)) xqAt = null;',
      '      for (const w of (en.wk || []).filter(w => w.mv && !w.aw && w.left > 0)) {   // 添加的弱点转移给场上没有同一组弱点的敌人，精英级别及以上优先（银狼【强化版】天赋，tv 342）\n'
      '        const L = ENo().filter(z => z !== en && !(z.wk || []).some(x => x.key === w.key)), big = z => { const m = monOf(z); return !!(m && ["B", "L", "E"].includes(m.r)); }, to = L.find(big) || L[0]; if (!to) continue;\n'
      '        to.wk = to.wk || []; to.wk.push(Object.assign({}, w)); const o = byId[w.own];\n'
      '        addLog(`${o ? o.name : "弱点"}：${en.name} 被消灭，添加的${w.el === "all" ? "全属性" : w.el + "属性"}弱点转移给 ${to.name}${isFinite(w.left) ? "（剩余 " + w.left + " 回合）" : ""}`, false, o ? o.color : "var(--enemy)");\n'
      '      }\n'
      '      if (en.xqOn && !U.some(z => z.xqOn && !z.gone)) xqAt = null;')

F.rep('      for (const e of u.effects) if (trig(e, k) || (type === "ebasic" && trig(e, "ebasic"))) apply(e, u, u.color);',
      '      { const L = u.effects.filter(e => trig(e, k) || (type === "ebasic" && trig(e, "ebasic"))); if (L.some(e => num(e.pri))) L.sort((x, y) => num(y.pri) - num(x.pri)); for (const e of L) apply(e, u, u.color); }   // 同一时机里 pri 大的先结算（和 fx / mkTk 一致；以前这里按列表顺序，pri 不起作用，tv 342）')

# ---- 1. 卡芙卡 E1 ----
F.has('r:1100501', '施放攻击时，有#的基础概率使目标受到的持续伤害提高#，持续#回合。')
e1 = F.eid(1005, 1)
base = {"y": "dbuf", "tg": "ehit", "m": "vuln", "sc": "d", "v": 30, "d": 2, "bk": "e1d", "pri": 1}
e1['eff'] = [dict(base, t="skill", o="basic", n="【强化版】E1：施放普攻 / 战技时使受到攻击的敌方目标受到的持续伤害 +30%，持续 2 回合（先于这次战技的引爆结算）"),
             dict(base, t="ult", n="【强化版】E1：施放终结技时使受到攻击的敌方目标受到的持续伤害 +30%，持续 2 回合（先于这次终结技的引爆结算）"),
             dict(base, t="fua", n="【强化版】E1：施放追加攻击时使受到攻击的敌方目标受到的持续伤害 +30%，持续 2 回合（先于这次追加攻击的引爆结算）")]
F.has('1100503', '并使其当前承受的持续伤害类负面状态立即产生相当于原伤害#5[i]%的伤害')
assert abs(F.prm('1100503', 10)[4] - 1.2) < 1e-9 and abs(F.prm('1100503', 12)[4] - 1.24) < 1e-9
ux = F.eff(1005, '终结技 + 行迹折磨')
O1 = ux['n']; N1 = "【强化版】终结技：敌方全体当前承受的所有持续伤害立即产生 120% 的伤害（5 魂 124%）"
ux['n'] = N1
F.FIX['1005'].update({'drop': [O1], 'trig': {O1: 'ult'}, 'map': {O1: N1}, 'add': [N1], 'keep': 1})

# ---- 2. 银狼【强化版】天赋后半 ----
F.has('1100604', '敌方目标被消灭时，银狼对其添加的弱点会转移给场上存活的未被银狼添加弱点的敌人，优先转移给精英级别及以上的目标。')
wk = F.eff(1006, '为指定敌方单体添加我方编队第一位角色属性的弱点')
assert wk['y'] == 'weak'
O2 = wk['n']; N2 = O2.rstrip('）') + '）；该敌人被消灭时，这个弱点（剩余回合不变）转移给场上没有银狼弱点的敌人，优先精英级别及以上（【强化版】天赋）'
wk['n'] = N2; wk['wmv'] = 1
F.FIX['1006'] = {'drop': [O2], 'trig': {O2: 'skill'}, 'map': {O2: N2}, 'add': [N2], 'sm': {}, 'keep': 1}

# ---- 3. 椒丘 E6 ----
F.has('r:121806', '敌方目标被消灭时，其持有的【烬煨】会叠加给场上存活的【烬煨】层数最低的敌人。')
e6 = F.eid(1218, 6)
e6['eff'].append({"y": "dot", "dk": "烬煨", "v": 180.0, "lv": [5, 198.0], "d": 2, "bk": "jwd", "st": 5, "ste": [6, 9], "t": "ekill", "tg": "evt", "m": "kmv",
                  "n": "E6：敌方目标被消灭时，其持有的【烬煨】叠加给场上存活的【烬煨】层数最低的敌人（最多 9 层；对方原来没有就带上剩余回合，原来有不刷新回合；需要开「我方伤害扣敌人生命值」）"})
F.C[1218]['notes'] = []

log = """<li><b>2026-12-13：tv 342（tools/fix342.py，差异清单第 204 批：角色三条）</b>。① <b>卡芙卡【强化版】E1 改成“施放攻击时”</b>（官方原文“施放攻击时，有100%的基础概率使目标受到的持续伤害提高30%，持续2回合”）：以前写成“攻击后”，同一次战技 / 终结技 / 天赋追加攻击里的引爆吃不到这 30%；现在施放普攻 / 战技、终结技、追加攻击时先给受到攻击的敌人挂上（排在引爆前面）。终结技引爆那条说明去掉了误写的“+ 行迹折磨”。只影响伤害数字。② <b>银狼【强化版】天赋后半</b>（原文“敌方目标被消灭时，银狼对其添加的弱点会转移给场上存活的未被银狼添加弱点的敌人，优先转移给精英级别及以上的目标”）：被消灭的敌人身上银狼战技添加的弱点（剩余回合不变）转给场上没有银狼弱点的敌人（首领 / 强敌 / 精英优先，其余按主目标、相邻的顺序），日志写转给了谁。跟着弱点的“对应属性抗性 −20%”原文没说转移，没转（存疑）。新字段 weak 效果 <code>wkMv</code>（DB <code>wmv</code>）。③ <b>椒丘 E6</b>（原文“敌方目标被消灭时，其持有的【烬煨】会叠加给场上存活的【烬煨】层数最低的敌人”）：被消灭敌人的【烬煨】层数加到场上层数最低的敌人身上（最多 9 层），对方原来没有就带上剩余回合，原来有就不刷新回合（原文没写回合，存疑）；持续伤害新方式 <code>kmv</code>。<b>对已有配置</b>：②③只在开了“我方伤害扣敌人生命值”、战斗中有敌人被消灭时才有变化；①只改卡芙卡 1 魂以上的伤害数字；行动顺序不变。已有的卡芙卡 / 银狼 / 椒丘卡迁移时换成新效果，原来的开关照旧。</li>"""
record = "2026-12-13：tv 342（tools/fix342.py）。卡芙卡【强化版】E1 改施放时；银狼【强化版】天赋弱点转移；椒丘 E6 烬煨转移。"
F.finish('卡芙卡 E1 施放时、银狼弱点转移、椒丘 E6', log, record)
print('done', TV)
