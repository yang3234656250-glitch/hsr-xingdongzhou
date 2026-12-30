"""tv 394：python -B tools/fix394.py index.html <StarRailRes 的 cn 目录>"""
import json
import sys
from pathlib import Path
from fixlib import Fix
from bounce394 import install

F = Fix(sys.argv[1], 394, sys.argv[2])
# AvatarExRankConfig 120401、121301 和对应的 ExRank01_Insert_Phase02。
# 景元的强化加在施放者身上，失效时额外段数归零，不移除上限或已经获得的段数。
jy = F.C[1204]['exe']['eff']
dh = F.C[1213]['exe']['eff']
assert [(e['y'], e['t']) for e in jy] == [
    ('dbuf', 'start'), ('spd', 'skill'), ('spd', 'ult'), ('count', 'skill'), ('count', 'ult')]
assert [jy[0]['v'], jy[1]['sa'], jy[2]['sa'], jy[3]['v'], jy[4]['v']] == [240, 6, 12, 6, 12]
state = '神君强化'
old = jy[0]['n']
jy[0].update(ec={'st': state}, n='奇缘星魂：持有【神君强化】时，景元造成的伤害 +240%')
for e in jy[1:]:
    e['ns'] = state
jy[:0] = [
    dict(y='state', t='start', tg='self', sn=state, v=1, d=4,
         n='奇缘星魂：战斗开始时获得【神君强化】，持续 4 个景元回合'),
    dict(y='state', t='ally', aw='sm', tg='self', sn=state, v=1, d=4,
         n='奇缘星魂：神君行动后重新获得【神君强化】，持续 4 个景元回合')
]
# 只认自己的神君，不能让手动添加的其他召唤物刷新强化。
anchor = '      if (w === "sm") return !!(who.sm && who.sm.owner === u.id);'
F.rep(anchor, '''      if (w === "sm" && +u.tplId === 1204 && e.eq === "ex" && who.sm?.key !== "lord") return false;
''' + anchor)

# 饮月追加攻击前获得增伤，ReplaceByCaster。没有 LifeStepImmediately。
bonus = dh[0]
assert (bonus['y'], bonus['t'], bonus['nth'], bonus['d'], bonus['v']) == ('dbuf', 'spUse', 5, 3, 240)
bonus.update(cnt='own', skipBorn=1)
# 瞬华原来先扣点，再检查逆鳞。若第 5 点触发追击，就会把刚得到的逆鳞再扣一次。
# 奇缘开启时三个档位都按出手前持有量支付，叱咤仍仅处理二、三档。
F.rep('''      let dhShort = false;
      if (dh > 1) {''', '''      let dhShort = false;
      const dhPay = dh > 1 || (dh === 1 && u.ex);
      if (dh > 1) {''')
anchor = '        const use = u.effects.find(e => trig(e,"ebasic") && !e.eq && e.type === "count" && e.needCnt);'
F.rep(anchor, '''      }
      if (dhPay) {   // 先确定逆鳞抵扣量，奇缘追击新给的逆鳞留到下次
''' + anchor)
F.rep('!(dh > 1 && !e.eq && e.trigger === "ebasic"', '!(dhPay && !e.eq && e.trigger === "ebasic"')
install(F)
F.touch(1204)
F.touch(1213)
F.finish('第 255 批，景元和丹恒•饮月的奇缘星魂计时',
    '<li><b>2026-12-30 · tv 394</b> 依据奇缘星魂参数和技能配置，景元进战及神君行动后获得 4 回合强化，结束时不再获得额外段数和 240% 增伤，已积累段数、30 段上限和满段立即行动保留。全队每消耗 5 点战技点，饮月的增伤持续到他后续第 3 个回合结束。瞬华触发奇缘追击时，新获得的逆鳞留到下一次强化普攻。按用户确认的规则，弹射分配整段。指定首段后从主目标重新轮分，无指定目标则直接轮分，伤害提示显示各敌人段数。黄泉追击只检查命中的集真赤目标。旧方案保留奇缘开关和手填回能，多目标弹射伤害、触发次数和行动轴可能变化。</li>',
    '2026-12-30 tv 394（tools/fix394.py）AvatarExRankConfig 120401 / 121301，景元 EnhancePassive_Buff、饮月 BPListener、AllDamageTypeAddedRatioUP、瞬华支付顺序。黄泉 130801 追击的群攻削韧、随机段和附层分别核对，替换 tv 338 的小数分摊，沿用 tv 355、363 的削韧和附层。')

# applyEquip 按说明匹配旧开关。迁移仅对已勾选的两位重建奇缘效果，保留其余装备和手填值。
p = Path(F.P)
data = p.read_bytes()
needle = b'fixTpl(s, TPLFIX394);'
assert data.count(needle) == 1
migration = '''for (const u of s.units || []) {
      if (!u.ex || u.sm || !TPLFIX394[u.tplId]) continue;
      const ex = tplOf(u)?.exe;
      if (!ex) continue;
      const prior = (u.effects || []).filter(e => e.eq === "ex");
      const next = dbEffects(ex.eff, u, "ex");
      for (const e of next) {
        const name = +u.tplId === 1204 && e.type === "dbuf" ? OLD_NOTE : e.note;
        const prev = prior.find(x => x.type === e.type && x.note === name);
        if (prev) for (const k of ["id", "off", "or", "every"]) if (k in prev) e[k] = prev[k];
      }
      u.effects = (u.effects || []).filter(e => e.eq !== "ex").concat(next);
    }'''.replace('OLD_NOTE', json.dumps(old, ensure_ascii=False))
if b'\r\n' in data:
    migration = migration.replace('\n', '\r\n')
p.write_bytes(data.replace(needle, migration.encode()))
