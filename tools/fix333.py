"""tv 333（2026-12-11）：差异清单第 201 批
- 大丽花天赋“进入战斗时……使自身和另一位开战的队友共同成为【共舞者】。每当场上不存在另一位【共舞者】时，使自身和击破特攻最高的队友共同成为【共舞者】”：
  以前另一位【共舞者】是模板里的 $ally（默认第一个队友，换人要手动改）。新目标 dlp：开战时 = 开怪的队友（选了开怪秘技的角色；勾了“主动攻击进入战斗”时没有就算第 1 个角色），
  都没有就按击破特攻最高（beOf，战斗中的击破特攻）；那位倒下时（fatalOf）重新选击破特攻最高的队友，并对新的人重放大丽花 start 里目标是 dlp 的效果（【共舞者】状态、超击破）。
"""
import sys, os, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 333
F = Fix(sys.argv[1], TV, sys.argv[2])
c = F.C[1321]; new = copy.deepcopy(c['eff']); ren = {}
for e in new:
    if e.get('tg') == '$ally':
        o = e['n']; e['tg'] = 'dlp'
        if e['y'] == 'state':
            e['n'] = '天赋：使自身和另一位开战的队友共同成为【共舞者】（开怪的队友，没有就按击破特攻最高；那位倒下时换成击破特攻最高的队友）'
        else:
            e['n'] = '天赋：【共舞者】（另一位，跟着【共舞者】自动选）攻击弱点击破状态的敌人后，把削韧值转化为 1 次 60%（5 魂 66%）的超击破伤害'
        ren[o] = e['n']
assert len(ren) == 2, ren
F.rebuild(1321, new, rename=ren)
F.rep('      if (target === "a1") { const a = U.find(u => u.kind === "ally" && !u.sm && !u.gone); return a ? [a] : []; }   // 队伍里的第一位角色\n',
      '      if (target === "a1") { const a = U.find(u => u.kind === "ally" && !u.sm && !u.gone); return a ? [a] : []; }   // 队伍里的第一位角色\n'
      '      if (target === "dlp") { const a = dlPart(src); return a ? [a] : []; }   // 大丽花的另一位【共舞者】（tv 333）\n')
F.rep('    const resolve = (target, src) => {\n',
      '    const dlPart = src => {   // 大丽花另一位【共舞者】：开战时 = 开怪的队友，没有 / 之后重选 = 击破特攻最高的队友（tv 333）\n'
      '      if (!src) return null; const cur = src.dlP ? byId[src.dlP] : null; if (cur && !cur.gone) return cur;\n'
      '      const C = U.filter(z => z.kind === "ally" && !z.sm && !z.gone && z !== src); if (!C.length) return null;\n'
      '      let p = null; if (!src.dlP0) { const op = openerId(U) || (S.dg && S.dg.oAtk ? (C[0] && U.find(z => z.kind === "ally" && !z.sm && !z.gone) || {}).id : null); p = C.find(z => z.id === op) || null; }\n'
      '      if (!p) p = C.reduce((a, z) => beOf(z) > beOf(a) + 1e-9 ? z : a, C[0]);\n'
      '      src.dlP = p.id; src.dlP0 = 1; return p; };\n'
      '    const resolve = (target, src) => {\n')
F.rep('      for (const z of U) if (z.sm && z.sm.owner === tg.id && !z.gone) summonOff(z);\n    };\n    const bgUse = [];',
      '      for (const z of U) if (z.sm && z.sm.owner === tg.id && !z.gone) summonOff(z);\n'
      '      for (const d of U) if (d.dlP === tg.id && !d.gone) { d.dlP = null; const p = dlPart(d); if (p) { addLog(`${d.name} 天赋：场上不存在另一位【共舞者】，${p.name}（击破特攻最高）成为【共舞者】`, false, d.color); for (const e of fx(d, "start")) if (e.target === "dlp") apply(e, d, d.color); } }   // 大丽花换【共舞者】（tv 333）\n'
      '    };\n    const bgUse = [];')
log = """<li><b>2026-12-11（差异清单第 201 批）：tv 333（tools/fix333.py）</b>。大丽花天赋【共舞者】按原文自动选人：开战时是开怪的队友（选了开怪秘技的角色；勾了“主动攻击进入战斗”时没有就是队伍第 1 个角色），都没有就是击破特攻最高的队友；那位倒下时自动换成击破特攻最高的队友（【共舞者】状态和超击破一起给新的人）。以前默认是第一个队友、要手动改效果目标。<b>对已有配置</b>：大丽花卡上这两条的目标改成自动（手动改过的也换成自动），【共舞者】可能换人，追加攻击时机和伤害跟着变。</li>"""
record = "2026-12-11（差异清单第 201 批）：tv 333（tools/fix333.py）。大丽花【共舞者】目标 dlp。"
F.finish('差异清单第 201 批（大丽花共舞者自动选人）', log, record)
print('done', TV)
