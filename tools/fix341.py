"""tv 341（2026-12-12，差异清单第 203 批：击破两条 + 椒丘炙香）
1. 弱点击破的【纠缠】叠层：官方状态说明（StatusConfig 30020026 / 30020027，TextMapCHS 8020714720521070414）
   “纠缠状态下的目标每次受到攻击后，都会使该附加伤害提高，该效果最多叠加5层”。
   doBreak 挂纠缠时 1 层、stm（倍率 × 层数）、上限 5；atkAct 里攻击前已经处于纠缠状态、这次被击中（hitEns）的敌人，攻击结算后 +1 层。
   打出击破的那次攻击不加层（纠缠是这次攻击里才挂上的）。每层提高多少官方没写数值：按 Fandom Toughness 页“Applies 1 stack when the
   Entangled target is hit (Max 5 Stacks)”和通用的击破伤害公式（0.6 × 层数 × 等级系数 × 韧性系数），即每层 = 1 层的量。
2. 冰属性冻结的回合不恢复韧性：官方教学（TextMapCHS 7289054123983265064）“冻结状态解除后，弱点击破状态仍会继续维持，直到下一次行动开始”。
   敌方回合开始时被冻结（这回合跳过）就不恢复韧性、不清【云火昭】，留到解冻后真正行动的回合开始；【残梅绽】（尝试从弱点击破恢复时）同样等到那时。
3. 椒丘行迹炙香：t eIn tg evt ns 椒丘结界，先 m syn（按场上最高层数）再 m new（都没有时 1 层）；基础两条 xe 2，E2 里放 480% 的同 bk 版本；FIX 只 add 这两条。
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 341
F = Fix(sys.argv[1], TV, sys.argv[2])
# 1. 纠缠叠层
F.rep('dot("纠缠", 60 * tm, 1); extra = `，纠缠：行动再延后 ${fmt(d, 1)}%`; }',
      'dot("纠缠", 60 * tm, 1); { const z = en.dots[en.dots.length - 1]; z.stm = true; z.cap = 5; } extra = `，纠缠：行动再延后 ${fmt(d, 1)}%`; }   // 纠缠：附加伤害 × 层数，受到攻击 +1 层、最多 5 层（tv 341）')
F.rep('nxUse(who, fromFua ? "f" : ACT2K[act] || "m"); lastCut = 0; toughHit(who, fromFua ? "f" : ACT2K[act]);',
      'nxUse(who, fromFua ? "f" : ACT2K[act] || "m"); lastCut = 0; const tgE = who && who.kind === "ally" && U.some(z => z.kind === "enemy" && !z.gone && (z.dots || []).some(d => d.k === "纠缠" && d.stat === "brk")) ? hitEns().filter(z => (z.dots || []).some(d => d.k === "纠缠" && d.stat === "brk")) : null; toughHit(who, fromFua ? "f" : ACT2K[act]);')
F.rep('if (ctE && ctE.length) ctrHit(who, ctE);',
      'if (ctE && ctE.length) ctrHit(who, ctE); if (tgE) tglUp(tgE, who);')
F.rep('    let ctrD = 0;   // 敌人【反击状态】',
      '    const tglUp = (ens, who) => { for (const en of ens) for (const d of (en.dots || [])) if (d.k === "纠缠" && d.stat === "brk" && !en.gone && d.n < 5) { d.n++; marks.push({ t, uid: en.id, label: "纠缠 " + d.n + " 层", color: who.color, from: who.name }); } };   // 弱点击破的【纠缠】：纠缠状态下每次受到攻击后附加伤害提高，最多 5 层（tv 341）\n'
      '    let ctrD = 0;   // 敌人【反击状态】')
# 2. 冻结回合不恢复韧性
F.rep('if (actor.kind === "enemy" && actor.broken && actor.cmz && !actor.cmzUsed && byId[actor.cmz]) {',
      'if (actor.kind === "enemy" && actor.broken && !actor.frozen && actor.cmz && !actor.cmzUsed && byId[actor.cmz]) {')
F.rep('        if (actor.broken) { actor.broken = false; actor.yh = 0; actor.cmzUsed = false; actor.cmz = null; actor.tcur = toughMax(actor); marks.push({ t, uid: actor.id, label: "韧性恢复", color: actor.color, from: actor.name }); syncAw(); }',
      '        if (actor.broken && !actor.frozen) { actor.broken = false; actor.yh = 0; actor.cmzUsed = false; actor.cmz = null; actor.tcur = toughMax(actor); marks.push({ t, uid: actor.id, label: "韧性恢复", color: actor.color, from: actor.name }); syncAw(); }   // 冻结跳过的回合不恢复：弱点击破状态维持到解冻后下一次行动开始（官方教学，tv 341）')
F.rep('addLog(`${actor.name} 被冻结：跳过这个回合，之后行动提前 50%`, false, actor.color); }',
      'addLog(`${actor.name} 被冻结：跳过这个回合，之后行动提前 50%${actor.broken ? "（弱点击破状态维持到下一次行动开始）" : ""}`, false, actor.color); }')
# 3. 椒丘 行迹炙香（差异清单三、椒丘）
F.hast(1218, '炙香', '结界存在时，敌方目标进入战斗时，会被施加【烬煨】，层数与结界展开期间【烬煨】层数最高者相同，最低为#1[i]层。')
C = F.C[1218]
i = next(k for k, e in enumerate(C['eff']) if e.get('t') == 'eturn' and e.get('dk') == '烬煨') + 1
base = {"y": "dot", "dk": "烬煨", "v": 180.0, "lv": [5, 198.0], "d": 2, "bk": "jwd", "st": 5, "ste": [6, 9], "t": "eIn", "tg": "evt", "ns": "椒丘结界"}
N1 = "行迹炙香：结界存在时，敌方目标进入战斗时被施加【烬煨】，层数与场上【烬煨】层数最高者相同"
N2 = "行迹炙香：（接上一条）场上都没有【烬煨】时最低施加 1 层"
C['eff'][i:i] = [dict(base, xe=2, m="syn", n=N1), dict(base, xe=2, m="new", n=N2)]
e2 = F.eid(1218, 2)
e2['eff'] += [dict(base, v=480.0, lv=[5, 498.0], m="syn", n="E2：炙香统一层数时挂上的【烬煨】倍率 +300%"), dict(base, v=480.0, lv=[5, 498.0], m="new", n="E2：炙香最低 1 层时挂上的【烬煨】倍率 +300%")]
C['notes'] = ['E6“敌方目标被消灭时，其持有的【烬煨】会叠加给场上存活的【烬煨】层数最低的敌人”没做（只在开了“我方伤害扣敌人生命值”时有敌人被消灭）']
F.FIX['1218']['add'] += [N1, N2]
log = """<li><b>2026-12-12：tv 341（tools/fix341.py，差异清单第 203 批：击破两条）</b>。① <b>弱点击破的【纠缠】会叠层了</b>：官方状态说明“纠缠状态下的目标每次受到攻击后，都会使该附加伤害提高，该效果最多叠加5层”。击破时 1 层，之后它每受到我方一次攻击（含追加攻击、召唤物 / 忆灵的攻击；打出击破的那次不算）+1 层、最多 5 层，回合开始时的量子附加伤害 = 1 层的量 × 层数，行动轴标“纠缠 N 层”。每层提高多少官方没写，按资料站 Fandom（Toughness 页：“Applies 1 stack when the Entangled target is hit (Max 5 Stacks)”）和通用的击破伤害公式 0.6 × 层数。② <b>冰属性冻结的回合不再恢复韧性</b>：官方教学“冻结状态解除后，弱点击破状态仍会继续维持，直到下一次行动开始”。以前敌人在被冻结跳过的那个回合开始时就恢复了韧性，现在弱点击破状态维持到解冻后（行动提前 50%）真正行动的回合开始；【残梅绽】“尝试从弱点击破恢复时”也等到那时。<b>对已有配置</b>：没有敌人卡、没有量子 / 冰击破时不变；有冰属性击破的配置，冻结后到下次行动前敌人仍处于破韧（韧性区不 ×0.9、超击破、“对弱点击破状态的目标”类增益），不能被再次击破，开了扣血时消灭时间可能变；纠缠只影响伤害数字。③ <b>椒丘行迹炙香</b>（原文“结界存在时，敌方目标进入战斗时，会被施加【烬煨】，层数与结界展开期间【烬煨】层数最高者相同，最低为1层”）：结界期间敌人登场 / 重新登场（eIn）时按场上【烬煨】最高层数挂上，都没有时 1 层（E2 倍率另算）；已有的椒丘卡迁移时补上这两条。只在战斗中有敌人登场时生效。</li>"""
record = "2026-12-12：tv 341（tools/fix341.py）。纠缠叠层（受到攻击 +1，最多 5）；冻结跳过的回合不恢复韧性；椒丘炙香。"
F.finish('纠缠叠层、冻结回合不恢复韧性、椒丘炙香', log, record)
print('done', TV)
