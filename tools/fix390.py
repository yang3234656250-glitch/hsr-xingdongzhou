"""SilverWolf999_00_Skill11 (9eaca3b0)，所有敌方受到致命伤害才可续放。
承伤者统一计算致命时点，仍在场的独立目标不因未列入 tw 而被视为死亡。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],390,None)
rep=F.rep
rep('if (owner) { hurtEnemy(owner, a, killer); return; }','if (owner) { hurtEnemy(owner, a, killer,linkedLoss,pending); return; }')
rep('            rates.set(z,(rates.get(z)||0)+sh);','''            const dst=bearer(z)||z;
            rates.set(dst,(rates.get(dst)||0)+sh);''')
rep('            const boss=coreOwner(z);','            const boss=coreOwner(dst);')
rep('!z.zcS && !pend.includes(z));','!z.zcS && !pend.includes(z) && !pend.includes(bearer(z)));')
rep('if (why && U.some(z => z.kind === "enemy" && !z.gone && !z.zcS)) {','''// 命中列表耗尽不等于全场致命。承伤转移的目标仍有自己的生命，不能擅自判死。
        const survivors=why && attackable().filter(z=>!z.zcS);
        if (why && survivors.length && survivors.every(z=>pend.includes(z))) {''')
F.finish('第 251 批，银狼强普转阶段判定。','<li><b>2026-12-29 · tv 390</b> 银狼 LV.999 强普期间，旧梦的回声、月夜天马转移给首领的伤害与直接伤害合并判断致命时点。技能结束前不穿透下一管血。仍有可选中的存活敌人时不提前续放。保留按剩余伤害比例估算的方式，无需改存档。</li>','2026-12-29 tv 390（tools/fix390.py）强普转移伤害遵守同一次技能的阶段等待，全场致命与命中列表分开判定。')
