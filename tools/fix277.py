"""tv 277（2026-12-03）：差异清单第 151 批
爱如此刻永恒（23052）“装备者的忆灵对我方单体施放忆灵技时获得【空白】……对敌方施放忆灵技时获得【诗行】……同时持有时效果提高 60%～80%”：
以前忆灵第一次行动就两个都给、第二次起按同时持有。
改：装备者身上两个状态——【空白】（小伊卡的忆灵技、德谬歌的额外回合，同胜利只在朝夕间 tv 276）、【诗行】（衣匠、迷迷、晴空乐手、长夜、死龙、卡厄斯兰那）；
易伤 / 暴伤各两条（只有一个状态 / 两个都有），每次忆灵行动按当时持有的状态刷新。新字段 ns2（e.needSt2）：第二个“拥有状态”条件（看自己）。

用法：python3 tools/fix277.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 277
F = Fix(sys.argv[1], TV, sys.argv[2])
R = json.load(open(os.path.join(sys.argv[2], 'light_cone_ranks.json'), encoding='utf-8'))['23052']
assert '对我方单体施放忆灵技时获得【空白】' in R['desc']
L = {l['id']: l for l in F.DB['lcs']}
old = L[23052]['eff']
v1, v2, b1, b2 = old[0]['v'], old[1]['v'], old[2]['v'], old[3]['v']
ATK = ['garment', 'mimi', 'band', 'evernight', 'dragon', 'khaslana']
L[23052]['eff'] = [
    {'y': 'state', 't': 'smTurn', 'sk': ['ika'], 'skx': ['demiurge'], 'tg': 'self', 'sn': '空白', 'v': 1, 'd': 0, 'n': '约定：装备者的忆灵对我方施放忆灵技时获得【空白】（小伊卡的忆灵技、德谬歌的额外回合）'},
    {'y': 'state', 't': 'smTurn', 'sk': ATK, 'tg': 'self', 'sn': '诗行', 'v': 1, 'd': 0, 'n': '约定：装备者的忆灵对敌方施放忆灵技时获得【诗行】（衣匠、迷迷、晴空乐手、长夜、死龙、卡厄斯兰那）'},
    {'y': 'dbuf', 't': 'smTurn', 'ns': '空白', 'ns2': '!诗行', 'tg': 'enemies', 'm': 'vuln', 'v': v1, 'd': 0, 'bk': 'lw1', 'n': '约定【空白】：敌方全体受到的伤害提高'},
    {'y': 'dbuf', 't': 'smTurn', 'ns': '空白', 'ns2': '诗行', 'tg': 'enemies', 'm': 'vuln', 'v': b1, 'd': 0, 'bk': 'lw1', 'n': '约定：同时持有【空白】和【诗行】时易伤提高 60%～80%'},
    {'y': 'dbuf', 't': 'smTurn', 'ns': '诗行', 'ns2': '!空白', 'tg': 'team', 'm': 'cd', 'v': v2, 'd': 0, 'bk': 'lw2', 'n': '约定【诗行】：我方全体暴击伤害提高'},
    {'y': 'dbuf', 't': 'smTurn', 'ns': '诗行', 'ns2': '空白', 'tg': 'team', 'm': 'cd', 'v': b2, 'd': 0, 'bk': 'lw2', 'n': '约定：同时持有【空白】和【诗行】时暴伤提高 60%～80%'}]
F.rep('if (x.sn1) e.stNeg = 1;', 'if (x.sn1) e.stNeg = 1; if (x.ns2) e.needSt2 = x.ns2;')
F.rep('      if (eff.hasSh && shTrack) {', '      if (eff.needSt2 && src) { const k0 = String(eff.needSt2).trim(), neg = k0[0] === "!" || k0[0] === "！", k = neg ? k0.slice(1).trim() : k0; if (k && hasSt(src, k) === neg) return; }   // 第二个“拥有状态”条件（看自己，tv 277）\n      if (eff.hasSh && shTrack) {')
log = """<li><b>2026-12-03（差异清单第 151 批）：tv 277（tools/fix277.py）</b>。光锥爱如此刻永恒：【空白】（忆灵对我方施放：小伊卡、德谬歌的额外回合）和【诗行】（忆灵对敌方施放：衣匠、迷迷、晴空乐手、长夜、死龙、卡厄斯兰那）按忆灵实际施放的对象获得，同时持有才提高 60%～80%（以前第一次行动就两个都给、第二次起按同时持有）。<b>对已有配置</b>：只攻击敌人的忆灵只有【诗行】（暴伤），没有易伤。</li>"""
record = """2026-12-03（差异清单第 151 批）：tv 277（tools/fix277.py）。字段 ns2；爱如此刻永恒。"""
F.finish('差异清单第 151 批（爱如此刻永恒）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (u.kind === "ally" && !u.sm && +u.lc === 23052) applyEquip(u); }} finally {{ S = keep; }} }}')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
