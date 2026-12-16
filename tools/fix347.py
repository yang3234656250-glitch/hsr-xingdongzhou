"""tv 347（2026-12-16，差异清单第 209 批：1201～1208 查找出来的条目）
1. 符玄【穷观阵】「持续3回合」：施放的那个回合不算（state d 3 → 4，回合结束 −1）。依据：官方技能配置里这个状态没有
   LifeStepImmediately；KQM 攻略“每 3 回合放一次战技就一直拿得到太乙式盘”。秘技开局那条 2 回合不动。
2. 景元 E2 伤害 +20% 只给普攻 / 战技 / 终结技（sc bsu）；行迹遣将“施放战技后”→ t ally aw self aa skill；
   奇缘星魂的额外段数也计入【神君段数】（战技 +6、终结技 +12，上限 exe.cm 27 = 30 段 − 初始 3 段），E4 回能的上限跟着放到 27。
3. 青雀：【暗杠】攻击力跟着【暗杠】状态（t start + ec.st 暗杠），状态在强普打完后才移除（t ally aw self aa ebasic）；
   手动点成强普（没有【暗杠】状态）时保留旧写法，打完就移除；战技增伤“持续至本回合结束”= 普攻 / 强普打完后移除。
4. 刃【强化版】E6 追加攻击额外部分按敌人数（XR cnt N）。
5. 素裳：E1 按战技施放前主目标破没破韧判断（新条件 ebr0 → eBr0，看 curRec.ebk）；【剑势】额外 2 次判定破韧时也必定发动（pbk），
   这次战技自己打出击破也必定发动（行动记录 ebkA）；终结技攻击力 → t aUlt aw self；补 E4 击破特攻 +40%。
6. 停云战技【赐福】上限按停云当时的战斗中攻击力（sbt，施放时取一次）。
7. 引擎：ebkNow（这次攻击时主目标破没破韧，伤害 ×0.9 和【剑势】用）以前看“第一个有韧性的敌人”，tv 337 主目标改成可选 / 中间那个后没跟着改，
   现在看 mainEn()；希儿 E6【乱蝶】持续时间同样改成看终结技当时的主目标。
8. jhGain：银狼LV.999 的卡删掉后 swU 是 null，阿哈时刻（升格期间）报错，加判断。

用法：python3 tools/fix347.py index.html <官方 json 目录>
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 347
F = Fix(sys.argv[1], TV, sys.argv[2])


def mig(cid, pairs, new=()):
    """pairs: [(旧说明, 新说明, 旧触发)]；new: 新加的说明"""
    fx = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})
    for old, n, trig in pairs:
        fx['drop'].append(old); fx['trig'][old] = trig; fx['map'][old] = n; fx['add'].append(n)
    fx['add'] += list(new)


# ---------- 1. 符玄 ----------
F.has('120802', '分摊给符玄，持续#回合'); F.hast(1208, '太乙式盘', '【穷观阵】开启时，符玄施放战技将额外恢复#点能量')
assert F.prm('120802', 10)[2] == 3
z = F.eff(1208, '战技：开启【穷观阵】，持续 3 回合'); assert z['d'] == 3 and z['t'] == 'skill' and 'ts' not in z
o = z['n']; z['d'] = 4; z['n'] = '战技：开启【穷观阵】，持续 3 回合（施放的这个回合不算，所以这里写 4）'
mig(1208, [(o, z['n'], 'skill')])

# ---------- 2. 景元 ----------
F.has('r:120402', '【神君】行动后，景元的普攻、战技、终结技造成的伤害提高#，持续#回合')
e2 = F.eid(1204, 2); assert len(e2['eff']) == 1 and 'sc' not in e2['eff'][0]; e2['eff'][0]['sc'] = 'bsu'
F.hast(1204, '遣将', '施放战技后，暴击率提升#，持续#回合')
z = F.eff(1204, '行迹遣将：施放战技后'); o = z['n']; assert z['t'] == 'skill' and z['d'] == 2
z.update(t='ally', aw='self', aa='skill'); z['n'] = '行迹遣将：施放战技后暴击率 +10%，持续 2 回合（这次战技自己吃不到）'
mig(1204, [(o, z['n'], 'skill')])
F.has('r:120404', '【神君】每段攻击后，景元恢复#点能量')
ex = F.C[1204]['exe']; assert 'cm' not in ex and F.C[1204]['cnt']['max'] == 7
sk = [x for x in ex['eff'] if x.get('sa') == 6]; ul = [x for x in ex['eff'] if x.get('sa') == 12]; assert len(sk) == len(ul) == 1 and sk[0]['stx'] == 27
ex['cm'] = 27
ex['eff'] += [{'y': 'count', 't': 'skill', 'tg': 'self', 'v': 6, 'n': '奇缘星魂：战技额外的 6 段也计入【神君段数】（上限 27 = 30 段 − 初始 3 段；伤害、削韧、E4 回能按它算）'},
              {'y': 'count', 't': 'ult', 'tg': 'self', 'v': 12, 'n': '奇缘星魂：终结技额外的 12 段也计入【神君段数】'}]
z = F.eff(1204, 'E4 惊电烁云'); assert z['vc'] == [2, 7]; z['vc'] = [2, 27]; N4 = z['n']   # 说明不变，老存档原地改

# ---------- 3. 青雀 ----------
F.has('120104', '【暗杠】状态会在施放【杠上开花！】后结束'); F.has('120102', '持续至本回合结束')
C = F.C[1201]['eff']
a = F.eff(1201, '天赋：【暗杠】攻击力 +72%'); s = F.eff(1201, '天赋：【暗杠】在施放【杠上开花！】后结束'); h = F.eff(1201, '战技：伤害 +28%')
assert a['t'] == 'ebasic' and s['t'] == 'ebasic' and h['d'] == 1 and h['bk'] == 'hd' and a['bk'] == 'ag'
oa, os_ = a['n'], s['n']
a.update(t='start', d=0, ec={'st': '暗杠'}, n='天赋：处于【暗杠】状态时攻击力 +72%（进入【暗杠】到施放完【杠上开花！】）')
s.update(t='ally', aw='self', aa='ebasic', n='天赋：【暗杠】在施放【杠上开花！】后结束（打完才移除）')
a2 = {'y': 'dbuf', 't': 'ebasic', 'tg': 'self', 'm': 'atkP', 'v': 72, 'lv': [3, 79.2], 'd': 1, 'bk': 'ag2', 'ns': '!暗杠', 'n': '天赋：没有【暗杠】状态、手动点成强普时，这次【杠上开花！】同样按攻击力 +72% 算'}
a3 = {'y': 'dbuf', 't': 'ally', 'aw': 'self', 'aa': 'ebasic', 'tg': 'self', 'm': 'atkP', 'v': 0, 'd': 0, 'bk': 'ag2', 'n': '天赋：手动点的强普打完后移除上一条'}
h2 = {'y': 'dbuf', 't': 'ally', 'aw': 'self', 'aa': ['basic', 'ebasic'], 'tg': 'self', 'm': 'dmg', 'v': 0, 'd': 0, 'bk': 'hd', 'n': '战技：伤害提高持续到本回合结束（普攻 / 强普打完后移除）'}
C.insert(C.index(h) + 1, h2); C.insert(C.index(a) + 1, a2); C.insert(C.index(a2) + 1, a3)
mig(1201, [(oa, a['n'], 'ebasic'), (os_, s['n'], 'ebasic')], [h2['n'], a2['n'], a3['n']])

# ---------- 4. 刃 E6 ----------
T6 = [k for k in F.RK if k in ('1120506', '120506') and '50%' in F.RK[k]['desc'] or k == '1120506']; assert T6
z = [r for r in F.XR['1205'] if r['k'] == 'e6'][0]; assert 'cnt' not in z and z['on'] == ['f'] and F.DMG['1205']['f']['tg'] == 3
z['cnt'] = 'N'; z['n'] = 'E6：天赋追加攻击额外 + 刃生命上限 50%（敌方全体，每个目标都加）'

# ---------- 5. 素裳 ----------
F.has('r:120601', '对陷入弱点击破状态的敌方目标施放战技后，恢复#个战技点'); F.has('r:120604', '素裳的击破特攻提高#')
F.has('120602', '最后一击后有#概率发动【剑势】'); F.has('120602', '若该目标处于弱点击破状态，则【剑势】必定发动')
F.has('120603', '使其攻击力提高#，且施放战技时额外增加#次【剑势】的发动判定，持续#回合')
e1 = F.eid(1206, 1); z = e1['eff'][0]; assert len(e1['eff']) == 1 and z['ebr'] == 1 and z['y'] == 'sp'
O1 = z['n']
z.pop('ebr'); z['ebr0'] = 1; z['n'] = 'E1：对处于弱点击破状态的敌方目标施放战技后恢复 1 个战技点（按施放前主目标是否已经破韧，这次战技自己打出击破的不算）'
N1 = z['n']
e4 = F.eid(1206, 4); assert not e4['eff']
e4['eff'] = [{'y': 'dbuf', 't': 'start', 'tg': 'self', 'm': 'be', 'v': 40, 'd': 0, 'bk': 'e4', 'n': 'E4 其心百辟：击破特攻 +40%'}]
z = F.eff(1206, '终结技：攻击力 +30%'); o = z['n']; assert z['t'] == 'ult' and z['d'] == 2
z.update(t='aUlt', aw='self', n='终结技：攻击力 +30%，持续 2 回合（这次终结技自己吃不到；行迹逐寇没算）')
mig(1206, [(o, z['n'], 'ult')])
X = {r['k']: r for r in F.XR['1206']}; assert X['js']['pbk'] == 0.33 and 'pbk' not in X['js2']
X['js']['n'] = '战技【剑势】：33% 概率附加 100% 攻击力的伤害（按期望 0.33；主目标处于弱点击破状态时必定发动，按 100%，包括这次战技自己打出击破）'
X['js2']['pbk'] = 0.33; X['js2']['n'] = '终结技【剑势】额外判定：2 次 × 33% × 原伤害 50%（终结技后 2 回合内的战技；主目标处于弱点击破状态时 2 次都必定发动）'

# ---------- 6. 停云 ----------
F.has('120202', '最高不超过停云当前攻击力的#')
z = F.eff(1202, '战技：【赐福】攻击力提高 50%'); assert z['ss'] == 'atk' and 'sbt' not in z; z['sbt'] = 1; NT = z['n']
F.touch(1202)

# ---------- 引擎 ----------
F.rep(' if (x.ebr) e.eBr = 1; if (x.ebra)', ' if (x.ebr) e.eBr = 1; if (x.ebr0) e.eBr0 = 1; if (x.ebra)')
F.rep('      if (!eff.eWl && !eff.eDk && !eff.eBr && !eff.negMin && !eff.slowMin) return true;',
      '      if (eff.eBr0) { const e0 = mainEn(); if (!(curRec && curRec.uid === H.id ? curRec.ebk === true : e0 && toughMax(e0) > 0 && e0.broken)) return false; }   // 这次行动开始时主目标已经破韧（素裳 E1，tv 347）\n'
      '      if (!eff.eWl && !eff.eDk && !eff.eBr && !eff.negMin && !eff.slowMin) return true;')
F.rep('eff.eWl || eff.eDk || eff.eBr || eff.eBrA || eff.uPk', 'eff.eWl || eff.eDk || eff.eBr || eff.eBr0 || eff.eBrA || eff.uPk')
F.rep('    if (e.eBr) h.push("主目标处于弱点击破状态时");', '    if (e.eBr) h.push("主目标处于弱点击破状态时");\n    if (e.eBr0) h.push("这次行动开始时主目标已经处于弱点击破状态");')
F.rep('const ebkNow = () => { const en = U.find(x => x.kind === "enemy" && !x.gone && toughMax(x) > 0); return en ? !!en.broken : undefined; };   // 伤害显示用：主目标（第一个有韧性的敌人）现在破了没有',
      'const ebkNow = () => { const en = mainEn(); return en && toughMax(en) > 0 ? !!en.broken : undefined; };   // 伤害显示用：主目标现在破了没有（tv 347 起和 tv 337 的主目标一致；主目标没有韧性条 = undefined）')
F.rep('toughHit(who, fromFua ? "f" : ACT2K[act]); jdHit(', 'toughHit(who, fromFua ? "f" : ACT2K[act]); if (!fromFua && act && curRec && curRec.uid === who.id && curRec.act === act && curRec.ebk === false && ebkNow()) curRec.ebkA = true; jdHit(')
F.rep('        if (r.pbk && rec && rec.ebk) v /= num(r.pbk);   // 主目标处于弱点击破状态时必定发动（素裳【剑势】，tv 204）',
      '        if (r.pbk && rec && (rec.ebk || rec.ebkA)) { v /= num(r.pbk); if (!rec.ebk) v /= c.toughM; }   // 主目标处于弱点击破状态时必定发动（素裳【剑势】，tv 204）；ebkA = 这次攻击自己打出击破（最后一击后才判断，附加伤害按已破韧算，tv 347）')
F.rep('          const en = allUnits().find(z => z.kind === "enemy" && !z.gone);\n',
      '          const en0 = mU.eAll && mU.eAll.ord ? mU.eAll.ord[0] : null, en = allUnits().find(z => z.kind === "enemy" && (en0 != null ? z.id === en0 : !z.gone));   // 终结技当时的主目标（tv 347）\n')

F.rep('      if (!FG) { inTurnU = actor; try { ultChecks(actor.id, actor.turns, "in"); }',
      '      const stTurnSw = () => { const sT = tx(actor).stTurn; if (Array.isArray(sT) && hasSt(actor, String(sT[0])) && !hasSt(actor, String(sT[1]))) { endSt(actor, String(sT[0])); setSt(actor, { stKey: String(sT[1]), value: 1, duration: 0 }, actor, actor.color); } };   // 回合开始换状态（青雀：四张同花色 → 【暗杠】）\n'
      '      stTurnSw();   // 原文“青雀回合开始时……进入【暗杠】”：在“回合中”开大之前就换好（tv 347）\n'
      '      if (!FG) { inTurnU = actor; try { ultChecks(actor.id, actor.turns, "in"); }')
F.rep('      { const sT = tx(actor).stTurn; if (Array.isArray(sT) && hasSt(actor, String(sT[0]))) { endSt(actor, String(sT[0])); setSt(actor, { stKey: String(sT[1]), value: 1, duration: 0 }, actor, actor.color); } }   // 回合开始、选动作之前换状态（青雀：四张同花色 → 【暗杠】）\n',
      '      stTurnSw();   // 回合中开大刚拿到四张同花色、还没有【暗杠】的：照旧在选动作之前换（已经在【暗杠】的牌留到下个回合）\n')

F.rep('      if (u !== swU || !W.jh || !wxActive() || !(n > 0)) return;', '      if (!u || u !== swU || !W.jh || !wxActive() || !(n > 0)) return;   // 银狼卡删掉后 swU = null：以前阿哈时刻会报错（tv 347）')

log = """<li><b>2026-12-16（差异清单第 209 批）：tv 347（tools/fix347.py）</b>。依据官方原文（Mar-7th character_skills / ranks / skill_trees）。① <b>符玄【穷观阵】</b>“持续 3 回合”：施放战技的那个回合不算在内（以前算了，第 3 个回合结束就没了）。现在每 3 回合放一次战技，行迹太乙式盘“【穷观阵】开启时施放战技额外恢复 20 点能量”都拿得到，全队【鉴知】和分担也不会断。② <b>景元</b>：2 魂“普攻、战技、终结技造成的伤害提高 20%”不再加到神君（追加攻击）上；行迹遣将“施放战技<b>后</b>暴击率 +10%”这次战技自己吃不到，之后 2 个回合都有；勾了奇缘星魂时，战技额外 6 段、终结技额外 12 段也计入【神君段数】（上限 27 + 初始 3 段），神君的伤害、削韧和 4 魂“每段攻击后恢复 2 点能量”都按实际段数算（以前只加了速度）。③ <b>青雀</b>：【暗杠】攻击力 +72% 跟着【暗杠】状态（进入【暗杠】后、强化普攻之前开大也有，打完强化普攻就没有）；没有【暗杠】、手动点成强普的照旧按 +72% 算；按原文在回合一开始就进入【暗杠】（以前排在“回合中”开大之后），所以已经在【暗杠】时回合中再开大，新拿的四张同花色牌留到下个回合再进一次【暗杠】；战技的伤害提高“持续至本回合结束”，普攻 / 强普打完就移除（以前留到下个回合开始）。④ <b>刃【强化版】6 魂</b>：追加攻击额外的 50% 生命上限按每个敌人都加（以前只算 1 个）。⑤ <b>素裳</b>：1 魂“对陷入弱点击破状态的敌方目标施放战技后恢复 1 个战技点”按施放前判断，自己这次战技打出击破的不算；【剑势】“目标处于弱点击破状态则必定发动”也用在终结技给的 2 次额外判定上，战技自己打出击破时也必定发动；终结技攻击力 +30% 不再加到这次终结技自己；补 4 魂击破特攻 +40%。⑥ <b>停云</b>战技【赐福】“最高不超过停云<b>当前</b>攻击力的 25%”按施放时战斗中的攻击力算（以前按卡片面板）。⑦ 修代码：几个敌人时，“主目标破没破韧”以前看第一张有韧性的敌人卡，没跟着 tv 337 的主目标（默认中间那个）走，伤害的韧性区 ×0.9 会看错人；改成看主目标（希儿 6 魂【乱蝶】的持续时间同样）。⑧ 修报错：用过银狼LV.999（开了阿哈升格）再把她的卡删掉 / 换掉、队里还有星神★阿哈时，阿哈时刻会报错、行动轴不刷新。<b>对已有配置</b>：有符玄且隔 3 回合放战技的，符玄能量变多、可能更早开大；景元 4 魂 + 奇缘星魂能量变多；素裳 1 魂起战技点可能变少；其余只影响伤害显示（素裳 4 魂影响击破伤害）。</li>"""
record = "2026-12-16（差异清单第 209 批）：tv 347（tools/fix347.py）。符玄穷观阵 d 4；景元 E2 bsu、遣将 ally aa skill、奇缘星魂 exe.cm 27 + count；青雀暗杠 ec.st、战技增伤普攻后移除；刃 E6 cnt N；素裳 ebr0 / ebkA / E4 be；停云赐福 sbt；ebkNow 用 mainEn。存疑：罗刹结界、其他“持续 N 回合”的状态施放回合算不算。"
F.finish('差异清单第 209 批（符玄穷观阵、景元、青雀、刃 E6、素裳、停云赐福）', log, record)

# 老存档：说明不变、只改字段的两条原地改（目标 / 开关 / 触发都不动）；素裳 E1 原来关着的照旧关着
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }} finally {{ S = keep; }} }}'
assert s.count(a0) == 1
s = s.replace(a0, f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ '
    f'const O1 = {json.dumps(O1, ensure_ascii=False)}, N1 = {json.dumps(N1, ensure_ascii=False)}, off1 = new Set(s.units.filter(u => (u.effects || []).some(e => e.eq && e.note === O1 && e.off)).map(u => u.id)); '
    f'fixTpl(s, TPLFIX{TV}); for (const u of s.units) if (off1.has(u.id)) for (const e of u.effects) if (e.eq && e.note === N1) e.off = true; '
    f'const N4 = {json.dumps(N4, ensure_ascii=False)}, NT = {json.dumps(NT, ensure_ascii=False)}; '
    'for (const u of s.units) { if (!(u.kind === "ally" && !u.sm)) continue; const id = String((tplOf(u) || {}).id); for (const e of u.effects || []) { if (e.eq) continue; if (id === "1204" && e.note === N4 && Array.isArray(e.vc) && e.vc[1] === 7) e.vc = [e.vc[0], 27]; if (id === "1202" && e.note === NT) e.srcBt = 1; } } '
    '} finally { S = keep; } }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done tv', TV)
