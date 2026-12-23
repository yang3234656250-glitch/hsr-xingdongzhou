"""tv 361。python -B tools/fix361.py index.html ../data ../mondata"""
import sys
from fixlib import Fix
from monlib import Mon
F=Fix(sys.argv[1],361,sys.argv[2])
M=Mon(sys.argv[3])
mon=F.grab('MON')
sk=mon['sk']
rep=F.rep
def param(i,sid,n=0):
    x=M.MS[sid]
    assert M.T(x['SkillName'])==sk[i]['n'],(i,sid)
    return x['ParamList'][n]['Value']

# W1_Mecha01_02 Skill01/02/03_Insert_Phase01：BP 与 AddValue。
sk[1076]['prizes']=[1077,1078,1079]
sk[1077]['prizeBP']=param(1077,300202003)
sk[1078]['prizeE']=param(1078,300202004)
sk[1079].update(prizeBP=param(1079,300202005),prizeE=param(1079,300202005,1))
# IronTombCore 03/05 取目标 MaxSP。08 需逻各斯仍可行动。Gluttony 取 FixedAddMaxSPRatio。
for i,sid,n in [(96,403501003,1),(98,403501005,1),(1373,403501205,1),(101,403501008,2),(1376,403501208,2),(1259,503501213,1),(1264,503502003,1)]:
    sk[i]['fixedRatio']=-param(i,sid,n)
for i in [101,1376]:sk[i]['needLogos']=1
sk[358]['fixedE']=-param(358,803401203,1)
sk[1494]['fixedE']=-param(1494,801220401)
assert sk[1494]['fixedE']==-param(1494,801220501)
for i in [96,1494]:sk[i]['energyOne']=1
# 只有状态操作，无攻击伤害事件。保留卡片上手填的效果，不触发反击、受击等。
for i in [343,561,584,700,701,702,831,835,1335]:
    assert sk[i]['n'] in ['愤怒指令','殊死御侮皆临荣光','宁静禁令','缴械禁令','缄默禁令']
    sk[i]['statusOnly']='all'
for i in [8,173,226,657,968,1239,1249,1366,1420,1426,1494]:
    assert sk[i]['sp']==0 and '伤害' not in sk[i]['d']
    sk[i]['statusOnly']='selected'
# ConfigAI 中 Skill06 是层数为零 / 没有风化目标时的失败动作。保留技能编号、出招顺序。
for i in (643,870):
    assert sk[i]['n'] in ['风落暴矢','黄金年代的解放']
    sk[i]['missAction']=1
    sk[i]['d']='没有处于风化状态的目标，施放失败。' if i==643 else '没有剩余追忆刻度，施放失败。'
    sk[i]['sp']=0
    for o in mon['m']:
        if i in o.get('k',[]):o.get('x',{}).pop(str(i),None)
# Monster_AML_Minion02_00_PassiveSpeedUp 在 OnAfterAttack 叠层。
v,d,n=[x['Value'] for x in M.MS[801201003]['ParamList']]
assert [v,d,n]==[.35,2,3]
assert sk[1162]['d']=='施放攻击后使自身速度提高。'
sk[1162]['afterSpeed']=[round(v*100),d,n]
F.put('MON',mon)

rep('const targets = sk.giveER ? (main ? [main] : []) : pool;', '''const targets = sk.giveER || sk.energyOne ? (main ? [main] : []) : pool;
        if (sk.needLogos && !U.some(z => z.kind === "enemy" && !z.gone && !z.zcS && z.mon?.startsWith("被操弄的逻各斯"))) return;''')
rep('else if (sk.giveER && !main)', 'else if ((sk.giveER || sk.energyOne) && !main)')
rep('未指定单体目标，未回能','未指定单体目标，未改变能量')
rep('          const xr = eHitOn ? ((monOf(actor)', '''          const statusTargets = sk.statusOnly === "all" ? pool : tgs;
          if (sk.statusOnly || sk.missAction) tgs = [];
          if (sk.missAction) addLog(`${actor.name}【${sk.n}】：${sk.d}`, false, "var(--enemy)");
          const xr = eHitOn ? ((monOf(actor)''')
rep('enemyDebuff(actor, tgs, (actor.skx || {})[skIdx], "sk" + skIdx);','''enemyDebuff(actor, sk.statusOnly ? statusTargets : tgs, (actor.skx || {})[skIdx], "sk" + skIdx);
          if (tgs.length && !actor.gone) for (const i of monOf(actor)?.p || []) {
            const bonus = MON.sk[i]?.afterSpeed;
            if (!bonus) continue;
            const [value,duration,stack] = bonus;
            apply({id:"afterSpeed"+i,type:"spd",mode:"pct",value,duration,stack,count:"own",lsEnd:1,target:actor.id,note:"攻击后加速"},actor,actor.color);
          }''')
rep('    let killRec = null;', '    let killDetail = null;\n    let killRec = null;')
rep('try { go(one(r, () => dotDmgOf(r, w)), r.uid, byId[r.en]); } finally { killK = "a"; }','try { killDetail = r; go(one(r, () => dotDmgOf(r, w)), r.uid, byId[r.en]); } finally { killDetail = null; killK = "a"; }')
anchor='    const settleBet = (en, k) => {'
rep(anchor,'''    const vending = (en, prizes, killer) => {
      if (!killer || killer.kind !== "ally") return;
      const act = killRec?.act, sm = byId[killRec?.uid]?.sm, sup = killDetail?.sup;
      const basic = ["basic","ebasic"].includes(act) || ["b","b2"].includes(sup);
      const dot = ["turn","det","direct"].includes(killDetail?.why);
      const skill = ["skill","fskill"].includes(act) || ["s","s2","f","m"].includes(sup);
      const fua = killK === "f" || sm?.fua || (killK === "u" && fx(killer,"ult").some(e=>e.type === "fua" && e.mode === "as"));
      const ix = basic || dot ? 0 : skill || sm?.mem || fua ? 1 : killK === "u" ? 2 : -1;
      const reward = MON.sk[prizes[ix]];
      if (!reward) return;
      const why = en.name + "【" + reward.n + "】", changes = [];
      if (reward.prizeBP) {
        const before = sp;
        sp = Math.min(spLim(),sp + reward.prizeBP);
        changes.push(`战技点 ${before} → ${sp}`);
      }
      if (reward.prizeE) for (const u of U) if (hasEnergy(u) && !noStdE(u) && !u.gone && !u.domP && !u.stP) {
        const before = u.e;
        curWhy = why;
        addEnergy(u,reward.prizeE,true);
        changes.push(`${u.name} 能量 ${fmt(before,1)} → ${fmt(u.e,1)}`);
      }
      addLog(why + "：" + changes.join("、"), false, "var(--enemy)");
    };
''' + anchor)
rep('if (k?.bet) settleBet(en, k);','if (k?.prizes) vending(en, k.prizes, killer); if (k?.bet) settleBet(en, k);')
F.finish('第 223 批，敌人攻击判定、加速与结算',
 '<li><b>2026-12-23 · tv 361</b> 按敌人战斗配置修正幸运贩售的击杀奖励、反造物主等的扣能、虚卒掠夺者攻击后加速。纯状态技和两种施放失败的动作不再触发受击。保留既有出招表和手填值，行动顺序与回能可能变化。</li>',
 '2026-12-23 tv 361（tools/fix361.py，敌人第 34 批）技能事件、幸运贩售与扣能。')
