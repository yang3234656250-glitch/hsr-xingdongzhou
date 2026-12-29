"""IronTombCorePart_00/01 (b5d099b8,9846e778) 和 RS (78b24092,6be19653)
均 OnCreate LockHP，OnLockHPThresholdReached 进入 Break，部件仍然在场。
模拟器用 0+zcS 表示锁血，不再分配弹射，但不满足 Skill11 全场致命。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],391,None)
rep=F.rep
rep('const survivors=why && attackable().filter(z=>!z.zcS);','''const survivors=why && attackable();
        // 铁墓部件锁血进入重创时仍然在场，不再承担弹射，也不算清场。
        if (why && pend.length && survivors.some(z=>z.zcS))
          addLog(swU.name+" 强化普攻：部件锁血进入【重创】，本次技能结束后首领转阶段，剩余攻击不续放",false,swU.color,swU.id);''')
F.finish('第 252 批，银狼强普与铁墓部件锁血。','<li><b>2026-12-29 · tv 391</b> 铁墓的秘所思、逻各斯触发锁血后仍在场。按部件配置及玩家反馈，重创时银狼 LV.999 强普不再触发跨阶段续放，首领自身仍会在本次攻击结束后转阶段。普通版与承露天人版都适用，无需改存档。</li>','2026-12-29 tv 391（tools/fix391.py）铁墓两类部件锁血阻止银狼强普续放，保留主血条切换。')
