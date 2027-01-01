"""tv 400（2027-01-01，差异清单第 261 批）。python3 -B tools/fix400.py index.html <官方 json 目录>
只改 3 条效果的星魂升级数值（都只影响伤害显示 / 开了敌人伤害时的我方生命值，不影响行动轴）：
1. 昔涟 献予「纷争」之诗（官方 1141516“本次攻击中万敌的暴击伤害提高#1[i]%”，忆灵技 6 级 2.0、7 级 2.2；
   E3 141503 level_up_skills 含 1141516 +1）：fz200 那条补 lv [3, 220]。
2. 昔涟 献予「创世」之诗暴击率（官方 1141513“暴击率提高……等同于德谬歌暴击率的#2[i]%”，6 级 0.72、7 级 0.792；
   德谬歌暴击率里的【往昔的涟漪】= 终结技 141503 #3：10 级 0.5、12 级 0.55）：p_cs2 那条 hf 36 = 72% × 50，
   3 魂应为 79.2% × 55 = 43.56 → 补 lx {flat: [36, 43.56]}（v 的 lv [3, 79.2] 原来就有）。
3. 真珠 天赋（官方 150304“我方目标当前生命值百分比小于等于#1[i]%时，受到的伤害降低#4[i]%”，10 级 0.3、12 级 0.33；
   E5 150305 level_up_skills 含 150304 +2）：zzdr 那条补 lv [5, 33]。
页面 tv 398 / 399 没有 fixTpl，fixlib.finish 找不到“// tv 399：”，这里自己插迁移（插在 // tv 397： 前面）。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 400
F = Fix(sys.argv[1], TV, sys.argv[2])


def mig(cid, pairs):
    f = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}, 'keep': 1})
    for old, n, trig in pairs:
        f['drop'].append(old); f['trig'][old] = trig; f['map'][old] = n; f['add'].append(n)


# ---------- 1. 昔涟 献予「纷争」之诗 ----------
F.has('1141516', '若万敌处于【血仇】状态，则使其自动施放1次不消耗充能的【弑神登神】，本次攻击中万敌的暴击伤害提高#')
assert [p[0] for p in F.prm('1141516')[5:7]] == [2, 2.2]
assert {'id': '1141516', 'num': 1} in F.RK['141503']['level_up_skills']
A = F.eff(1415, '献予「纷争」之诗：这一下【弑神登神】的暴击伤害 +200%')
assert A['bk'] == 'fz200' and A['v'] == 200 and 'lv' not in A and A['t'] == 'ult'
oa = A['n']
A['lv'] = [3, 220]
A['n'] = '献予「纷争」之诗：这一下【弑神登神】的暴击伤害 +200%（3 魂 220%；万敌下一次攻击后移除）'

# ---------- 2. 昔涟 献予「创世」之诗暴击率 ----------
F.has('1141513', '使开拓者•记忆的暴击率提高，提高数值等同于德谬歌暴击率的#')
assert [p[1] for p in F.prm('1141513')[5:7]] == [0.72, 0.792]
assert {'id': '1141513', 'num': 1} in F.RK['141503']['level_up_skills'] and {'id': '141503', 'num': 2} in F.RK['141503']['level_up_skills']
assert F.prm('141503', 10)[2] == 0.5 and F.prm('141503', 12)[2] == 0.55
B = F.eff(1415, '献予「创世」之诗：开拓者•记忆和迷迷暴击率 +德谬歌暴击率的 72%')
assert B['bk'] == 'p_cs2' and B['v'] == 72 and B['hf'] == 36 and B['lv'] == [3, 79.2] and 'lx' not in B
ob = B['n']
B['lx'] = {'flat': [36, 43.56]}
B['n'] = '献予「创世」之诗：开拓者•记忆和迷迷暴击率 +德谬歌暴击率的 72%（德谬歌暴击率 = 昔涟面板 + 往昔的涟漪 50%；3 魂 79.2% 和 55%）'
T = [e for e in F.C[1415]['eff'] if e.get('bk') == 'rcr']
assert len(T) == 2 and all(e['lv'] == [3, 55] for e in T)
mig(1415, [(oa, A['n'], 'ult'), (ob, B['n'], 'ult')])

# ---------- 3. 真珠 天赋减伤 ----------
F.has('150304', '我方目标当前生命值百分比小于等于#时，受到的伤害降低#')
assert F.prm('150304', 10)[3] == 0.3 and F.prm('150304', 12)[3] == 0.33
assert {'id': '150304', 'num': 2} in F.RK['150305']['level_up_skills']
D = F.eff(1503, '天赋：我方目标当前生命值 ≤50% 时受到的伤害降低 30%')
assert D['bk'] == 'zzdr' and D['v'] == 30 and 'lv' not in D
od = D['n']
D['lv'] = [5, 33]
D['n'] = '天赋：我方目标当前生命值 ≤50% 时受到的伤害降低 30%（5 魂 33%）'
mig(1503, [(od, D['n'], 'start')])

# ---------- 收尾（fixlib.finish 依赖 // tv 399： 注释，这里自己写） ----------
F.put('DB', F.DB)
s = F.s
a = s.index('  // tv 397：保留用户手选的概率结果')
s = s[:a] + (f'  // tv {TV}：第 261 批，昔涟纷争 / 创世之诗、真珠天赋减伤的星魂数值（tools/fix{TV}.py）\n'
    f'  const TPLFIX{TV} = ' + json.dumps(F.FIX, ensure_ascii=False) + ';\n'
    f'  function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}\n') + s[a:]
F.s = s
F.rep('if (s.tv >= 399) return;', 'if (s.tv >= 400) return;')
F.rep('if (!(s.tv >= 397)) fixTpl397(s); } finally { S = keep; } s.tv = 399; return; }',
      'if (!(s.tv >= 397)) fixTpl397(s); if (!(s.tv >= 400)) fixTpl400(s); } finally { S = keep; } s.tv = 400; return; }')
F.rep('    fixTpl397(s);\n    s.tv = 399;', '    fixTpl397(s);\n    fixTpl400(s);\n    s.tv = 400;')
F.rep('if (!(S.tv >= 399)) { migrateTpl(S);', 'if (!(S.tv >= 400)) { migrateTpl(S);')
log = ('<li><b>2027-01-01 · tv 400</b>（差异清单第 261 批，tools/fix400.py）按官方技能参数补 3 条星魂升级数值：'
       '① 昔涟 献予「纷争」之诗“本次攻击中万敌的暴击伤害提高”忆灵技 6 级 200%、7 级 220%（3 魂忆灵技 +1），补 3 魂 220%；'
       '② 昔涟 献予「创世」之诗暴击率“等同于德谬歌暴击率的 72%”：德谬歌暴击率里【往昔的涟漪】的 50% 在 3 魂（终结技 +2）是 55%，'
       '固定部分 36 → 79.2% × 55 = 43.56；③ 真珠天赋“生命值 ≤50% 时受到的伤害降低 30%”5 魂（天赋 +2）33%。'
       '前两条只影响伤害显示，第三条只在开了敌人伤害时影响我方生命值。旧配置：这 3 条效果的开关保留，按当前星魂换成对应数值；行动轴不变。</li>')
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = F.s.index(ul, F.s.index('<details id="changelog">')) + len(ul)
F.s = F.s[:i] + log + '\n' + F.s[i:]
head = '<!-- 校对记录（每日任务按此挑选最久未校对的项目）\n'
i = F.s.index(head) + len(head)
F.s = F.s[:i] + '2027-01-01 tv 400（tools/fix400.py）昔涟纷争 / 创世之诗 3 魂、真珠天赋减伤 5 魂数值。\n' + F.s[i:]
crlf = '\r\n' in open(F.P, encoding='utf-8', newline='').read(200000)
open(F.P, 'w', encoding='utf-8', newline='').write(F.s.replace('\r\n', '\n').replace('\n', '\r\n') if crlf else F.s)
print('ok tv', TV, F.FIX)
