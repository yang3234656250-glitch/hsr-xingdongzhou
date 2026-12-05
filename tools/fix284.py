"""tv 284（2026-12-05）：差异清单第 158 批（光锥 4 条，都影响行动轴）
- 记忆中的模样（21004）“装备者施放攻击后，额外恢复 #2 点能量，该效果单个回合内不可重复触发”：以前 t turn o xturn（每个自己的回合开始都给，不管有没有攻击；DB 的 atk: 1 没有映射），
  改 t atk aw self + ptn（任意单位的一个回合里最多 1 次：在别人回合里打出的追加攻击 / 终结技也算）。
- 轮契（20012）“使装备者施放攻击或受到攻击后，额外恢复 #1 点能量，该效果单个回合内不可重复触发”：以前 3 条都开着（每回合开始 +v、攻击后 ac 1、受到攻击后不限次），
  改成 2 条：t atk aw self、t hit2，都带 ptn + 新字段 ptk（perTk，同一个键的几条效果共用“一个回合 1 次”）。
- 灵钥（20013）“使装备者施放战技后额外恢复 #1 点能量，该效果单个回合内不可重复触发”：以前 t turn 默认关，改 t skill + ptn 默认开。
- 蕃息（20015）“当装备者施放普攻后，使下一次行动提前 #1%”：以前 t turn 默认关，改 advance t basic tg self 默认开（写法同布洛妮娅天赋）。
新字段：DB 缩写 ptk → 效果字段 perTk：perTn 的计数键用它代替效果 id（没有就是旧行为）。

用法：python3 tools/fix284.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 284
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))
col = lambda lid, k, m=1: [round(R[lid]['params'][i][k] * m, 4) for i in range(5)]
assert '装备者施放攻击后，额外恢复#2[i]点能量，该效果单个回合内不可重复触发' in R['21004']['desc']
assert '使装备者施放攻击或受到攻击后，额外恢复#1[i]点能量，该效果单个回合内不可重复触发' in R['20012']['desc']
assert '使装备者施放战技后额外恢复#1[i]点能量，该效果单个回合内不可重复触发' in R['20013']['desc']
assert '当装备者施放普攻后，使下一次行动提前#1[i]%' in R['20015']['desc']
L = {l['id']: l for l in F.DB['lcs']}
v21004, v20012, v20013, v20015 = col('21004', 1), col('20012', 0), col('20013', 0), col('20015', 0, 100)
assert v21004 == [4, 5, 6, 7, 8] and v20012 == [4, 5, 6, 7, 8] and v20013 == [8, 9, 10, 11, 12] and v20015 == [12, 14, 16, 18, 20]

assert len(L[21004]['eff']) == 1 and L[21004]['eff'][0]['t'] == 'turn'
L[21004]['eff'] = [{'y': 'energy', 'm': 'er', 't': 'atk', 'aw': 'self', 'tg': 'self', 'v': v21004, 'ptn': 1,
                    'n': '老相片：施放攻击后额外恢复能量（单个回合内不可重复触发：任意单位的一个回合里 1 次）'}]
assert len(L[20012]['eff']) == 3
L[20012]['eff'] = [
    {'y': 'energy', 'm': 'er', 't': 'atk', 'aw': 'self', 'tg': 'self', 'v': v20012, 'ptn': 1, 'ptk': 'lq',
     'n': '速决：施放攻击后额外恢复能量（和受到攻击后合计，单个回合内 1 次）'},
    {'y': 'energy', 'm': 'er', 't': 'hit2', 'tg': 'self', 'v': v20012, 'ptn': 1, 'ptk': 'lq',
     'n': '速决：受到攻击后额外恢复能量（和施放攻击后合计，单个回合内 1 次）'}]
assert len(L[20013]['eff']) == 1 and L[20013]['eff'][0]['t'] == 'turn'
L[20013]['eff'] = [{'y': 'energy', 'm': 'er', 't': 'skill', 'tg': 'self', 'v': v20013, 'ptn': 1,
                    'n': '顿悟：施放战技后额外恢复能量（单个回合内不可重复触发）'}]
assert len(L[20015]['eff']) == 1 and L[20015]['eff'][0]['t'] == 'turn'
L[20015]['eff'] = [{'y': 'advance', 't': 'basic', 'tg': 'self', 'v': v20015,
                    'n': '丰饶民：施放普攻后下一次行动提前'}]

F.rep('      if (x.ptn) e.perTn = true;    // 任意单位的每个回合（含额外回合）最多触发一次\n',
      '      if (x.ptn) e.perTn = true;    // 任意单位的每个回合（含额外回合）最多触发一次\n'
      '      if (x.ptk) e.perTk = x.ptk;   // perTn 的计数键（同键的几条效果共用“一个回合 1 次”，轮契，tv 284）\n')
F.rep('if (eff.perTn) { const k = (src ? src.id : "ev") + ":tn:" + eff.id;',
      'if (eff.perTn) { const k = (src ? src.id : "ev") + ":tn:" + (eff.perTk || eff.id);')

log = """<li><b>2026-12-05（差异清单第 158 批）：tv 284（tools/fix284.py）</b>。光锥能量 / 拉条按官方原文：① 记忆中的模样“施放攻击后额外恢复 4～8 点能量，单个回合内不可重复触发”：以前每个自己的回合开始都给（不管有没有攻击），改成攻击后、任意单位的一个回合里 1 次（别人回合里打出的追加攻击 / 终结技也算）；② 轮契“施放攻击或受到攻击后额外恢复 4～8 点能量，单个回合内不可重复触发”：以前 3 条都开着（回合开始 + 攻击后 + 受到攻击后，会叠加），改成攻击后 / 受到攻击后两条合计一个回合 1 次（新字段 perTk：共用计数键）；③ 灵钥“施放战技后额外恢复 8～12 点能量”：以前每回合、默认关，改成施放战技时、默认开；④ 蕃息“施放普攻后下一次行动提前 12%～20%”：以前每回合、默认关，改成施放普攻时、默认开。<b>对已有配置</b>：装了这 4 把光锥的角色能量 / 行动顺序会变（灵钥、蕃息以前不生效，现在生效；轮契不再每回合多给 4～8；记忆中的模样不攻击的回合不再回能）。</li>"""
record = """2026-12-05（差异清单第 158 批）：tv 284（tools/fix284.py）。记忆中的模样 atk + ptn；轮契 atk / hit2 + ptk 共用；灵钥 skill；蕃息 basic advance。"""
F.finish('差异清单第 158 批（记忆中的模样、轮契、灵钥、蕃息）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && [21004, 20012, 20013, 20015].includes(+u.lc)) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
