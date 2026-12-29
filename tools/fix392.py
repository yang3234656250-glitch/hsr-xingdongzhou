"""Avatar_Jade_00_Ability cc03384b OnAfterAttack：
Skill Normal/Ultra + BPSkillSelf/Rank06_BPSkillSelf 逐目标 1+Jade_Passive_BPBuffAddLayer(1)。
仅此分支累加 MDF_HitNumb_Self 供 Rank01 判断。复用现有收债人效果，保留玩家开关。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],392,None)
rep=F.rep
rep('          if ((!numbyFirst && !okWho(e, u, who)) || (filt && !filt(e, u))) continue;', '''          // 翡翠本人持有收债人时，普攻、终结技同时走本人和收债人充能。天赋追击不走该分支。
          const jadeSelf=key==="atk" && u===who && +u.tplId===1314 && e.type==="count" &&
            e.allyWho==="others" && e.aSt==="收债人" && (atkCtx?.k==="b" || atkCtx?.k==="u") &&
            (hasSt(u,"收债人") || (num(u.eid)>=6 && U.some(z=>!z.gone && z.st?.["收债人"]?.by===u.id)));
          if ((!jadeSelf && !numbyFirst && !okWho(e, u, who)) || (filt && !filt(e, u))) continue;''')
rep('if (e.aSt && !hasSt(who, String(e.aSt))','if (!jadeSelf && e.aSt && !hasSt(who, String(e.aSt))')
F.finish('第 253 批，翡翠本人持有收债人的充能。','<li><b>2026-12-29 · tv 392</b> 更正 tv 370。翡翠自选收债人，或六魂因队友获得收债人时，普攻和终结技每命中一名敌人获得 2 点充能。一魂命中 1 / 2 名敌人再加 2 / 1 点。天赋追击不充能。沿用现有收债人效果和开关。</li>','2026-12-29 tv 392（tools/fix392.py）按翡翠 OnAfterAttack 修正本人收债人基础及一魂充能。')
