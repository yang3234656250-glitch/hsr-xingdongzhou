"""Monster_AML_Boss_00_Ability_IF 三个部件的 OnHPChange → PartLoseHpValue → LoseHP。
与铁墓不同，无 OnHPOverflow。仅关联末日幻影部件，不使用普通末日兽专属卡。"""
from fixlib import Fix
import sys
F=Fix(sys.argv[1],394,None)
rep=F.rep
m=F.grab("MON")
assert m["sk"][138]["n"]=="古兽余威" and "损失相等" in m["sk"][138]["d"]
m["sk"][138]["utg"]=["反物质引擎","灾虐的右手","黎明的左手"]
F.put("MON",m)
rep('      const p=monOf(part)?.p;\n      if (!p) return;', '''      const p=monOf(part)?.p;
      if (MON.sk[138].utg.includes(part.mon)) {
        const hosts=U.filter(z=>z.kind==="enemy" && !z.gone && (z.mon==="诛尽杀绝的灭星兽" || z.mon==="末日兽"));
        return hosts.length===1 && hosts[0].mon==="诛尽杀绝的灭星兽" && hosts[0].ehx>0 ? hosts[0] : null;
      }
      if (!p) return;''')
rep('const coreLoss = (part,amount,killer,pending) => {','const coreLoss = (part,amount,lost,killer,pending) => {')
rep('coreLoss(en,a,killer,pending);','coreLoss(en,a,lost,killer,pending);')
rep('      addLog(boss.name+"【三千万转，罪业回环】','''      if (boss.mon==="诛尽杀绝的灭星兽") {
        addLog(boss.name+"【古兽余威】随"+part.name+"实际损失 "+fmt(lost,1)+" 点生命值",false,"var(--enemy)");
        hurtEnemy(boss,lost,killer,true,pending);
        return;
      }
      addLog(boss.name+"【三千万转，罪业回环】''')
rep('!(a > 0) || utgOn(en)) return;', '!(a > 0) || (!linkedLoss && utgOn(en))) return;')
rep('hurtEnemy(z, Math.max(0, z.ehc) + 1e-6, killer);   // 技能结束后转阶段','hurtEnemy(z, Math.max(0, z.ehc) + 1e-6, killer,utgOn(z));   // 已由部件触发的致命扣血不受不可选中限制')
F.finish('第 255 批，末日幻影灭星兽的部件与本体。','<li><b>2026-12-30 · tv 394</b> 诛尽杀绝的灭星兽与反物质引擎、灾虐的右手、黎明的左手同场时，部件未全部退场前本体不能直击，按部件实际掉血同步扣血，不计溢出。银狼强普按技能结束时点换血条。仅放首领、使用普通末日兽专属部件或存在多个可能归属时不联动。</li>','2026-12-30 tv 394（tools/fix394boss.py）按古兽余威及 OnHPChange 处理末日幻影灭星兽同步扣血。')
