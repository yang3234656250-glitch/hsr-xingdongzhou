from fixlib import Fix
import sys
F=Fix(sys.argv[1],381,None)
rep=F.rep
rep('    const aiPick = (en, seq) => {','''    const deerAI = en => en.mon==="弗有垂暮的不老仙" && Array.isArray(en.seq) && sameQ(en,en.seq);
    const deerStop = en => {
      if (!deerAI(en)) return;
      // AIFlag 2 / 4 / 6 被打断时回到这一对的第一招。已经排在队首的第二招取消。
      if (num(en.deerStep)%2) en.deerStep--;
      if (en.dblI && en.zpre===-Infinity) postpone(en,10000);
      en.dblI=0; en.again=false;
    };
    const aiPick = (en, seq) => {''')
rep('      // Monster_W2_Xuanlu_02_AI', '''      if (deerAI(en) && sameQ(en,seq)) {
        const i=num(en.deerStep)%seq.length;
        en.deerStep=(i+1)%seq.length;
        return seq[i];
      }
      // Monster_W2_Xuanlu_02_AI''')
rep('    const doBreak = (en, o, el, mx) => {','    const doBreak = (en, o, el, mx) => {\n      deerStop(en);')
rep('            tg.frozen = true; marks.push','            deerStop(tg); tg.frozen = true; marks.push')
rep('en.ctr=null; delete en.leafTurn;', 'en.ctr=null; delete en.leafTurn; delete en.deerStep;')
rep('      if (!vr && (en.tf ?? en.dice)) {','''      if (!vr && deerAI(en)) {
        en.dblI=0; en.again=false; en.sqo=-num(en.turns);
        if (!en.tf && en.moX==null) pull(en,10000);
      }
      if (!vr && (en.tf ?? en.dice)) {''')
rep('        if (actor.ctr && !actor.ctr.untilBreak)', '''        if (deerAI(actor)) rec.deerPhase=num(actor.ph);
        if (actor.ctr && !actor.ctr.untilBreak)''')
rep('      if (FG) { actor.dist = actor.fSv;', '''      const deerShift=rec.deerPhase!=null && rec.deerPhase!==num(actor.ph);
      const deerHalt=rec.deerPhase!=null && (deerShift || rec.frz || actor.broken || actor.frozen);
      const deerDelay=deerHalt && actor.broken ? Math.max(0,actor.dist) : 0;
      if (FG) { actor.dist = actor.fSv;''')
rep('      if (FG && FG.n2 > 1) {','''      if (deerHalt) {
        deerStop(actor);
        if (deerShift && actor.moX==null) pull(actor,10000);
        else if (deerDelay) postpone(actor,deerDelay);
      }
      else if (FG && FG.n2 > 1) {''')
F.finish('第 242 批，不老仙连续出招中断与转阶段。','<li><b>2026-12-29 · tv 381</b> 按已核对的不老仙 AI，默认六招按三组轮转。首招被击破或冻结后不接第二招，恢复后从该组开头继续。转阶段重置出招并立即行动。手排循环及召唤规则不变。</li>','2026-12-29 tv 381（tools/fix381.py）不老仙默认出招被打断后重试，转阶段归位。')
