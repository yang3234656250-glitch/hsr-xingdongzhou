from fixlib import Fix
import sys
F=Fix(sys.argv[1],385,None)
rep=F.rep
rep('    const hurtEnemy = (en, a, killer) => {','''    // 三千万转的 LoseHP 取部件本次扣血（含溢出），不重新计算伤害或累计第二份欢愉负债。
    const coreLoss = (part,amount,killer) => {
      const p=monOf(part)?.p;
      if (!p) return;
      const link=p.includes(1172)||p.includes(1178) ? 103 : p.includes(1552)||p.includes(1554) ? 1377 : 0;
      if (!link) return;
      const bosses=U.filter(z=>z.kind==="enemy" && !z.gone && z.ehx>0 && monOf(z)?.p?.includes(link));
      if (bosses.length!==1) return;
      const boss=bosses[0];
      addLog(boss.name+"【三千万转，罪业回环】因"+part.name+"受伤，扣除 "+fmt(amount,1)+" 点生命值（含溢出）",false,"var(--enemy)");
      hurtEnemy(boss,amount,killer,true);
    };
    const hurtEnemy = (en, a, killer, linkedLoss=false) => {''')
rep('en.vmx - debtOf(en) - 1; if (en.vmx != null) { const r =','en.vmx - debtOf(en) - 1; if (en.vmx != null && !linkedLoss) { const r =')
rep('      if (en.vmx != null) { const was = en.vmx - debtOf(en);','''      if (!linkedLoss && lost>0) coreLoss(en,a,killer);
      if (en.vmx != null) { const was = en.vmx - debtOf(en);''')
rep('if (ahaU) {   // 我方造成伤害时累积损失生命值','if (ahaU && !linkedLoss) {   // 我方造成伤害时累积损失生命值')
F.finish('第 246 批，反造物主同步扣血。','<li><b>2026-12-29 · tv 385</b> 按【三千万转，罪业回环】扣血规则，秘所思或逻各斯受伤时，同形态唯一在场的反造物主同步扣除等量生命，含致命溢出。重创期间不重复扣血。沿用现有转阶段和击杀归属，未添加额外伤害或二次负债。开启我方伤害扣敌人生命值后生效。</li>','2026-12-29 tv 385（tools/fix385.py）普通与承露天人版反造物主同步扣血。')
