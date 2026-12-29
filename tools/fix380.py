from fixlib import Fix
import sys
F=Fix(sys.argv[1],380,None)
rep=F.rep
rep('      if (iH != null) { const iA = K.find', '''      // Monster_W2_Xuanlu_02_AI：首次出手进入复还，后续沿用原循环，手排出招优先。
      if (en.mon==="缃叶之杪" && sameQ(en,seq) && K.includes(1398)) {
        const n=num(en.leafTurn); en.leafTurn=n+1;
        return n ? seq[(n-1)%seq.length] : 1398;
      }
      if (iH != null) { const iA = K.find''')
rep('        if (actor.ctr) { actor.ctr = null;', '        if (actor.ctr && !actor.ctr.untilBreak) { actor.ctr = null;')
rep('actor.ctr = { k: sk.ctr, n:', 'actor.ctr = { k: sk.ctr, untilBreak: actor.mon==="缃叶之杪" && skI===1398, n:')
rep('    const doBreak = (en, o, el, mx) => {','''    const doBreak = (en, o, el, mx) => {
      if (en.ctr?.untilBreak) {
        en.ctr=null;
        marks.push({t,uid:en.id,label:"反击状态结束",color:"var(--enemy)",from:"弱点击破"});
        addLog(en.name+" 被击破，解除【复还】",false,"var(--enemy)");
      }''')
rep('    const resetEnemyEffects = en => {','''    const resetEnemyEffects = en => {
      en.ctr=null; delete en.leafTurn;''')
F.finish('第 241 批，缃叶之杪复还。','<li><b>2026-12-29 · tv 380</b> 按已核对的缃叶之杪 AI，普通版默认首次行动施放【复还】，直至弱点击破才解除，击破该次不反击。保留手排优先和后续原循环。重新登场清除旧反击状态。未改幻象、不老仙版或添加未知增攻数值。</li>','2026-12-29 tv 380（tools/fix380.py）普通缃叶之杪首次复还及击破解除，复活清空旧反击状态。')
