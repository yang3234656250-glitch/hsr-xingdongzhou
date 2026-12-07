"""tv 298（2026-12-07）：差异清单第 168 批（遗器 4 件按原文，只影响伤害）
- 烈阳惊雷的女武神（125）/ 应天涉远的卜者（130）4 件“该效果无法叠加”：我方全体暴伤 15% / 欢愉度 10% 加 gk（键不带施放者），
  bk 改成不会撞名的 valkd / r130el；队里两人穿同一套时只算一份。
- 星如我见的领航员（131）4 件“施放终结技后，移除1层该效果”：两条移除从 t ult（在开大伤害快照之前执行，终结技自己少吃 1 层）
  改成 t aUlt aw self（终结技施放后，快照之后）。
- 恶海逐波的船长（126）4 件“装备者成为其他我方目标的技能目标时，获得1层【助力】，最多叠加2层。施放终结技时，若持有2层【助力】，
  消耗所有【助力】，使装备者攻击力提高48%，持续1回合”：以前一条默认关的 t ult 攻击力；改成【助力】/【助力2】两个状态记层数
  （触发 tgd：队友战技 / 终结技的 skpick / ultpick 选中装备者时），开大时有【助力2】才加攻击力并移除两层，默认开。
- 哀歌覆国的诗人（124）4 件“进入战斗前，若装备者的速度小于110/95，使装备者的暴击率提高20%/32%。该效果同时对装备者的忆灵生效”：
  以前两条默认关、32% 要手改；新字段 msl（字段 msLt：施放者速度 < N 才生效，ms 的反面），拆成 <110 +20%、<95 再 +12%，默认开。
新字段：DB 缩写 msl → 效果字段 msLt（没有就是旧行为）。

用法：python3 tools/fix298.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 298
F = Fix(sys.argv[1], TV, sys.argv[2])
RS = json.load(open(os.path.join(sys.argv[2], 'relic_sets.json'), encoding='utf-8'))
assert RS['125']['desc'][1].endswith('装备者持有【甘霖】时，速度提高6%，我方全体暴击伤害提高15%，该效果无法叠加。')
assert RS['130']['desc'][1].endswith('装备者每场战斗首次施放欢愉技时，使我方全体欢愉度提高10%，该效果无法叠加。')
assert RS['131']['desc'][1] == '装备者进入战斗时/施放战技时，使战技和终结技造成的伤害提高18%，最多叠加3层，装备者回合开始时/施放终结技后，移除1层该效果。'
assert RS['126']['desc'][1] == '装备者成为其他我方目标的技能目标时，获得1层【助力】，最多叠加2层。施放终结技时，若持有2层【助力】，消耗所有【助力】，使装备者攻击力提高48%，持续1回合。'
assert RS['124']['desc'][1] == '使装备者的速度降低8%。进入战斗前，若装备者的速度小于110/95，使装备者的暴击率提高20%/32%。该效果同时对装备者的忆灵生效。'
assert 'x.msl' not in F.s and 'msLt' not in F.s

RL = {r['id']: r for r in F.DB['relics']}
KEEP = {}   # 旧说明 → 新说明：旧效果关着的，新效果也关着

# 125 / 130：gk
e = RL[125]['p4']['eff'][1]; assert e['bk'] == 'valkd' and e['m'] == 'cd' and e['tg'] == 'team'
o = e['n']; e['gk'] = 1; e['n'] = '4件：持有【甘霖】时我方全体暴击伤害 +15%（2 回合，每回合最多触发 1 次；该效果无法叠加，队里两人穿只算一份）'; KEEP[o] = [e['n']]
e = RL[130]['p4']['eff'][2]; assert e['bk'] == 'r3' and e['m'] == 'el' and e['tg'] == 'team'
o = e['n']; e['gk'] = 1; e['bk'] = 'r130el'; e['n'] = '4件：首次施放欢愉技时我方全体欢愉度提高 10%（按阿哈时刻算；该效果无法叠加，队里两人穿只算一份）'; KEEP[o] = [e['n']]

# 131：施放终结技后移除
for e in RL[131]['p4']['eff']:
    if e['t'] == 'ult':
        assert e.get('sa') == -1
        o = e['n']; e['t'] = 'aUlt'; e['aw'] = 'self'
        e['n'] = e['n'].replace('施放终结技后移除 1 层', '施放终结技后（这次终结技伤害之后）移除 1 层'); assert e['n'] != o; KEEP[o] = [e['n']]
assert sum(1 for e in RL[131]['p4']['eff'] if e['t'] == 'aUlt') == 2

# 126：助力
p4 = RL[126]['p4']['eff']; assert len(p4) == 1 and p4[0]['t'] == 'ult' and p4[0].get('off')
RL[126]['p4']['eff'] = [
    {'y': 'state', 't': 'tgd', 'tg': 'self', 'sn': '助力2', 'v': 1, 'd': 0, 'ns': '助力',
     'n': '4件【助力】：成为其他我方目标的技能目标时（队友战技 / 终结技选中自己）获得 1 层【助力】，已有 1 层时记成第 2 层【助力2】'},
    {'y': 'state', 't': 'tgd', 'tg': 'self', 'sn': '助力', 'v': 1, 'd': 0, 'ns': '!助力',
     'n': '4件【助力】：第 1 层'},
    {'y': 'dbuf', 't': 'ult', 'tg': 'self', 'm': 'atkP', 'v': 48, 'd': 1, 'bk': 'r', 'ns': '助力2',
     'n': '4件：施放终结技时若持有 2 层【助力】，攻击力提高 48%，持续 1 回合'},
    {'y': 'state', 't': 'ult', 'tg': 'self', 'sn': '助力', 'v': 0, 'ns': '助力2', 'n': '4件：同时消耗所有【助力】（第 1 层）'},
    {'y': 'state', 't': 'ult', 'tg': 'self', 'sn': '助力2', 'v': 0, 'ns': '助力2', 'n': '4件：同时消耗所有【助力】（第 2 层）'}]

# 124：速度小于
p4 = RL[124]['p4']['eff']; assert [x['tg'] for x in p4] == ['self', 'sm'] and all(x.get('off') for x in p4)
RL[124]['p4']['eff'] = [
    {'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'cr', 'v': 20, 'd': 0, 'bk': 'poet', 'msl': 110, 'n': '4件：进入战斗前速度小于 110 时暴击率 +20%'},
    {'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'cr', 'v': 12, 'd': 0, 'bk': 'poet2', 'msl': 95, 'n': '4件：速度小于 95 时改为 32%（再 +12%）'},
    {'y': 'dbuf', 't': 'start', 'tg': 'sm', 'm': 'cr', 'v': 20, 'd': 0, 'bk': 'poet', 'msl': 110, 'n': '4件：同上，对装备者的忆灵也生效（按装备者进战前速度；开局在场的忆灵才吃得到）'},
    {'y': 'dbuf', 't': 'start', 'tg': 'sm', 'm': 'cr', 'v': 12, 'd': 0, 'bk': 'poet2', 'msl': 95, 'n': '4件：同上，忆灵（速度小于 95 再 +12%）'}]

F.rep('      if (x.ms) e.ms = x.ms; if (x.mel) e.mel = x.mel;\n',
      '      if (x.ms) e.ms = x.ms; if (x.mel) e.mel = x.mel;\n'
      '      if (x.msl) e.msLt = x.msl;   // 施放者速度小于 N 才生效（哀歌覆国的诗人，tv 298）\n')
F.rep('      if (eff.ms && !eff.dyn && src && spdOf(src) < num(eff.ms)) return; // 装备效果的速度门槛（dyn 的伤害增益出手时再看）\n',
      '      if (eff.ms && !eff.dyn && src && spdOf(src) < num(eff.ms)) return; // 装备效果的速度门槛（dyn 的伤害增益出手时再看）\n'
      '      if (eff.msLt && src && spdOf(src) >= num(eff.msLt)) return;   // 速度小于 N 才生效（tv 298）\n')
F.rep('${e.smMem ? `<span class="hint">只算忆灵登场</span>` : ""}',
      '${e.smMem ? `<span class="hint">只算忆灵登场</span>` : ""}${e.msLt ? `<span class="hint">速度＜${e.msLt}</span>` : ""}')

log = """<li><b>2026-12-07（差异清单第 168 批）：tv 298（tools/fix298.py）</b>。遗器 4 件按官方原文（只影响伤害）：① <b>烈阳惊雷的女武神</b>（我方全体暴伤 15%）、<b>应天涉远的卜者</b>（首次欢愉技我方全体欢愉度 10%）原文“该效果无法叠加”：以前队里两人穿同一套会叠两份，改成只算一份（gk）。② <b>星如我见的领航员</b>“施放终结技后，移除1层该效果”：以前在开大伤害快照之前就移除，终结技自己少吃 1 层（18%），改成终结技施放后（队友开大后 / 自己）才移除。③ <b>恶海逐波的船长</b>“成为其他我方目标的技能目标时获得 1 层【助力】，最多 2 层；施放终结技时若持有 2 层，消耗所有【助力】，攻击力提高 48%，持续 1 回合”：以前只有一条默认关的攻击力，改成按【助力】/【助力2】两个状态计层（队友战技 / 终结技用“每次战技目标 / 每次大招目标”选中装备者时 +1 层；目标写死的队友技能不算），默认开。④ <b>哀歌覆国的诗人</b>“进入战斗前速度小于 110 / 95 时暴击率提高 20% / 32%，同时对忆灵生效”：以前默认关、32% 要手改，新字段 msLt（速度小于 N 才生效）自动判断，默认开。<b>对已有配置</b>：行动顺序不变；穿这几套的角色伤害可能变（领航员开大伤害多 1 层，船长 / 诗人按条件自动生效）；女武神 / 卜者 / 领航员旧效果关着的，新效果也关着。</li>"""
record = "2026-12-07（差异清单第 168 批）：tv 298（tools/fix298.py）。遗器 125 / 130 gk；131 终结技后移除改 aUlt aw self；126【助力】状态计层；124 msl 速度小于。"
F.finish('差异清单第 168 批（女武神 / 卜者 / 领航员 / 船长 / 诗人 4 件）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, a0[:-1] + (' for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && u.r4 && [124, 125, 126, 130, 131].includes(+u.rA))) continue; '
    f'const K = {json.dumps(KEEP, ensure_ascii=False)}, off = Object.keys(K).filter(n => (u.effects || []).some(e => e.eq === "rA" && e.note === n && e.off)); '
    'applyEquip(u); for (const n of off) for (const m of K[n]) { const z = u.effects.find(e => e.eq === "rA" && e.note === m); if (z) z.off = true; } } }'))
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
