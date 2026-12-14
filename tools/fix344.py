"""tv 344（2026-12-14，差异清单第 206 批）
- 希露瓦 E2“每触发 1 次天赋的附加伤害，希露瓦恢复 4 点能量”：天赋对**所有**触电状态的敌人各造成一次附加伤害 → 新 energy 字段 pdk（DB pdk）= 按场上处于这种持续伤害的在场敌人数倍乘（0 个不回）；E2 去掉 edk（只看主目标）改 pdk 触电。
- 艾丝妲 E4“天赋的蓄能层数 ≥2 时能量恢复效率 +15%”：以前 t turn + nbk、持续 2 回合（只在回合开始看一次，原文也没写持续回合）。
  新 erbuff 字段 lnb（DB lnb，[bk, 属性, N]）= 持续判断：增益一直挂着，erOf 每次回能时看自己这组增益当时的层数 ≥N 才算。E4 改 t start、d 0、lnb ["xn","atkP",2]。
- 希儿【强化版】E6“当希儿陷入无法战斗状态时，敌方目标的【乱蝶】状态被解除”：state 也认 alv（DB alv）：状态记 alv，fatalOf 倒下时结束别人身上 by = 它、带 alv 的状态。E6【乱蝶】加 alv。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 344
F = Fix(sys.argv[1], TV, sys.argv[2])
# 希露瓦 E2
E = [e for e in F.eid(1103, 2)['eff'] if e['y'] == 'energy' and e.get('edk') == '触电']; assert len(E) == 1
e = E[0]; del e['edk']; e['pdk'] = '触电'
e['n'] = 'E2 安可！：施放攻击后，天赋对每个触电状态的敌人各造成 1 次附加伤害，每次希露瓦恢复 4 点能量（按当时在场的触电敌人数）'
F.touch(1103)
F.rep('          addEnergy(tg, v, energyUsesER(eff, tg === src));', '          addEnergy(tg, v * pdN, energyUsesER(eff, tg === src));')
F.rep('if (x.nbk) e.needBk = x.nbk;', 'if (x.nbk) e.needBk = x.nbk;\n      if (x.pdk) e.perDk = x.pdk;\n      if (x.lnb) e.liveBk = x.lnb;')
F.rep('          curWhy = `${src && src !== tg ? src.name + "：" : ""}${eff.note || "回能效果"}`;\n          const e0 = tg.e;\n',
      '          curWhy = `${src && src !== tg ? src.name + "：" : ""}${eff.note || "回能效果"}`;\n'
      '          let pdN = 1; if (eff.perDk) { const n = ENo().filter(z => (z.dots || []).some(d => !d.gone && dkIs(d.k, eff.perDk))).length; if (!n) continue; pdN = n; }   // 按处于这种持续伤害的在场敌人数（希露瓦 E2，tv 344）\n'
      '          const e0 = tg.e;\n')
# 艾丝妲 E4
E = [e for e in F.eid(1009, 4)['eff'] if e['y'] == 'erbuff' and e.get('nbk')]; assert len(E) == 1
e = E[0]; del e['nbk']; e.update({'t': 'start', 'd': 0, 'lnb': ['xn', 'atkP', 2], 'bk': 'e4'})
e['n'] = 'E4 极光显现之时：天赋的蓄能层数 ≥2 时，艾丝妲的能量恢复效率 +15%（每次回能时按当时的层数判断）'
F.touch(1009)
F.rep('  const erOf = u => eCfg(u).er + (u.buffs || []).filter(b => b.kind === "er").reduce((s, b) => s + b.v, 0);',
      '  let T0cur = null;   // 正在模拟的 TEAM0（全队增益），erOf 在 simulate 外面要用\n'
      '  const lnbOk = (u, nb) => { const k = u.id + ":" + nb[0] + (nb[1] === "spd" ? "" : ":d" + nb[1]), b = (u.buffs || []).find(z => z.key === k) || (T0cur ? T0cur.buffs.find(z => z.key === k + ":all") : null); return !!b && (b.n || 1) >= num(nb[2]); };   // 持续判断：自己这组增益当时至少 N 层；全队增益挂在 TEAM0（tv 344）\n'
      '  const erOf = u => eCfg(u).er + (u.buffs || []).filter(b => b.kind === "er" && (!b.lnb || lnbOk(u, b.lnb))).reduce((s, b) => s + b.v, 0);')
F.rep('          tg.buffs.push({ key, kind: "er", src: src ? src.id : null, v: (v + ovx) * n, n, expire: expireAt(src, dur) });',
      '          tg.buffs.push({ key, kind: "er", src: src ? src.id : null, v: (v + ovx) * n, n, expire: expireAt(src, dur), lnb: Array.isArray(eff.liveBk) ? eff.liveBk : undefined });')
F.rep('    const TEAM0 = { id: "_team", name: "我方全体", kind: "ally", buffs: [] };', '    const TEAM0 = { id: "_team", name: "我方全体", kind: "ally", buffs: [] }; T0cur = TEAM0;')
# 希儿 E6 乱蝶 alv
E = [e for e in F.eid(1102, 6)['eff'] if e['y'] == 'state' and e.get('sn') == '乱蝶']; assert len(E) == 1
E[0]['alv'] = 1; E[0]['n'] = 'E6：终结技使目标陷入【乱蝶】，持续 3 回合（希儿倒下时解除）'
F.touch(1102)
F.rep('tick: eff.stTick === "start" ? "start" : eff.stTick === "src" && src ? "src" : eff.stTick === "any" ? "any" : "end", by: src ? src.id : null, bornT: turnSeq };',
      'tick: eff.stTick === "start" ? "start" : eff.stTick === "src" && src ? "src" : eff.stTick === "any" ? "any" : "end", by: src ? src.id : null, bornT: turnSeq, alv: eff.alv ? 1 : undefined };')
F.rep('      for (const k of Object.keys(tg.st || {})) endSt(tg, k);   // 它身上的状态结束（符玄【穷观阵】和跟着它的【鉴知】）\n',
      '      for (const k of Object.keys(tg.st || {})) endSt(tg, k);   // 它身上的状态结束（符玄【穷观阵】和跟着它的【鉴知】）\n'
      '      for (const z of U) if (z !== tg && z.st) for (const [k, s] of Object.entries(z.st)) if (s && s.alv && s.by === tg.id) { endSt(z, k); addLog(`${tg.name} 倒下：${z.name} 的【${k}】解除`, false, tg.color); }   // 施加者倒下时解除的状态（希儿 E6【乱蝶】，tv 344）\n')
log = """<li><b>2026-12-14（差异清单第 206 批）：tv 344（tools/fix344.py）</b>。① <b>希露瓦 2 魂</b>：天赋对每个触电状态的敌人各造成一次附加伤害，每次回 4 点能量——现在按当时在场的触电敌人数回能（3 个都触电回 12），以前只看主目标、每次攻击最多 4 点。② <b>艾丝妲 4 魂</b>“蓄能层数 ≥2 时能量恢复效率 +15%”改成每次回能时按当时的层数判断（以前的写法只在回合开始看一次，而且蓄能是挂在“我方全体”上的，那条判断找不到，实际上从来没生效过；原文也没写“持续 2 回合”）。③ <b>希儿【强化版】6 魂</b>：希儿倒下时敌人身上的【乱蝶】解除（只在开了“敌人伤害”时有差别）。<b>对已有配置</b>：希露瓦 2 魂、艾丝妲 4 魂的卡能量会变多，开大可能提前；穿上这几个星魂的卡重建星魂效果。</li>"""
record = "2026-12-14（差异清单第 206 批）：tv 344（tools/fix344.py）。energy pdk、erbuff lnb、state alv。"
F.finish('差异清单第 206 批（希露瓦 E2 / 艾丝妲 E4 / 希儿 E6）', log, record)
print('done', TV)
