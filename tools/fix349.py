"""tv 349（2026-12-18，差异清单第 211 批）
1. 瓦尔特【强化版】终结技“施放终结技后使敌方全体陷入【失重】”（官方 1100403；官方技能配置也是先伤害后挂）：
   状态 失重 从 t ult 改成 t atk aw self aa ult pri -1（这次终结技的攻击结算完、同一次“攻击后”里排在最后才挂）。
   这次终结技自己吃不到失重的减防 40%、E1 附加伤害、E4 抗性降低，也不触发“失重的敌人受到攻击时行动延后 4%”和行迹惩戒的叠层
   （以前终结技这一下就会触发一次 4% 行动延后 → 敌人行动会早一点）。
2. 停云战技【赐福】目标改成“每次施放战技时选”（skpick，卡片“每次战技目标”），状态 / 攻击力 / 附加伤害标记三条一起；
   天赋紫电扶摇（官方 120204“敌方目标受到停云攻击后，获得【赐福】的目标立即对其造成等同于自身60%攻击力的雷属性附加伤害”）：
   XR tf 的 st hatk → sk（伤害来源 = 战技最新的目标，暴击 / 增伤 / 攻击力用他的卡片），新字段 skSt = 这次行动开始时
   那个目标身上要有【赐福】（rec.ast：annRec 记下我方各角色当时的状态），停云还没施放战技、【赐福】已经结束时不算。
   老存档：原来 $ally 的目标记成 skTargets[0]（卡上没选过每次战技目标时）。
3. 雪衣天赋追加攻击回能 2 → 6：官方 AvatarSkillConfig 121404 SPBase 2，Avatar_Xueyi_00_PassiveAtk_Insert02 是 3 次弹射，
   每次 SPHitRatio 1、没有 HitSplitRatio（和页面其他弹射技能一样按段数乘：砂金 1 × 7、大丽花 2 × 5）。老卡片 fuaE 还是 2 的改成 6。
4. 桂乃芬：去掉战技 / 缘竿多挂的【灼烧】状态（和灼烧持续伤害是同一个负面效果，negOf 多算 1 个、没被打到的敌人也算）。
5. 镜流、三月七（巡猎）模板备注过时，改文字。

用法：python3 tools/fix349.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 349
F = Fix(sys.argv[1], TV, sys.argv[2])


def mig(cid, pairs):
    fx = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})
    for old, n, trig in pairs:
        fx['drop'].append(old); fx['trig'][old] = trig; fx['map'][old] = n; fx['add'].append(n)


# ---------- 1. 瓦尔特 ----------
F.has('1100403', '施放终结技后使敌方全体陷入【失重】状态，【失重】状态下的敌方目标受到攻击时行动延后')
w = F.eff(1004, '【强化版】终结技：施放后敌方全体陷入【失重】')
assert w['y'] == 'state' and w['t'] == 'ult' and w['sn'] == '失重' and w['d'] == 2; ow = w['n']
w['t'] = 'atk'; w['aw'] = 'self'; w['aa'] = ['ult']; w['pri'] = -1
w['n'] = '【强化版】终结技：施放后（这次终结技的伤害结算完）敌方全体陷入【失重】，持续 2 回合（这次终结技自己不吃失重的效果，也不触发失重的行动延后）'
mig(1004, [(ow, w['n'], 'ult')])

# ---------- 2. 停云 ----------
F.has('120202', '获得【赐福】的目标施放攻击后，会额外造成1次等同于其自身#攻击力的雷属性附加伤害')
F.has('120202', '【赐福】持续#回合且仅对停云战技最新的施放目标生效')
F.has('120204', '敌方目标受到停云攻击后，获得【赐福】的目标立即对其造成等同于自身#攻击力的雷属性附加伤害')
T1 = F.eff(1202, '战技：指定我方单体获得【赐福】'); T2 = F.eff(1202, '战技：【赐福】攻击力提高 50%'); T3 = F.eff(1202, '额外伤害标记：【赐福】持有者')
for z in (T1, T2, T3): assert z['tg'] == '$ally' and z['t'] == 'skill'
O1, O2, O3 = T1['n'], T2['n'], T3['n']
for z in (T1, T2, T3): z['tg'] = 'skpick'
T1['n'] = '战技：指定我方单体获得【赐福】，持续 3 回合（按停云的回合，只对最新的施放目标生效；目标 = 卡片“每次战技目标”）'
T2['n'] = '战技：【赐福】攻击力提高 50%（目标基础攻击力），最高不超过停云攻击力的 25%（5 魂 55% / 27%；两者取较小的；目标 = 卡片“每次战技目标”）'
T3['n'] = '额外伤害标记：【赐福】持有者（持续 3 回合，目标 = 卡片“每次战技目标”）'
mig(1202, [(O1, T1['n'], 'skill'), (O2, T2['n'], 'skill'), (O3, T3['n'], 'skill')])
r = [x for x in F.XR['1202'] if x['k'] == 'tf'][0]; assert r['st'] == 'hatk'
r['st'] = 'sk'; r['skSt'] = '赐福'
r['n'] = '天赋：敌人受到停云攻击后，【赐福】持有者（停云战技最新的目标）造成自身攻击力 60% 的附加伤害（5 魂 66%；停云还没施放战技或【赐福】已结束时不算；暴击 / 增伤按持有者的卡片）'
F.rep('      rec.sts = a.st ? Object.keys(a.st).filter(k => a.st[k]) : [];',
      '      rec.sts = a.st ? Object.keys(a.st).filter(k => a.st[k]) : [];\n'
      '      { const as = {}; for (const z of U) if (z.kind === "ally" && !z.sm && z.st) { const L = Object.keys(z.st).filter(k => z.st[k]); if (L.length) as[z.id] = L; } rec.ast = as; }   // 我方各角色这时的状态（停云天赋：【赐福】持有者，tv 349）')
F.rep('          if ((st === "sk" || st.startsWith("tid:")) && !by) continue;',
      '          if ((st === "sk" || st.startsWith("tid:")) && !by) continue;\n'
      '          if (r.skSt && !(by && rec.ast && (rec.ast[by.id] || []).includes(r.skSt))) continue;   // 那个目标这时身上要有这个状态（停云天赋：【赐福】，tv 349）')

# ---------- 3. 雪衣 ----------
F.has('121404', '')
c = F.C[1214]; assert c['x']['fuaE'] == 2; c['x']['fuaE'] = 6; F.touch(1214)

# ---------- 4. 桂乃芬 ----------
G = F.C[1210]
g1 = F.eff(1210, '战技：100% 基础概率使目标与相邻目标陷入【灼烧】'); g2 = F.eff(1210, '行迹缘竿：普攻 80% 基础概率使目标陷入与战技相同的【灼烧】')
assert g1['y'] == 'state' and g2['y'] == 'state'
F.rebuild(1210, [e for e in G['eff'] if e is not g1 and e is not g2])

# ---------- 5. 备注 ----------
F.C[1212]['notes'] = ['效果抵抗没做；20 次计数里“每个目标每次受到攻击最多计算 1 次”按每次生命值降低算']
F.C[1224]['notes'] = ['强化普攻 60% 概率的额外段数没做（随机）；【师父】附加伤害 / 削韧、行迹玲珑、终结技【段数+2】已算进伤害']

log = """<li><b>2026-12-18（差异清单第 211 批）：tv 349（tools/fix349.py）</b>。① <b>瓦尔特</b>【强化版】终结技原文“<b>施放终结技后</b>使敌方全体陷入【失重】”（官方技能配置也是先伤害后挂）：【失重】改成在这次终结技的攻击结算完才挂上。这次终结技自己不再吃【失重】的防御降低 40%、1 魂附加伤害、4 魂抗性降低，也不再触发“【失重】的敌人受到攻击时行动延后 4%”和行迹惩戒的叠层——<b>影响行动轴</b>：瓦尔特开大那一下敌人少被推 4%，敌人会早一点行动。② <b>停云</b>战技【赐福】的目标改成卡片“每次战技目标”（以前固定一个队友；老存档原来的目标记成第 1 次，不变）；天赋紫电扶摇的附加伤害改按原文“<b>获得【赐福】的目标</b>”造成：停云还没施放战技、【赐福】已经结束时不算，伤害的攻击力 / 暴击 / 增伤用【赐福】持有者的卡片（以前一直算、按停云的暴击）。只影响伤害。③ <b>雪衣</b>天赋追加攻击回能 2 → 6：官方 AvatarSkillConfig 121404 的 SPBase 是 2，追加攻击是 3 次弹射、每次都回（技能配置 Avatar_Xueyi_00_PassiveAtk_Insert02 的 SPHitRatio 1，和砂金、大丽花的写法一样）。<b>影响能量</b>：雪衣开大更快；老卡片的“追击回能”还是 2 的自动改成 6。④ <b>桂乃芬</b>：去掉战技 / 缘竿另挂的【灼烧】状态（和灼烧持续伤害是同一个负面效果，以前按负面效果个数算的会多数 1 个，没被战技打到的敌人也算）。影响真理医生“≥3 个负面效果”、银狼 1 魂、海洋为何而歌这类按负面效果个数的判断。⑤ 镜流、三月七（巡猎）模板备注更新（只改文字）。</li>"""
record = "2026-12-18（差异清单第 211 批）：tv 349（tools/fix349.py）。瓦尔特失重施放后才挂（atk aw self aa ult pri -1）；停云赐福 skpick + XR tf st sk / skSt（rec.ast）；雪衣 fuaE 6（3 次弹射 × SPBase 2）；桂乃芬去掉【灼烧】状态；镜流 / 三月七（巡猎）备注。"
F.finish('差异清单第 211 批（瓦尔特失重、停云赐福目标、雪衣追击回能、桂乃芬灼烧状态）', log, record)

p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
J = lambda x: json.dumps(x, ensure_ascii=False)
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ '
    f'const TY = {J([O1, O2, O3])}, pk = {{}}; '
    'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm && tidOf(u) === "1202")) continue; const ef = u.effects || []; '
    'const o = TY.map(n => ef.find(e => !e.eq && e.note === n && e.trigger === "skill")).find(e => e && e.target && e.target !== "skpick" && s.units.some(x => x.id === e.target && x !== u)); '
    'if (o && !ef.some(e => !e.eq && e.target === "skpick") && !(Array.isArray(u.skTargets) && u.skTargets.some(Boolean))) pk[u.id] = o.target; } '
    f'fixTpl(s, TPLFIX{TV}); '
    'for (const u of s.units) { if (pk[u.id]) u.skTargets = [pk[u.id]]; if (u.kind === "ally" && !u.sm && tidOf(u) === "1214" && num(u.fuaE) === 2) u.fuaE = 6; } '
    '} finally { S = keep; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
