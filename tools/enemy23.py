"""敌人第 23 批（2026-12-11 晚，每日敌人任务，没改 tv：只加 MON / STG 字段 + 伤害显示读它，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy23.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig
  ChallengeMazeConfig ChallengeStoryMazeConfig ChallengeBossMazeConfig ChallengePeakConfig）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条：没有新敌人。
B. 敌人的属性抗性（官方 MonsterConfig.DamageTypeResistance）以前没用：伤害显示一律“弱点 0、其他按伤害设置的抗性（默认 20%）”。
   官方数据里很多首领 / 精英对自己的属性是 40%～60%（可可利亚 冰 60% 物 40% 风 40% 等），个别弱点是 −20% 或 20%。
   - MON.m[].rs = {属性首字: 抗性 %}：只记官方明确写了、并且和“弱点 0 / 其他 20%”不同的属性
     （官方没列出的属性不当 0，仍按伤害设置——列表不完整的 千面斯科特 等 28 个模板没有数据可用，不写）。
     每个模板按“名字 + 弱点 + 速度 + 韧性 + 攻击 + 生命 全一致”的官方配置取（找不到再放宽到 名字 + 弱点 + 速度 + 韧性、名字 + 弱点），
     候选配置的抗性必须完全一致才写；不一致的 7 个（杰帕德（幻象）、破晓战队•苍翼 / •赤焰、助手涂鸦 三个、蕉研组的财富蕉师）不写，记进清单。
   - STG：当期关卡里实际用的配置和模板不同的（破晓战队•苍翼 量 80、•赤焰 火 80、助手涂鸦•赶稿 冰 −20 雷 −20 风 80），
     在 STG 条目上写 rs，“换上这一波敌人”时写到卡片 u.srs（applyMon 清掉，同 stw）。
   - 伤害显示：dmgCalc 主目标的抗性、resMEl（别的属性的附加伤害）按 rs：当前是不是弱点和模板一致时才用官方值
     （银狼植入的弱点仍按 0）；勾了「命中弱点」、银狼LV.999 6 魂【禁限弱点】的算法不变；多目标加权 gOf 仍按主目标的抗性（和以前一样）。
   只影响伤害显示；开了“我方伤害扣敌人生命值”时敌人被打死的时间会跟着变。
（推不上仓库，2026-12-11 白天按项目文档转录合回。）
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, WK, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 23 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
assert len(MON['m']) == 505 and len(MON['sk']) == 1438, (len(MON['m']), len(MON['sk']))
M = Mon(D); T = M.T; L = M.L

# ---- A：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    assert max(x[k] for x in L(f)) == v, f


# ---- B：抗性 ----
def dev(mc):
    r = mc.get('DamageTypeResistance')
    if not r: return None
    w = set(mc.get('StanceWeakList', [])); o = {}
    for x in r:
        e = x['DamageType']; v = num(round(x['Value'].get('Value', 0) * 100, 4))
        if v != (0 if e in w else 20): o[WK[e]] = v
    return o


J = lambda d: json.dumps(d, sort_keys=True, ensure_ascii=False)
byname = collections.defaultdict(list)
for mid in M.MC: byname[M.name(mid)].append(mid)


def cands(m):
    c = byname.get(m['n']) or byname.get(re.sub(r'（[^（）]*）$', '', m['n'])) or []
    def ok(mid, lvl):
        mc = M.MC[mid]; st = M.stats(mid); w = ''.join(WK[x] for x in mc.get('StanceWeakList', []))
        k = [w == m.get('w', ''), num(M.rawspd(mc)) == m['s'], st['tn'] == m.get('tn', st['tn']),
             abs(st['a'] - m['a']) < 1e-3, abs(st['h'] - m['h']) < 1e-2]
        return all(k[:lvl])
    for lvl in (5, 3, 1):
        cc = [x for x in c if ok(x, lvl)]
        if cc: return cc
    return []


RS, AMB = {}, []
for i, m in enumerate(MON['m']):
    assert 'rs' not in m
    ds = {J(dev(M.MC[x])) for x in cands(m) if dev(M.MC[x]) is not None}
    if len(ds) > 1: AMB.append(m['n']); continue
    if ds:
        d = json.loads(ds.pop())
        if d: RS[i] = d; m['rs'] = {k: d[k] for k in '物火冰雷风量虚' if k in d}
assert len(RS) == 100 and len(AMB) == 7, (len(RS), AMB)
assert MON['m'][54]['n'] == '可可利亚' and RS[54] == {'冰': 60, '物': 40, '风': 40}, RS.get(54)

# STG：当期关卡实际配置
mS = grab(s, 'STG', r'\['); STG = json.loads(mS.group(2))
GN2 = [(T(g['GroupName']), g['GroupID']) for n in ('ChallengeGroupConfig', 'ChallengeStoryGroupConfig', 'ChallengeBossGroupConfig') for g in L(n)]
ST = {x['StageID']: x for x in L('StageConfig')}
MZ = [x for n in ('ChallengeMazeConfig', 'ChallengeStoryMazeConfig', 'ChallengeBossMazeConfig') for x in L(n)]
PK = {p['ID']: p for p in L('ChallengePeakConfig')}; PG = {p['ID']: p for p in L('ChallengePeakGroupConfig')}
fix = collections.Counter()
for g in STG:
    mm = re.search(r'「(.*?)」', g['g']); gids = [v for k, v in GN2 if mm and k == mm.group(1)]
    evs = [e for mz in MZ if mz.get('GroupID') in gids for e in mz.get('EventIDList1', []) + mz.get('EventIDList2', [])]
    if '异相仲裁' in g['g']:
        pg = PG[10] if '落叶归根' in g['g'] else PG[11]
        evs += [e for pid in pg['PreLevelIDList'] + [pg['BossLevelID']] for e in PK[pid]['EventIDList']]
    assert evs, g['g']
    used = collections.defaultdict(set)
    for ev in evs:
        for w in ST[ev]['MonsterList']:
            for v in w.values():
                if isinstance(v, int) and v: used[M.name(v)].add(v)
    for f in g['f']:
        for h in f['h']:
            for w in h:
                for e in w:
                    if e['i'] < 0 or e['n'] not in used: continue
                    ds = {J(dev(M.MC[x])) for x in used[e['n']] if dev(M.MC[x]) is not None}
                    if not ds: continue
                    assert len(ds) == 1, (e['n'], ds)
                    d = json.loads(ds.pop()); tpl = MON['m'][e['i']].get('rs', {})
                    if d != tpl:
                        assert 'rs' not in e; e['rs'] = {k: d[k] for k in '物火冰雷风量虚' if k in d}; fix[e['n']] += 1
assert set(fix) == {'破晓战队•苍翼', '破晓战队•赤焰', '助手涂鸦•赶稿'}, fix
print('STG rs', dict(fix))

s = s[:mS.start(2)] + json.dumps(STG, ensure_ascii=False, separators=(',', ':')) + s[mS.end(2):]
mM = grab(s, 'MON', r'\{')
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


# monOf：u.srs（按关卡的抗性）
rep('en.__mon = (en.mon && (m0 => m0 && en.stw != null ? Object.assign({}, m0, { w: String(en.stw) }) : m0)(MON.m.find(m => m.n === en.mon)))',
    'en.__mon = (en.mon && (m0 => m0 && (en.stw != null || en.srs != null) ? Object.assign({}, m0, en.stw != null ? { w: String(en.stw) } : {}, en.srs != null ? { rs: en.srs } : {}) : m0)(MON.m.find(m => m.n === en.mon)))')
rep('    delete u.stw;   // 关卡配置的弱点只跟“换上这一波敌人”放上来的那个模板\n',
    '    delete u.stw; delete u.srs;   // 关卡配置的弱点 / 抗性只跟“换上这一波敌人”放上来的那个模板\n')
rep('if (m.w != null) u.stw = m.w; if (m.tn != null) u.tough = m.tn;',
    'if (m.w != null) u.stw = m.w; if (m.rs) u.srs = m.rs; if (m.tn != null) u.tough = m.tn;')
# edbAll：每个敌人的官方抗性
rep('w0: Object.fromEntries(ens.map(z => [z.id, (m => m && m.w ? String(m.w) : null)(monOf(z))])),',
    'w0: Object.fromEntries(ens.map(z => [z.id, (m => m && m.w ? String(m.w) : null)(monOf(z))])), rs: Object.fromEntries(ens.map(z => [z.id, (m => m && m.rs ? m.rs : null)(monOf(z))])),')
# dmgCalc：主目标抗性
rep('''    const res = swE >= 6 ? res6(cfg.weak || (wT0 != null && !!ELo && wT0.includes(ELo)) ? 0 : num(cfg.res))
      : cfg.weak || (w0 != null && !!ELo && w0.includes(ELo)) ? 0 : num(cfg.res);''',
    '''    // MON.rs / u.srs：官方抗性（只记和“弱点 0 / 其他 20%”不同的属性）；当前是不是弱点和模板一致时才用（植入的弱点仍按 0），银狼LV.999 6 魂不用（敌人第 23 批）
    const rsAt = (EAx, id, el, wk) => { if (swE >= 6 || !el || !EAx || !EAx.rs || id == null) return null; const R = EAx.rs[id], W0 = EAx.w0 && EAx.w0[id]; if (!R || R[el] == null || W0 == null) return null; return W0.includes(el) === wk ? num(R[el]) : null; };
    const id0 = EAm && EAm.ord && EAm.ord.length ? EAm.ord[0] : null;
    const res = swE >= 6 ? res6(cfg.weak || (wT0 != null && !!ELo && wT0.includes(ELo)) ? 0 : num(cfg.res))
      : cfg.weak ? 0 : (w0 != null && !!ELo && w0.includes(ELo)) ? (rsAt(EAm, id0, ELo, true) ?? 0) : (rsAt(EAm, id0, ELo, false) ?? num(cfg.res));''')
# resMEl：别的属性的附加伤害
rep('        const r0 = weak ? 0 : num(cfg.res);\n',
    '        const r0 = (id != null ? rsAt(EA0, id, el, weak) : null) ?? (weak ? 0 : num(cfg.res));   // 官方抗性（敌人第 23 批）\n')
# 敌人卡：显示官方抗性
rep('''${u.stw != null ? "（按关卡）" : ""}` : "")(MON.m.find(m => m.n === u.mon))}''',
    '''${u.stw != null ? "（按关卡）" : ""}` : "")(MON.m.find(m => m.n === u.mon))}${(m => (r => r && Object.keys(r).length ? ` · 抗性 ${Object.entries(r).map(([k, v]) => k + " " + v + "%").join("、")}（官方${u.srs != null ? "，按关卡" : ""}；其余弱点 0、非弱点按伤害设置）` : "")(u.srs ?? (m && m.rs)))(MON.m.find(m => m.n === u.mon))}''')
rep('<label for="dg-res">抗性 % ',
    '<label for="dg-res" title="非弱点属性的抗性。敌人模板有官方抗性数据、和 20% 不同的属性按官方（敌人卡上写着），其余按这里">抗性 % ')
rep('敌人等级读敌人卡，抗性默认 20%、命中弱点勾上按 0。',
    '敌人等级读敌人卡，抗性默认 20%（敌人模板有官方抗性、和 20% 不同的属性按官方，敌人卡上写着）、命中弱点勾上按 0。')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 23 批', len(RS), '个模板')
