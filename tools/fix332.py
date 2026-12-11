"""tv 332（2026-12-11）：差异清单第 200 批（位面饰品条件按战斗中实际判断）
- 谧宁拾骨地（319）2 件“当装备者的生命上限大于等于 5000 点时”：两条暴伤加 ec.mhp 5000（出手时按装备者当前生命上限 hpNow，含战斗中的生命上限增益；忆灵那份也按装备者）。
- 沉欢醉饮的海隅（322）2 件“当装备者的攻击力大于等于 2400 / 3600 时”：去掉 mat（卡片面板攻击力，进战时判断一次），改 ec.matB（出手时按战斗中的攻击力 = 面板 + 基础 × 攻击力% 增益 + 固定攻击力增益，同 srcBt）。
- 妖精织梦的乐园（321）2 件“队伍中当前在场的我方目标数量不等于 4 时，每多 / 少 1 名我方目标，使装备者及其忆灵造成的伤害提高 9% / 12%，最多叠加 4 / 3 层”：
  ec.pty [9, 12, 4, 3]：出手时数在场的我方目标（角色 + 召唤物 / 忆灵，不算倒计时、界外的德谬歌），v 1 × 档位；默认开，另加忆灵那份（smOn + smm）。
- 永恒之地翁法罗斯（323）2 件还剩的“之后才登场的忆灵 / 召唤物没有这个加速”：新触发 aSmOn（我方任意召唤物 / 忆灵登场时，队友触发，事件对象 = 登场的那个；summonOn 里 smOn 之后 teamFire），
  加一条 t aSmOn aw all tg evt 同组（r323、nsg、si in）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 332
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
E = R[319]['p2']['eff']; assert len(E) == 2
E[0]['n'] = '2件：生命上限 ≥5000 时装备者暴击伤害 +28%（出手时按装备者当前的生命上限）'; E[0]['ec'] = {'mhp': 5000}
E[1]['n'] = '2件：同上，装备者的忆灵（按装备者的生命上限）'; E[1]['ec'] = {'mhp': 5000}
E = R[322]['p2']['eff']; assert len(E) == 2
for e, a in zip(E, (2400, 3600)):
    assert e['mat'] == a; del e['mat']; e['ec'] = {'matB': a}
E[0]['n'] = '2件：攻击力 ≥2400 时造成的持续伤害额外提高 12%（出手时按战斗中的攻击力）'
E[1]['n'] = '2件：攻击力 ≥3600 时再提高 12%（共 24%，出手时按战斗中的攻击力）'
E = R[321]['p2']['eff']; assert len(E) == 1
R[321]['p2']['eff'] = [
    {"y": "dbuf", "t": "start", "tg": "self", "m": "dmg", "v": 1, "d": 0, "bk": "r", "ec": {"pty": [9, 12, 4, 3]}, "n": "2件：在场的我方目标（含召唤物 / 忆灵）多于 4 名时每多 1 名伤害 +9%（最多 4 层）、少于 4 名时每少 1 名 +12%（最多 3 层），出手时按当时人数"},
    {"y": "dbuf", "t": "smOn", "tg": "sm", "smm": 1, "m": "dmg", "v": 1, "d": 0, "bk": "r", "ec": {"pty": [9, 12, 4, 3]}, "n": "2件：同上，装备者的忆灵"}]
E = R[323]['p2']['eff']; assert len(E) == 2
E.insert(1, {"y": "spd", "t": "aSmOn", "aw": "all", "tg": "evt", "v": 8, "m": "pct", "d": 0, "bk": "r323", "si": "in", "nsg": 1, "n": "2件：之后登场的我方召唤物 / 忆灵也获得这个加速（装备者的忆灵在场时）"})
# 引擎
F.rep('      if (c.pcd != null && num(u.cd, 50) < num(c.pcd) - 1e-9) return 0;\n',
      '      if (c.pcd != null && num(u.cd, 50) < num(c.pcd) - 1e-9) return 0;\n'
      '      if (c.mhp != null && num(hpNow(ownerOf(u) || u)) < num(c.mhp) - 1e-9) return 0;   // 装备者当前生命上限 ≥N（谧宁拾骨地，tv 332）\n'
      '      if (c.matB != null && !ecAtkG) { ecAtkG = 1; try { const o = ownerOf(u) || u, sn = dbSnap(o), a = num(statVal(o, "atk")) + num(statVal(o, "atkB")) * dsum(sn, "atkP", "") / 100 + dsum(sn, "atkF", ""); if (a < num(c.matB) - 1e-9) return 0; } finally { ecAtkG = 0; } }   // 战斗中的攻击力 ≥N（沉欢醉饮的海隅，tv 332）\n'
      '      if (Array.isArray(c.pty)) { const n = U.filter(z => z.kind === "ally" && !z.gone && !(z.sm && (z.sm.cd || (smDef(z) || {}).ow))).length, k = n > 4 ? num(c.pty[0]) * Math.min(num(c.pty[2]), n - 4) : n < 4 ? num(c.pty[1]) * Math.min(num(c.pty[3]), 4 - n) : 0; if (!(k > 0)) return 0; f0 *= k; }   // 按在场我方目标数（妖精织梦的乐园，tv 332）\n')
F.rep('    const ecF = (b, u, en) => {', '    let ecAtkG = 0;\n    const ecF = (b, u, en) => {')
F.rep('      if (!was && o) { const prev = evTarget; evTarget = u; try { for (const e of fx(o, "smOn")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key)) && (!e.smMem || u.sm.mem)) apply(e, o, o.color); } finally { evTarget = prev; } }\n',
      '      if (!was && o) { const prev = evTarget; evTarget = u; try { for (const e of fx(o, "smOn")) if ((!e.smOnly || [].concat(e.smOnly).includes(u.sm.key)) && (!e.smMem || u.sm.mem)) apply(e, o, o.color); } finally { evTarget = prev; } }\n'
      '      if (!was && o && !u.sm.cd) teamFire("aSmOn", u);   // 我方任意召唤物 / 忆灵登场（tv 332）\n')
F.rep('const TEAMT = ["ally", ', 'const TEAMT = ["aSmOn", "ally", ')
F.rep('["dbfAdd", "我方对敌人施加负面效果后"]', '["dbfAdd", "我方对敌人施加负面效果后"], ["aSmOn", "我方召唤物 / 忆灵登场时"]', 2)
log = """<li><b>2026-12-11（差异清单第 200 批）：tv 332（tools/fix332.py）</b>。位面饰品的条件改成出手时按战斗里的实际情况判断：<b>谧宁拾骨地</b>“生命上限 ≥5000”按装备者当时的生命上限（以前直接算满足）；<b>沉欢醉饮的海隅</b>“攻击力 ≥2400 / 3600”按战斗中的攻击力（以前按卡片面板、进战时判断一次）；<b>妖精织梦的乐园</b>按当时在场的我方目标数（含召唤物 / 忆灵）：多于 4 名每多 1 名 +9%（最多 4 层）、少于 4 名每少 1 名 +12%（最多 3 层），装备者的忆灵也有（以前是一条按 5 名写的 9%、默认关）；<b>永恒之地翁法罗斯</b>之后才登场的召唤物 / 忆灵也拿到 8% 加速（新触发“我方召唤物 / 忆灵登场时”）。<b>对已有配置</b>：穿这四套的卡重建位面饰品效果；翁法罗斯会影响后登场召唤物的行动，其余只影响伤害。</li>"""
record = "2026-12-11（差异清单第 200 批）：tv 332（tools/fix332.py）。ec mhp / matB / pty；新触发 aSmOn；319 / 321 / 322 / 323。"
F.finish('差异清单第 200 批（位面饰品条件按战斗中判断）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, a0[:-1] + ' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; if (![319, 321, 322, 323].includes(+u.rP)) continue; const off = (u.effects || []).some(e => e.eq === "rP" && e.off); applyEquip(u); if (off && +u.rP !== 321) for (const e of u.effects) if (e.eq === "rP") e.off = true; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
