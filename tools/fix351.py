"""tv 351（2026-12-20，差异清单第 213 批）
伤害增益 / 加速“持续 N 回合”按官方 LifeStep 规则（差异清单第三类“伤害增益 / 充能效率增益的持续 N 回合”那条，用户 2026-12-16 说优先做）。

官方技能配置（DimbreathBot/TurnBasedGameData 的 Config/ConfigAbility/Avatar/<角色>_Ability.json）：
  修饰器没写 LifeStepMoment = 持有者回合结束时 −1；AddModifier 没写 LifeStepImmediately = 在持有者自己回合里获得的，这个回合不算（tv 348 对状态用的同一条）。
  页面 expireAt 对“自己回合里挂上”的增益是 turns + N（这个回合算第 1 个，第 N 个回合开始时就移除），所以第 N 个回合的行动吃不到。
新字段 DB lse → 效果 lsEnd：expire = turns + N + 1（不管在不在自己回合里获得），增益记 lse，并在施放者正常回合结束时
  （tickSt end 之后）移除 expire <= turns + 1 的 = 第 N 个回合结束时移除（回合外获得的也是第 N 个回合结束，加速不会多算回合之间那一段）。
  加速：回合开始移除和回合结束移除对行动值来说一样（回合中不走行动值），所以自己回合里获得的加速，行动顺序不变；
  回合外获得的（飞霄 E4 队友攻击后那条）第 N 个回合结束就没了（以前到第 N+1 个回合开始），行动顺序会变（差异清单“回合外获得的加速多算一段”那条的一部分）。

逐个核对的结果（扫描脚本思路：遍历 AddModifier 的 ModifierName / LifeTime / LifeStepImmediately，修饰器定义里的 LifeStepMoment）：
  加 lse（没有 LifeStepMoment、没有 LifeStepImmediately）：
    Saber MAvatar_Saber_00_SkillTree03_Buff（星之冠冕，OnBeforeSkillUse）
    卢卡 MAvatar_Luka_Rank01_Sub（E1）
    镜流 MAvatar_Jingliu_Rank01_CriticalDamage（E1）
    飞霄 MAvatar_Feixiao_00_AttackProperty（电举，OnBeforeSkillUse）、MAvatar_Feixiao_00_Rank04_Property（E4 速度）
    那刻夏 MAvatar_Anaxa_00_BPSkill_Buff（E4 攻击力）
    赛飞儿 MAvatar_Cipher_BP_Buff（战技攻击力）
    长夜月 MAvatar_Evernight_00_PointB1_Buff（天黑黑，OnBeforeSkillUse，自己和「长夜」）
    火花 MAvatar_Sparxie_00_Rank02_CriticalDamage（E2）
    吉尔伽美什 Avatar_Gilgamesh_DroneAnalysis / _Team（王来承认，E1）
    开拓者•存护 MWAvatar_PlayerBoy_10_DamageResistance / MAvatar_PlayerBoy_10_DamageResistance_Team（战技、强援弱；女主同）
    青雀 MAvatar_Qingque_SpeedUpPointB3（抢杠速度，LifeTime 1）
    回合外获得的加速：姬子 MAvatar_Himeko_00_SkillRank01_SpeedUP（E1）、素裳 MAvatar_Sushang_00_P01 / _P01_Rank06（天赋、E6）、
      大丽花 MAvatar_Constance_00_Tree03_Property（弃旧，恋新）、远坂凛 MAvatar_TohsakaRin_00_PointB2_Buff（淑女风范，进战 / 强化战技后）
  不改（页面已经一致）：
    波提欧 MAvatar_Boothill_00_DuelState、长夜月战技 MAvatar_Evernight_00_Skill02_Buff、停云驻晴 MAvatar_Tingyun_00_SkillTree_B1_SpeedUp
      = ModifierPhase1End（回合开始减，页面就是这样）；
    开拓者•存护行胜思 MWAvatar_PlayerBoy_10_AttackRatioUp = LifeStepImmediately（当回合就算）；
    停云 E1 MAvatar_Tingyun_00_Rank01_SpeedUp = ModifierPhase1End，页面 cnt own（持有者回合结束 −1），对行动值一样。
  存疑没改：
    刃【地狱变】MWAvatar_Ren_Attack_Transfer 没有两个字段，但刃施放战技“回合不结束”，紧接着的强化普攻是不是算一个新回合（会不会在那里 −1）官方配置看不出来；
    Archer 战技伤害提高没有 LifeTime（持续到退出【回路连接】），要先把回路连接做成状态（差异清单另一条）；
    官方仓库只有原版配置（卢卡、镜流是强化版，按原版的修饰器）；花火【强化版】E1 的加速原版没有，没改；
    砂金•戏浪终结技加速 MAvatar_AventurineW_00_Skill03_SpeedRatioUp 的修饰器定义不在它的配置文件里，没改。

用法：python3 tools/fix351.py index.html <官方 json 目录>
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 351
F = Fix(sys.argv[1], TV, sys.argv[2])
TAIL = '（官方：施放的这个回合不算，到之后第 N 个回合结束）'


def mig(cid, old, new, trig):
    f = F.FIX.setdefault(str(cid), {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})
    f['drop'].append(old); f['trig'][old] = trig; f['map'][old] = new; f['add'].append(new); f['keep'] = 1


def base(cid, frag, d):
    e = F.eff(cid, frag)
    assert e.get('d') == d and 'lse' not in e and e.get('cnt') is None, (cid, frag, e)
    old = e['n']; e['lse'] = 1
    e['n'] = old + TAIL.replace('N', str(d))
    mig(cid, old, e['n'], e['t'])


def star(cid, r, frag, d):
    e = F.eff(cid, frag, r)
    assert e.get('d') == d and 'lse' not in e and e.get('cnt') is None, (cid, r, frag, e)
    e['lse'] = 1; F.touch(cid)


base(1014, '行迹星之冠冕：施放战技时暴击伤害 +50%', 2)
star(1111, 1, 'E1：卢卡施放普攻 / 战技时', 2)
star(1212, 1, '【强化版】E1：强化战技时暴击伤害 +36%', 1)
base(1220, '行迹电举：施放战技时攻击力 +48%', 3)
star(1220, 4, 'E4：队友攻击后发动天赋的追加攻击时速度 +8%', 2)
star(1220, 4, 'E4：战技额外发动的天赋追加攻击同样速度 +8%', 2)
star(1405, 4, 'E4：施放战技时攻击力 +30%', 2)
base(1406, '战技：赛飞儿攻击力 +30%', 2)
base(1413, '行迹天黑黑，月寂寂：施放普攻 / 战技时长夜月暴击伤害 +15%', 2)
base(1413, '行迹天黑黑，月寂寂：施放普攻 / 战技时「长夜」暴击伤害 +15%', 2)
star(1501, 2, 'E2：每消耗 1 个爆点暴击伤害 +10%', 2)
base(1509, '战技：【王来承认】自身造成伤害时无视目标 30% 防御力', 3)
star(1509, 1, 'E1：持有【王来承认】时无视防御对其他队友也生效', 3)
star(1509, 1, 'E1：【王来承认】额外使吉尔伽美什攻击力 +60%', 3)
for cid in (8003, 8004):
    base(cid, '战技：施放后开拓者受到的伤害降低 50%', 1)
    base(cid, '行迹强援弱：施放战技后我方全体受到的伤害降低 15%', 1)
base(1201, '行迹抢杠：施放强化普攻后速度 +10%', 1)
# 回合外获得的加速（差异清单“回合外获得的加速多算一段”那条里，官方配置查得到的几个）
star(1003, 1, 'E1：乘胜追击触发后速度 +20%', 2)                       # MAvatar_Himeko_00_SkillRank01_SpeedUP
base(1206, '天赋：场上有敌方目标的弱点被击破时速度 +20%', 2)           # MAvatar_Sushang_00_P01
star(1206, 6, 'E6 上善若水：进入战斗后立即获得 1 层天赋的加速效果', 2)  # MAvatar_Sushang_00_P01_Rank06
base(1321, '行迹弃旧，恋新：我方目标为敌方目标添加弱点时，大丽花速度 +30%', 2)   # MAvatar_Constance_00_Tree03_Property
base(1508, '行迹淑女风范：进入战斗时速度 +20%', 3)                     # MAvatar_TohsakaRin_00_PointB2_Buff（OnEnterBattle）
base(1508, '行迹淑女风范：施放强化战技后速度 +20%', 3)                 # 同上（OnListenAfterSkillUse）

# ---------- 藿藿秘技（差异清单第三类“藿藿秘技”那条） ----------
F.has('1121707', '与陷入【魄散】状态的敌人进入战斗后，有#的基础概率使敌方每个单体目标攻击力降低#，持续#回合')
assert F.prm('1121707', 1) == [1, 0.25, 2, 10]
HH = '秘技凶煞•劾压鬼物：与陷入【魄散】状态的敌人进入战斗后，敌方每个单体攻击力降低 25%，持续 2 回合（用了秘技再启用；基础概率按必定命中；开了敌人伤害时让敌人打我方的伤害变低）'
assert not any(HH == e.get('n') for e in F.C[1217]['eff'])
F.C[1217]['eff'].append({'y': 'dbuf', 't': 'start', 'tg': 'enemies', 'm': 'eatk', 'v': 25, 'd': 2, 'bk': 'hhq', 'off': 1, 'n': HH})
F.FIX.setdefault('1217', {'drop': [], 'trig': {}, 'map': {}, 'add': [], 'sm': {}})['add'].append(HH)

# ---------- 引擎 ----------
F.rep('      if (x.imm) e.stImm = 1;', '      if (x.imm) e.stImm = 1;\n      if (x.lse) e.lsEnd = 1;   // 增益 / 加速：官方回合结束减、自己回合里获得的这个回合不算，到第 N 个回合结束时移除（tv 351）')
F.rep('    const expireAt = (src, dur) => dur > 0 && src ? src.turns + dur + (src.acting ? 0 : 1) : Infinity;',
      '    const expireAt = (src, dur, lse) => dur > 0 && src ? src.turns + dur + (src.acting && !lse ? 0 : 1) : Infinity;   // lse：自己回合里获得的也不算这个回合（tv 351）')
F.rep('        else b.expire = expireAt(src, dur);\n        tg.buffs.push(b); neg1 = 1;',
      '        else { b.expire = expireAt(src, dur, eff.lsEnd); if (eff.lsEnd) b.lse = 1; }   // lse：施放者第 N 个回合结束时移除（tv 351）\n        tg.buffs.push(b); neg1 = 1;')
F.rep('          tg.buffs.push({ key, kind: "er", src: src ? src.id : null, v: (v + ovx) * n, n, expire: expireAt(src, dur), lnb:',
      '          tg.buffs.push({ key, kind: "er", src: src ? src.id : null, v: (v + ovx) * n, n, expire: expireAt(src, dur, eff.lsEnd), lse: eff.lsEnd ? 1 : undefined, lnb:')
F.rep('          if (eff.spNg) hg.ng = String(eff.bk || eff.id);   // 无法叠加的加速组（tv 329）',
      '          if (eff.spNg) hg.ng = String(eff.bk || eff.id);   // 无法叠加的加速组（tv 329）\n          if (eff.lsEnd) hg.lse = 1;   // 施放者第 N 个回合结束时移除（tv 351）')
F.rep('          else tg.buffs.push({ key, src: src ? src.id : null, mode, v: vv, n, expire: expireAt(src, dur), ...hg });',
      '          else tg.buffs.push({ key, src: src ? src.id : null, mode, v: vv, n, expire: expireAt(src, dur, eff.lsEnd), ...hg });')
F.rep('      if (!FG) { tickSt(actor, "end"); tickSh(actor); }   // 状态默认在持有者回合结束时 −1（罗刹结界、白露生息、敌人身上的酩酊）',
      '      if (!FG) { tickSt(actor, "end"); tickSh(actor); }   // 状态默认在持有者回合结束时 −1（罗刹结界、白露生息、敌人身上的酩酊）\n'
      '      if (!FG) { const xe = b => !(b.lse && b.src === actor.id && b.expire <= actor.turns + 1); for (const u of U) u.buffs = u.buffs.filter(xe); EV0.buffs = EV0.buffs.filter(xe); TEAM0.buffs = TEAM0.buffs.filter(xe); }   // lse 增益在施放者第 N 个回合结束时移除（tv 351）')

log = """<li><b>2026-12-20（差异清单第 213 批）：tv 351（tools/fix351.py）</b>：<b>增益“持续 N 回合”按官方规则</b>（差异清单里用户说优先做的那条）。逐个查了官方技能配置（DimbreathBot/TurnBasedGameData 的 Config/ConfigAbility/Avatar/&lt;角色&gt;_Ability.json）：修饰器没写 LifeStepMoment 的是持有者<b>回合结束</b>减 1，AddModifier 没写 LifeStepImmediately 的<b>在自己回合里获得时这个回合不算</b>（tv 348 对状态用的同一条）。页面以前把“施放战技时 +X%，持续 N 回合”这类自己给自己的增益算成“这个回合算第 1 个”，第 N 个回合的行动吃不到。这次改成到之后第 N 个回合结束（新字段 lse）：Saber 星之冠冕、卢卡 1 魂、镜流 1 魂、飞霄电举 / 4 魂速度、那刻夏 4 魂、赛飞儿战技攻击力、长夜月天黑黑（自己和「长夜」）、火花 2 魂、吉尔伽美什【王来承认】和 1 魂、开拓者•存护战技减伤 / 强援弱、青雀抢杠速度；<b>回合外获得的加速</b>到第 N 个回合结束就没了（以前到第 N+1 个回合开始，回合之间多加速一段，差异清单另一条）：姬子 1 魂、素裳天赋 / 6 魂、大丽花弃旧恋新、远坂凛淑女风范（进战那条）、飞霄 4 魂（队友攻击后那条）。<b>页面原来就对的</b>（官方写了回合开始减或当回合就算）：波提欧【绝命对峙】、长夜月战技忆灵暴伤、停云驻晴、开拓者•存护行胜思、停云 1 魂（按持有者回合，对行动值一样）。<b>存疑没改</b>：刃【地狱变】（战技回合不结束，紧接着的强化普攻算不算新回合看不出来）、Archer 战技伤害提高（官方是持续到退出【回路连接】，没有回合数）、花火强化版 1 魂和砂金•戏浪终结技的加速（官方配置里查不到）。另外补上<b>藿藿秘技</b>：进战时敌方每个单体攻击力降低 25%，持续 2 回合（官方 1121707，默认关，用了秘技再开）。<b>对已有配置</b>：上面这些增益多吃一个回合的伤害（只影响伤害数字）；自己回合里获得的加速，行动顺序不变；回合外获得的加速（进战、追击后、击破时、队友攻击后）少加速一段，带这几个角色的队伍之后的行动会稍晚（例：远坂凛进战 +20% 持续 3 回合，第 3 个回合到第 4 个回合之间不再加速）。</li>"""
record = "2026-12-20（差异清单第 213 批）：tv 351（tools/fix351.py）。增益 lse（官方回合结束减、自己回合里获得的不算）：Saber、卢卡 E1、镜流 E1、飞霄、那刻夏 E4、赛飞儿、长夜月天黑黑、火花 E2、吉尔伽美什、存护、青雀抢杠、姬子 E1、素裳、大丽花、远坂凛；藿藿秘技 eatk；核对无误：波提欧、长夜月战技、停云；存疑：刃地狱变、Archer。"
F.finish('差异清单第 213 批（增益持续回合按官方 LifeStep 规则）', log, record)
