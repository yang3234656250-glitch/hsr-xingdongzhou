"""tv 205（2026-12-03）：差异清单第 79 批
大黑塔天赋（140104）“敌方目标离场或被任意单位消灭后，【解读】会被转移，优先转移到精英级别及以上的目标”：
以前 killEnemy 不动 en.jd，被消灭敌人的层数直接没了。现在 killEnemy 里（队里有大黑塔、这个敌人有【解读】时）
把层数加到另一个在场敌人身上（模板等级 B / L / E 的优先，同级按敌人卡顺序），不超过上限，不算新获得（【谜底】不加），写日志。
没有别的在场敌人时层数作废。没写“离场”（页面敌人只有被消灭这一种离场）。

用法：python3 tools/fix205.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 205
F = Fix(sys.argv[1], TV, sys.argv[2])
S = json.load(open(os.path.join(sys.argv[2], 'character_skills.json'), encoding='utf-8'))
assert '敌方目标离场或被任意单位消灭后，【解读】会被转移，优先转移到精英级别及以上的目标' in S['140104']['desc']
F.rep('      if (en.xqOn && !U.some(z => z.xqOn && !z.gone)) xqAt = null;',
      '      if (HT && num(en.jd) > 0) {   // 大黑塔天赋：被消灭后【解读】转移，优先精英级别及以上（tv 205）\n'
      '        const L = U.filter(z => z.kind === "enemy" && !z.gone && z !== en && !z.noAct), big = z => { const m = monOf(z); return !!(m && ["B", "L", "E"].includes(m.r)); }, to = L.find(big) || L[0];\n'
      '        if (to) { const n0 = num(en.jd); to.jd = Math.min(num(JDX.max) || 42, num(to.jd) + n0); addLog(`大黑塔【解读】：${en.name} 被消灭，${n0} 层转移到 ${to.name}（现在 ${to.jd} 层）`, false, HT.color); }\n'
      '        en.jd = 0;\n'
      '      }\n'
      '      if (en.xqOn && !U.some(z => z.xqOn && !z.gone)) xqAt = null;')
log = """<li><b>2026-12-03（差异清单第 79 批）：tv 205（tools/fix205.py）</b>。大黑塔天赋“敌方目标被消灭后【解读】转移，优先转移到精英级别及以上的目标”：开了“我方伤害扣敌人生命值”时，被消灭敌人身上的【解读】层数加到另一个在场敌人身上（精英 / 首领优先），写一行日志；以前直接没了。<b>对已有配置</b>：只在开了扣敌人生命值、有敌人被消灭时影响大黑塔强化战技的伤害。</li>"""
record = """2026-12-03（差异清单第 79 批）：tv 205（tools/fix205.py）。大黑塔解读被消灭时转移。"""
F.finish('差异清单第 79 批（大黑塔解读转移）', log, record)
print('done tv', TV)
