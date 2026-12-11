"""tv 340（2026-12-11，用户要求：按攻击段数做）
- 新数据 `const HITS`（tools/build_hits.py 生成：官方 ConfigAbility/Avatar/*_Ability.json 每次攻击的 HitSplitRatio）：{角色: {伤害键: [打主目标的各段比例]}}，
  只收 2 段以上、各段相加 ≈ 100% 的（53 个技能；群攻一段、弹射、对不上的不收）。
- 用它做：
  ① 打出破韧的那一次攻击：游戏里按每段结算，破韧那段之后的段数已是弱点击破状态、算超击破。toughHit 对主目标按 HITS 的比例找到破韧那一段，剩下的削韧值转超击破（以前整次都不算）。
  ② 毁烬焚骨的大公 4 件“追加攻击每造成 1 次伤害攻击力 +6%，最多 8 次”：新字段 hitsF（DB hf2）= 每段几 %，叠层 = 装备者追加攻击（伤害键 f）的段数（HITS；弹射类按原文：雪衣 3、砂金 7、大丽花 5），最多 8 层；没有资料按 1 段。默认开。
  ③ 丹恒•饮月【亢心】“每段攻击后获得 1 层，伤害 +10%（5 魂 11%），最多 6 层，持续到自身回合结束”、1 魂“可叠加层数 +4，每段攻击额外获得 1 层”：
     以前按满层手动开。现在天赋那条是标记（rx kx，默认开），dmgCalc 按这次攻击的段数逐段算：第 j 段吃到前 j−1 段攻击获得的层数（1 魂每段 2 层、上限 10），按各段比例加权进增伤。1 魂那条满层增伤删掉。
     （每次攻击从 0 层算；同一回合里先开大再普攻时，普攻开始时其实已有层数，没算。）
"""
import sys, os, json, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 340
F = Fix(sys.argv[1], TV, sys.argv[2])
H = json.load(open(sys.argv[3], encoding='utf-8'))
HT = {}
for t, ks in H.items():
    for k, v in ks.items():
        m = v['m']
        if len(m) >= 2 and all(isinstance(x, (int, float)) for x in m) and 0.97 < sum(m) < 1.03:
            HT.setdefault(t, {})[k] = [round(x, 4) for x in m]
assert HT['1213']['b2'] == [0.33, 0.33, 0.34], HT.get('1213')
print('HITS', sum(len(v) for v in HT.values()))
line = '\nconst HITS = ' + json.dumps(HT, separators=(',', ':')) + ';   // 攻击分段：tools/build_hits.py 生成（官方 ConfigAbility 的 HitSplitRatio），{角色: {伤害键: [打主目标的各段比例]}}，tv 340'
i = F.s.index('const TGH = '); j = F.s.index('\n', i)
F.s = F.s[:j] + line + F.s[j:]
# ① 破韧那一段之后转超击破
F.rep('''        if (!was) {
          if (en.tcur == null) en.tcur = mx;
          en.tcur -= amt; lastCut += amt;
          if (en.tcur <= 1e-9) doBreak(en, o, el || "物", mx);''',
'''        let sbRest = 0;   // 这次攻击打出破韧之后剩下的段数的削韧值（按官方分段，tv 340）
        if (!was) {
          if (en.tcur == null) en.tcur = mx;
          const t0 = Math.max(0, en.tcur), sp = i === 0 && T0 ? (HITS[String(T0.id)] || {})[key] : null;
          en.tcur -= amt; lastCut += amt;
          if (en.tcur <= 1e-9) { doBreak(en, o, el || "物", mx); if (Array.isArray(sp)) { let c = 0; for (const x of sp) { c += x * amt; if (c >= t0 - 1e-9) break; } sbRest = Math.max(0, amt - c); } }''')
F.rep('''        if (sbk > 0 && (was || sbA)) {   // 超击破：这次攻击的削韧值（每 10 点韧性 = 这里的 30）× 倍率
          const r = { t, uid: o.id, en: en.id, k: "超击破", mult: amt / 30 * sbk / 100,''',
'''        if (sbk > 0 && (was || sbA || sbRest > 1e-9)) {   // 超击破：这次攻击的削韧值（每 10 点韧性 = 这里的 30）× 倍率；破韧这次只算破韧那段之后的（tv 340）
          const amtS = was || sbA ? amt : sbRest;
          const r = { t, uid: o.id, en: en.id, k: "超击破", mult: amtS / 30 * sbk / 100,''')
F.rep('addLog(`${o.name} 对 ${en.name} 造成超击破伤害（削韧 ${fmt(amt / 3, 1)} 点 × ${fmt(sbk, 1)}%）`',
      'addLog(`${o.name} 对 ${en.name} 造成超击破伤害（削韧 ${fmt(amtS / 3, 1)} 点 × ${fmt(sbk, 1)}%${was || sbA ? "" : "，打出破韧之后的段"}）`')
# ② 毁烬焚骨的大公
R = {r['id']: r for r in F.DB['relics']}
E = R[115]['p4']['eff']; assert len(E) == 1 and E[0]['v'] == 48
E[0].pop('off', None); E[0]['hf2'] = 6
E[0]['n'] = '4件：追加攻击每造成 1 次伤害攻击力提高 6%，最多 8 次，持续 3 回合（按装备者追加攻击的段数叠层，官方分段数据）'
F.rep('if (x.nsa) e.nsAs = 1;', 'if (x.nsa) e.nsAs = 1; if (x.hf2) e.hitsF = x.hf2;')
F.rep('    const doDBuf = (eff, src, srcColor, v) => {', '''    const HFX = { "1214": 3, "1304": 7, "1321": 5 };   // 弹射类追加攻击的段数（官方原文；HITS 里没有）
    const fuaHits = u => { const id = String((tplOf(ownerOf(u) || u) || {}).id || ""); const sp = (HITS[id] || {}).f; return Array.isArray(sp) ? sp.length : HFX[id] || 1; };
    const doDBuf = (eff, src, srcColor, v) => {''')
F.rep('    const doDBuf = (eff, src, srcColor, v) => {\n', '    const doDBuf = (eff, src, srcColor, v) => {\n      if (eff.hitsF && src) v = num(eff.hitsF) * Math.min(8, fuaHits(src));   // 毁烬焚骨的大公：按追加攻击段数叠层（tv 340）\n')
# ③ 丹恒•饮月【亢心】
c = F.C[1213]; new = copy.deepcopy(c['eff']); ren = {}
for e in new:
    if e.get('bk') == 'kx':
        o = e['n']; e.clear(); e.update({"y": "dbuf", "t": "start", "tg": "self", "m": "rx", "sc": "kx", "v": 1, "d": 0, "bk": "kx",
            "n": "天赋：每段攻击后获得 1 层【亢心】，伤害 +10%（5 魂 11%），最多 6 层（1 魂 10 层、每段 2 层），持续到回合结束（按这次攻击的官方分段逐段算）"}); ren[o] = e['n']
assert len(ren) == 1
F.rebuild(1213, new, rename=ren)
for r in range(1, 7):
    ee = F.eid(1213, r)['eff']; n0 = len(ee)
    ee[:] = [e for e in ee if e.get('bk') != 'kx1']
    if len(ee) != n0: print('E%d 去掉 kx1' % r)
F.rep('    let cr = num(u.cr, 5) + D("cr"), cd = num(u.cd, 50) + D("cd"), bonus = num(u.dmg, 0) + D("dmg"), defI = D("defIg") + num(e.defIg);\n',
      '    let cr = num(u.cr, 5) + D("cr"), cd = num(u.cd, 50) + D("cd"), bonus = num(u.dmg, 0) + D("dmg"), defI = D("defIg") + num(e.defIg);\n'
      '    if (tidOf(u) === "1213" && DB0.some(x => x[0] === "rx" && x[1] === "kx" && num(x[2]) > 0) && !e.dot && !e.brk) {   // 丹恒•饮月【亢心】：按官方分段逐段叠层（tv 340）\n'
      '      const sp = (HITS["1213"] || {})[e.key] || [1], E1 = num(u.eid) >= 1, cap = E1 ? 10 : 6, g = E1 ? 2 : 1, per = num(u.eid) >= 5 ? 11 : 10;\n'
      '      bonus += sp.reduce((p, x, j) => p + x * Math.min(cap, j * g) * per, 0); }\n')
log = """<li><b>2026-12-11：tv 340（tools/fix340.py、build_hits.py）</b>。<b>攻击段数</b>：从官方技能动作配置里读出每个技能打主目标的分段比例（53 个多段技能，新数据表 HITS）。用它做了三件事：① <b>打出破韧的那一次攻击</b>：破韧那段之后剩下的段数已经是弱点击破状态，削韧值转超击破（以前整次都不算）；② <b>毁烬焚骨的大公</b> 4 件按装备者追加攻击的实际段数叠攻击力（每段 6%，最多 8 层），默认开（以前按 8 段写、默认关）；③ <b>丹恒•饮月【亢心】</b>按这次攻击的段数逐段叠层（每段后 1 层，1 魂 2 层、上限 10），各段按比例吃到当时的层数（以前按满层手动开）。<b>对已有配置</b>：有超击破的队伍伤害会变高；穿毁烬焚骨的大公、用丹恒•饮月的伤害会变（饮月的“亢心”以前没开的现在默认按段算）。行动轴不变。</li>"""
record = "2026-12-11：tv 340（tools/fix340.py）。HITS 分段表；破韧那段之后转超击破；大公 hf2；饮月亢心逐段。"
F.finish('攻击段数（超击破 / 毁烬焚骨的大公 / 丹恒•饮月亢心）', log, record)
p = sys.argv[1]; s = open(p, encoding='utf-8', newline='').read()
a0 = f'function fixTpl{TV}(s) {{ const keep = S; S = s; try {{ fixTpl(s, TPLFIX{TV}); }}'
assert s.count(a0) == 1
s = s.replace(a0, a0[:-1] + ' for (const u of s.units) if (u.kind === "ally" && !u.sm && u.r4 && +u.rA === 115) applyEquip(u); }')
open(p, 'w', encoding='utf-8', newline='').write(s)
print('done', TV)
