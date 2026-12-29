from fixlib import Fix
import sys
F=Fix(sys.argv[1],384,None)
F.rep('      if (main.hid) main = nearest(enemySlots.indexOf(main), true) || main;', '''      // 已锁定实际攻击者的反击不属于主动选敌。离场或不可攻击仍按上面的替补规则。
      if (main.hid && main!==aim) main = nearest(enemySlots.indexOf(main), true) || main;''')
F.finish('第 245 批，反击锁定与潜伏。','<li><b>2026-12-29 · tv 384</b> 按潜伏对主动选敌的限制，三月七、云璃、克拉拉已锁定攻击者的反击不再误打其相邻目标。主动攻击仍避开潜伏，随机弹射和未锁定的追击不变。旧配置自动生效。</li>','2026-12-29 tv 384（tools/fix384.py）反击锁定潜伏攻击者，伤害、削韧与记录一致。')
