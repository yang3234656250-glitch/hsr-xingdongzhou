"""敌人第 36 批（2026-12-26 晚，每日敌人任务，tv 366；2026-12-27 按项目文档合回仓库，说明从简，全文见项目文档和 AGENTS.md）。
用法：python3 -I tools/enemy36.py index.html <官方数据目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json、TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup HardLevelGroup StageConfig TextMapCHS
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengeMazeConfig ChallengeStoryMazeConfig
  ChallengeBossMazeConfig ChallengePeakConfig ChallengePeakGroupConfig；
  cfg/ 下放 Config/ConfigAI/Monster_W2_Xuanlu_00_AI_IF.json 和 Config/ConfigCharacter/Monster/Monster_W2_Xuanlu_00_Config_IF.json）
A. 新一期深渊：STG 每种保留最近两期（先用同一函数重算旧的几组验证公式）。
B. 弗有垂暮的不老仙按官方 AI：默认出招 q、每回合行动 2 次（MON.m.apt）、被动召唤（MON.m.smP），旧默认记在 oldSeq366 给迁移用。
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, num, WK

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
TV = 366
M = Mon(D); V = M.V; T = M.T; L = M.L
s, crlf = page(P)
assert f'if (s.tv >= {TV - 1}) return;' in s, f'页面 tv 不是 {TV - 1}'
assert '敌人第 36 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2))
mS = grab(s, 'STG', r'\['); STG = json.loads(mS.group(2))
assert len(MON['m']) == 542 and len(MON['sk']) == 1564, (len(MON['m']), len(MON['sk']))
untag = lambda x: re.sub(r'<[^>]+>', '', x or '')
ST = {st['StageID']: st for st in L('StageConfig')}
HL = {(h['HardLevelGroup'], h['Level']): h for h in L('HardLevelGroup')}
W = lambda mid: ''.join(WK[x] for x in M.MC[mid].get('StanceWeakList', []))
SKN = lambda mid: {y for y in (untag(T(M.MS[x]['SkillName'])) for x in M.MC[mid].get('SkillList', []) if x in M.MS and T(M.MS[x].get('SkillName'))) if y.strip()}
MSK = lambda m: {x for x in (MON['sk'][i]['n'] for i in m.get('k', []) + m.get('p', [])) if x.strip()}
byn = collections.defaultdict(list)
for mid, mc in M.MC.items():
    if mc['MonsterTemplateID'] in M.MT: byn[M.name(mid)].append(mid)


def feat(mid):
    st = M.stats(mid); return {'s': num(M.rawspd(M.MC[mid])), 'w': W(mid), 'tn': st['tn'], 'h': st['h']}


def dev(mc):   # 同 enemy23.py
    r = mc.get('DamageTypeResistance')
    if not r: return None
    w = set(mc.get('StanceWeakList', [])); o = {}
    for x in r:
        e = x['DamageType']; v = num(round(x['Value'].get('Value', 0) * 100, 4))
        if v != (0 if e in w else 20): o[WK[e]] = v
    return o


def pick(mid):   # 同 enemy6.py
    n = M.name(mid); f = feat(mid)
    c = [i for i, m in enumerate(MON['m']) if m['n'] == n and MSK(m) == SKN(mid)] or \
        [i for i, m in enumerate(MON['m']) if m['n'].startswith(n + '（') and m['n'] not in byn and MSK(m) == SKN(mid)]
    assert c, ('MON 里没有', n, mid)
    sc = lambda i: (MON['m'][i]['s'] == f['s']) + (MON['m'][i].get('w', '') == f['w']) + (MON['m'][i].get('tn') == f['tn']) + (MON['m'][i].get('h') == f['h'])
    best = max(c, key=sc); assert [sc(i) for i in c].count(sc(best)) == 1, ('对不准', n, c)
    return best


def wave(st):
    out = []
    for w in st['MonsterList']:
        wv = []
        for k in sorted(w, key=lambda k: int(k.replace('Monster', ''))):
            mid = w[k]; mc = M.MC[mid]; lv = st['Level']; i = pick(mid); m = MON['m'][i]
            sp = M.rawspd(mc) * V(M.EG.get(st.get('EliteGroup'), {}), 'SpeedRatio') * V(HL[(st.get('HardLevelGroup', 1), lv)], 'SpeedRatio') / V(HL[(1, lv)], 'SpeedRatio')
            e = {'n': m['n'], 'i': i, 's': round(sp, 2), 'lv': lv}
            if W(mid) != m.get('w', ''): e['w'] = W(mid)
            if M.stats(mid)['tn'] != m.get('tn', 0): e['tn'] = M.stats(mid)['tn']   # 模板没写 tn = 0（toughMax）
            d = dev(mc)
            if d is not None and d != m.get('rs', {}): e['rs'] = {k2: d[k2] for k2 in '物火冰雷风量虚' if k2 in d}
            wv.append(e)
        out.append(wv)
    return out


MZ = collections.defaultdict(list)
for n in ('ChallengeMazeConfig', 'ChallengeStoryMazeConfig', 'ChallengeBossMazeConfig'):
    for m in L(n): MZ[m['GroupID']].append(m)
GN = {g['GroupID']: T(g.get('GroupName')) for n in ('ChallengeGroupConfig', 'ChallengeStoryGroupConfig', 'ChallengeBossGroupConfig') for g in L(n)}


def group(gid, label):
    f = []
    for m in sorted(MZ[gid], key=lambda m: m['Floor']):
        f.append({'f': m['Floor'], 'h': [[w for ev in m.get(f'EventIDList{h}', []) for w in wave(ST[ev])] for h in (1, 2)]})
    return {'g': label, 'f': f}


PK = {p['ID']: p for p in L('ChallengePeakConfig')}
PG = {g['ID']: g for g in L('ChallengePeakGroupConfig')}
peak = lambda pids: [{'f': i + 1, 'h': [[w for ev in PK[pid]['EventIDList'] for w in wave(ST[ev])]]} for i, pid in enumerate(pids)]

# ---- A0：确认新一期 ----
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1038), ('ChallengeStoryGroupConfig', 'GroupID', 2029),
                ('ChallengeBossGroupConfig', 'GroupID', 3024), ('ChallengePeakGroupConfig', 'ID', 12)):
    assert max(x[k] for x in L(f)) == v, f
assert (GN[1038], GN[2029], GN[3023], GN[3024]) == ('往生莲华', '添笔生境', '兵锋仙客', None)
stg_of = lambda gid: [[m.get('EventIDList1'), m.get('EventIDList2')] for m in sorted(MZ[gid], key=lambda m: m['Floor'])]
assert stg_of(3024) == stg_of(3023) and stg_of(3023) != stg_of(3022)   # 3024 和 3023 同一套关卡，只放一份
assert T(PG[12]['Title']) == '喜笑与悲泣' and PG[12]['PreLevelIDList'] == [1201, 1202, 1203] and PG[12]['BossLevelID'] == 1204
assert len(M.MC) == 2791

# ---- A1：验证公式（重算现有各组必须一致） ----
labels = [g['g'] for g in STG]
assert labels == ['混沌回忆「物竞天择」', '混沌回忆「漆黑残响」', '虚构叙事「取象为文」', '虚构叙事「虚事成理」', '末日幻影「支配遗忘」', '末日幻影「领航冥茫」',
                  '异相仲裁「落叶归根」（1～3 骑士，4 王棋）', '异相仲裁·4.7 骑士（一～三）', '异相仲裁·4.7 王棋（隐藏关卡）归寂'], labels
G = {g['g']: g for g in STG}
RN = collections.Counter()
def norm(o):   # 旧 STG 里的名字按 MON 现在的名字
    if isinstance(o, dict):
        if isinstance(o.get('i'), int) and 'n' in o and o['n'] != MON['m'][o['i']]['n']: RN[(o['n'], MON['m'][o['i']]['n'])] += 1; o = dict(o, n=MON['m'][o['i']]['n'])
        return {k: norm(v) for k, v in o.items()}
    return [norm(v) for v in o] if isinstance(o, list) else o
for gid, lab in ((1036, '混沌回忆「物竞天择」'), (1037, '混沌回忆「漆黑残响」'), (2027, '虚构叙事「取象为文」'), (2028, '虚构叙事「虚事成理」'),
                 (3021, '末日幻影「支配遗忘」'), (3022, '末日幻影「领航冥茫」')):
    assert group(gid, lab) == norm(G[lab]), ('重算对不上', lab)
    G[lab] = group(gid, lab)   # 保留的组用重算的（只有名字跟着 MON 更新）
assert peak([1001, 1002, 1003, 1004]) == norm(G['异相仲裁「落叶归根」（1～3 骑士，4 王棋）']['f'])
assert peak([1101, 1102, 1103]) == norm(G['异相仲裁·4.7 骑士（一～三）']['f'])
G['异相仲裁·4.7 骑士（一～三）'] = {'g': '异相仲裁·4.7 骑士（一～三）', 'f': peak([1101, 1102, 1103])}
assert set(RN) == {('天谴先锋', '天谴先锋（虚构叙事）')}, RN

# ---- A2：新一期 ----
NEWG = [group(1038, '混沌回忆「往生莲华」'), group(2029, '虚构叙事「添笔生境」'), group(3023, '末日幻影「兵锋仙客」'),
        {'g': '异相仲裁「喜笑与悲泣」（1～3 骑士，4 王棋）', 'f': peak([1201, 1202, 1203, 1204])}]
STG = [G['混沌回忆「漆黑残响」'], NEWG[0], G['虚构叙事「虚事成理」'], NEWG[1], G['末日幻影「领航冥茫」'], NEWG[2],
       G['异相仲裁·4.7 骑士（一～三）'], G['异相仲裁·4.7 王棋（隐藏关卡）归寂'], NEWG[3]]
cnt = collections.Counter(e['n'] for g in NEWG for f in g['f'] for h in f['h'] for w in h for e in w)

# ---- B：弗有垂暮的不老仙 ----
ai = json.load(open(f'{D}/cfg/Monster_W2_Xuanlu_00_AI_IF.json', encoding='utf-8'))
cf = json.load(open(f'{D}/cfg/Monster_W2_Xuanlu_00_Config_IF.json', encoding='utf-8'))
assert cf['CustomValues']['AIFlag'] == 1
txt = json.dumps(ai, ensure_ascii=False)
for sk in ('Skill05', 'Skill06', 'Skill07', 'Skill09', 'Skill08'): assert f'"SkillName": "{sk}"' in txt, sk
for sk in ('Skill01', 'Skill02', 'Skill03', 'Skill04'): assert f'"SkillName": "{sk}"' not in txt, sk
for mid in (2024016, 202401601, 202401602, 202401603, 202401604):
    assert M.MT[M.MC[mid]['MonsterTemplateID']]['AIPath'] == 'Config/ConfigAI/Monster_W2_Xuanlu_00_AI_IF.json'
TK = {M.MS[x]['SkillTriggerKey']: untag(T(M.MS[x]['SkillName'])) for x in M.MC[2024016]['SkillList'] if T(M.MS[x].get('SkillName'))}
assert (TK['Skill05'], TK['Skill06'], TK['Skill07'], TK['Skill09']) == ('呦鸣', '绾风', '蕉覆', '回生')
b = MON['m'][73]; assert b['n'] == '弗有垂暮的不老仙' and MSK(b) == SKN(2024016)
nm = lambda i: MON['sk'][i]['n']
assert [nm(i) for i in b['k'][:5]] == ['呦鸣', '绾风', '蕉覆', '斑龙触', '回生'] and b['q'] == b['k']
Y, Wf, J, H = b['k'][0], b['k'][1], b['k'][2], b['k'][4]
b['oldSeq366'] = b['q']; b['q'] = [Y, Wf, Y, J, Wf, H]
assert 'apt' not in b and 'smP' not in b
b['apt'] = 2; b['smP'] = 1
assert all('apt' not in m and 'smP' not in m for m in MON['m'] if m is not b)

s = s[:mS.start(2)] + json.dumps(STG, ensure_ascii=False, separators=(',', ':')) + s[mS.end(2):]
mM = grab(s, 'MON', r'\{')
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


# aptOf：模板 MON.m.apt（不分阶段）
rep('const aptOf = en => { const V = eHpOn && Array.isArray(en.phs) ? monPhV(en, en.phs.length) : null; if (!V) return null; const m = MON.m.find(x => x.n === en.mon), P = Math.min(num(en.ph), V.nb - 1) + 1; let r = null; for (const i of (m && m.p) || []) { const k = MON.sk[i]; if (k && num(k.apt) > 1 && (!k.phl || k.phl.includes(P)) && (!r || num(k.apt) > r.n)) r = { n: num(k.apt), k }; } return r; };',
    'const aptOf = en => { const m = MON.m.find(x => x.n === en.mon), mA = m && num(m.apt) > 1 ? { n: num(m.apt), k: { n: "官方 AI" } } : null; const V = eHpOn && Array.isArray(en.phs) ? monPhV(en, en.phs.length) : null; if (!V) return mA; const P = Math.min(num(en.ph), V.nb - 1) + 1; let r = null; for (const i of (m && m.p) || []) { const k = MON.sk[i]; if (k && num(k.apt) > 1 && (!k.phl || k.phl.includes(P)) && (!r || num(k.apt) > r.n)) r = { n: num(k.apt), k }; } return r || mA; };   // MON.m.apt：官方 AI 每回合行动 N 次、不分阶段（OneMorePerTurn，弗有垂暮的不老仙；敌人第 36 批）')
# smnBy：被动召唤的召唤者（MON.m.smP）不让召唤物卡开局离场
rep('smnBy = z => U.some(y => y !== z && y.kind === "enemy" && (o => ',
    'smnBy = z => U.some(y => y !== z && y.kind === "enemy" && !(monOf(y) || {}).smP && (o => ')

# ---- 迁移 tv 366 ----
a = re.search(rf'  // tv {TV - 1}：', s); assert a
s = s[:a.start()] + (f'  // tv {TV}：敌人第 36 批，弗有垂暮的不老仙默认出招按官方 AI（tools/enemy36.py）：出招顺序还是旧默认、没有逐次指定的敌人卡换成新的\n'
    f'  function fixTpl{TV}(s) {{ for (const u of s.units || []) {{ if (u.kind !== "enemy" || !Array.isArray(u.seq)) continue; const m = MON.m.find(z => z.n === u.mon); '
    f'if (m && m.oldSeq{TV} && !Object.keys(u.skOv || {{}}).length && JSON.stringify(u.seq) === JSON.stringify(m.oldSeq{TV})) u.seq = m.q.slice(); }} }}\n') + s[a.start():]
rep(f'if (s.tv >= {TV - 1}) return;', f'if (s.tv >= {TV}) return;')
rep(f'if (!(s.tv >= {TV - 1})) fixTpl{TV - 1}(s); }} finally {{ S = keep; }} s.tv = {TV - 1}; return; }}',
    f'if (!(s.tv >= {TV - 1})) fixTpl{TV - 1}(s); if (!(s.tv >= {TV})) fixTpl{TV}(s); }} finally {{ S = keep; }} s.tv = {TV}; return; }}')
rep(f'    fixTpl{TV - 1}(s);\n    s.tv = {TV - 1};', f'    fixTpl{TV - 1}(s);\n    fixTpl{TV}(s);\n    s.tv = {TV};')
rep(f'if (!(S.tv >= {TV - 1})) {{ migrateTpl(S);', f'if (!(S.tv >= {TV})) {{ migrateTpl(S);')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('STG', [g['g'] for g in STG]); print('新关卡敌人', len(cnt), dict(cnt.most_common(8)))
print('不老仙 q', [nm(i) for i in b['q']])
