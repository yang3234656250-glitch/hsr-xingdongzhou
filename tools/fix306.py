"""tv 306（2026-12-09）：差异清单第 176 批
- 知更鸟•晴歌 行迹即兴蓝调“知更鸟•晴歌或「晴空乐手」受到队友提供的治疗效果或护盾时”：
  原来两条（重置 / 获得 12 层【律动】）加 hfo（只算队友提供的）；另加两条 t aHeal aw sm + hfo（晴空乐手受到队友治疗时同样）。
  晴空乐手受到护盾没有对应的队友触发，没做。
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 306
F = Fix(sys.argv[1], TV, sys.argv[2])
C = F.C[1512]; new = []; ren = {}
for e in C['eff']:
    e = dict(e)
    if e.get('sn') == '律动' and e['t'] == 'heal':
        e['hfo'] = 1
        if e['v'] == 12:
            o = e['n']; e['n'] = '行迹即兴蓝调：知更鸟•晴歌受到队友提供的治疗或护盾时获得 12 层【律动】（上限 12）'; ren[o] = e['n']
        else:
            o = e['n']; e['n'] = '行迹即兴蓝调：受到队友提供的治疗或护盾时【律动】重置'; ren[o] = e['n']
        new.append(e)
        if e['v'] == 12:
            new.append({"y": "state", "t": "aHeal", "aw": "sm", "hfo": 1, "tg": "self", "sn": "律动", "v": 0, "n": "行迹即兴蓝调：「晴空乐手」受到队友提供的治疗时【律动】重置"})
            new.append({"y": "state", "t": "aHeal", "aw": "sm", "hfo": 1, "tg": "self", "sn": "律动", "v": 12, "ts": "chg", "n": "行迹即兴蓝调：「晴空乐手」受到队友提供的治疗时同样获得 12 层【律动】（受到护盾没算）"})
    else: new.append(e)
assert len(ren) == 2
F.rebuild(1512, new, rename=ren)
log = """<li><b>2026-12-09（差异清单第 176 批）：tv 306（tools/fix306.py）</b>。知更鸟•晴歌 行迹即兴蓝调：只算<b>队友</b>提供的治疗 / 护盾（以前自己给自己的也算）；「晴空乐手」受到队友治疗时也获得 12 层【律动】（晴空乐手受到护盾的情况没有对应的触发，没做）。<b>对已有配置</b>：知更鸟•晴歌的【律动】回能次数可能变。</li>"""
record = "2026-12-09（差异清单第 176 批）：tv 306（tools/fix306.py）。知更鸟•晴歌即兴蓝调 hfo + 晴空乐手 aHeal。"
F.finish('差异清单第 176 批（知更鸟•晴歌即兴蓝调）', log, record)
print('done', TV)
