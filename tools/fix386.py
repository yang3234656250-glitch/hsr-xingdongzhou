from fixlib import Fix
import sys
F=Fix(sys.argv[1],386,None)
rep=F.rep
rep('const coreLoss = (part,amount,killer) => {','const coreOwner = part => {')
rep('      const boss=bosses[0];','''      return bosses[0];
    };
    const coreLoss = (part,amount,killer,pending) => {
      const boss=coreOwner(part);
      if (!boss || pending?.includes(boss)) return;''')
rep('hurtEnemy(boss,amount,killer,true);','hurtEnemy(boss,amount,killer,true,pending);')
rep('const hurtEnemy = (en, a, killer, linkedLoss=false) => {','const hurtEnemy = (en, a, killer, linkedLoss=false, pending=null) => {')
rep('if (en.zcS) return;   // 【重创】期间','''if (pending) {
        if (pending.includes(en)) return;
        if (en.phs && en.ph<en.phs.length-1 && a>=en.ehc-1e-6) { pending.push(en); return; }
      }
      if (en.zcS) return;   // 【重创】期间''')
rep('coreLoss(en,a,killer);','coreLoss(en,a,killer,pending);')
rep('!utgOn(z) && z.ehx > 0 && sh > 0);','!utgOn(z) && !z.zcS && z.ehx > 0 && sh > 0);')
start=F.s.index('          let xm = Infinity; for (const [z, sh] of L)')
end=F.s.index('          left -= step;',start)
rep(F.s[start:end],'''          // 直接命中和部件联动同时扣同一管血，先合并份额再决定这一段何时停止。
          const rates=new Map();
          for (const [z,sh] of L) {
            rates.set(z,(rates.get(z)||0)+sh);
            const boss=coreOwner(z);
            if (boss && !pend.includes(boss)) rates.set(boss,(rates.get(boss)||0)+sh);
          }
          let step=left;
          for (const [z,sh] of rates) if (!monOf(z)?.immuneDmg)
            step=Math.min(step,lethalCap(z)*S2/sh);
          for (const [z,sh] of L) hurtEnemy(z,step*sh/S2,killer,false,pend);
''')
rep('L = L.filter(([z]) => !z.gone && !pend.includes(z));','L = L.filter(([z]) => !z.gone && !z.zcS && !pend.includes(z));')
rep('if (why && U.some(z => z.kind === "enemy" && !z.gone))','if (why && U.some(z => z.kind === "enemy" && !z.gone && !z.zcS))')
F.finish('第 247 批，银狼强化普攻与重创目标。','<li><b>2026-12-29 · tv 386</b> 银狼【无敌玩家】的强化普攻遇到重创目标时，剩余伤害继续分配。按既定转阶段规则，首领同时受到直接攻击和部件同步扣血时，先合并计算致命时点，技能结束后再换血条。旧配置自动生效。</li>','2026-12-29 tv 386（tools/fix386.py）银狼连续攻击不在重创部件处停滞，联动扣血不提前转阶段。')
