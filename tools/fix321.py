"""tv 321（2026-12-09）：差异清单第 191 批
- 凯歌祝捷的英豪（123）4 件：“装备者的忆灵攻击时，装备者和忆灵的暴击伤害提高 30%，持续 2 回合”：两条 dbuf 从 t smTurn（忆灵回合开始时，不攻击也给）
  改成 t atk aw sm（自己的忆灵施放攻击时，含回合外的攻击；不攻击的行动不给）。
  新 DB 字段 an → e.atkNow：atk 触发时给的伤害增益这次攻击就吃（atkAct 里 teamFire 后对 curRec 重记 reSnap）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 321
F = Fix(sys.argv[1], TV, sys.argv[2])
R = {r['id']: r for r in F.DB['relics']}
E = [e for e in R[123]['p4']['eff'] if e['y'] == 'dbuf']; assert len(E) == 2
for e in E:
    assert e['t'] == 'smTurn'
    e['t'] = 'atk'; e['aw'] = 'sm'; e['an'] = 1
    e['n'] = e['n'].replace('（按忆灵行动算）', '（忆灵施放攻击时，不攻击的行动不算）')
F.rep('if (x.nsa) e.nsAs = 1;', 'if (x.nsa) e.nsAs = 1; if (x.an) e.atkNow = 1;')
F.rep('      if (eff.type === "info" || eff.type === "swr") return;   // 只说明的行（不参与计算）；银狼规则行由 syncSw 读\n',
      '      if (eff.type === "info" || eff.type === "swr") return;   // 只说明的行（不参与计算）；银狼规则行由 syncSw 读\n      if (eff.atkNow) atkNowF = 1;   // “攻击时”给的伤害增益：这次攻击也吃（atkAct 里重记伤害快照，tv 321）\n')
F.rep('teamFire("atk", who, fromFua ? e => !e.nf : null);', 'atkNowF = 0; teamFire("atk", who, fromFua ? e => !e.nf : null); if (atkNowF && curRec && curRec.uid === who.id) reSnap(curRec, who); atkNowF = 0;')
F.rep('    let curRec = null;\n', '    let curRec = null, atkNowF = 0;\n')
log = """<li><b>2026-12-09（差异清单第 191 批）：tv 321（tools/fix321.py）</b>。凯歌祝捷的英豪 4 件：暴击伤害 +30% 改成装备者的忆灵<b>施放攻击时</b>才给（以前忆灵每个回合开始都给，忆灵只治疗 / 对我方施放时也算，回合外的攻击反而不算）。<b>对已有配置</b>：穿这套遗器的伤害可能变。</li>"""
record = "2026-12-09（差异清单第 191 批）：tv 321（tools/fix321.py）。凯歌祝捷的英豪 4 件改 t atk aw sm。"
F.finish('差异清单第 191 批（凯歌祝捷的英豪）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && u.r4 && +u.rA === 123) applyEquip(u); }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
