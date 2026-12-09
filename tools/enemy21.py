"""敌人第 21 批（2026-12-09 晚，每日敌人任务，没改 tv：只加 MON 条目 + 一个新的技能字段，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy21.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json
（目录里要有 MonsterConfig MonsterTemplateConfig MonsterSkillConfig EliteGroup HardLevelGroup StageConfig
  ChallengeGroupConfig ChallengeStoryGroupConfig ChallengeBossGroupConfig ChallengePeakGroupConfig TextMapCHS）

A. 官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条。
   这次按“名字相同、但技能名集合和 MON 里同名模板都不同、而且在官方 StageConfig 关卡里出现过”找同名不同形态，新加 3 个
   （名字加后缀分开，追加在 MON.m 末尾，STG 按下标引用不受影响）：
   - 杰帕德（幻象）（与布洛妮娅）= 官方 1004025（模板 1004025，LittleBoss；StageConfig 420042 / 4200410～4200416，StageType
     StrongChallengeActivity，关卡名“布洛妮娅（幻象）”，和 1004032 布洛妮娅（幻象）同一波）。MON 原来的 杰帕德（幻象）是 1004024
     （只有 一意之拳 / 霜之惩击 / 戍卫气场 / 以牙还牙，官方关卡里没用到）。1004025 的 极寒瀑流 有两个（100402504 / 100402513，
     名字 / 标签 / 被打回能 / 参数 / 原文完全相同），出招表只留第一个（第二个看起来是【同进同退】强化状态用的，原文没写，不排进默认出招）。
     天赋【同进同退】“当布洛妮娅陷入无法战斗的状态时，将立即行动”= 和布洛妮娅（幻象）【同仇敌忾】（MON.sk 374：kr 1、krn 杰帕德）同一写法：kr 1、krn 布洛妮娅。
     “进入强化状态，提高自身的速度”“【极寒瀑流】小概率冻结”、【钢铁意志】“小幅提高自身的速度和攻击力”、【攻防得当】主攻 / 辅助轮换都没写数值或规则，没做。
   - 蕉研组的谐乐蕉师（主线）= 官方 300301301（模板 3003013，Elite；StageConfig 103060130～136，StageType Mainline），
     技能 不猴，紧急补课！ / 猴啊，假期活动！ / 打乱蕉程（MON 原来的谐乐蕉师是 3003015 那套：突击考试 / 临时放假 / 蕉学事故）。
   - 蕉研组的财富蕉师（主线）= 官方 300202101（模板 3002021，MinionLv2；StageConfig 103060120～126、103060410 等 14 关，Mainline），
     技能 好猴来了有学分 / 坏猴来了记大过 / 更换蕉程 / 打乱蕉程（MON 原来的是 3002022 那套）。好猴来了有学分 标签群攻、原文“恢复我方战技点”不打人，
     按第 8 批的规则 ht "辅助"（恢复几个没写，没做）；坏猴来了记大过 和已有同名同原文的招一样 ht "辅助"（同名同原文的已有技能的附加字段一律照抄）。
   核对无误：全部模板的“关卡速度版本”v 和官方关卡里出现过的同名同技能配置的速度对照，没有缺的。
B. 离开战斗（新字段 MON.sk[].lb）：
   - 限时好运（「所有或一无所有•双倍好运」，MON.sk 952）“行动时，自身离开战斗”：lb "act" = 轮到它行动（没被冻结）时离开战斗。
   - 桶的信条（王下一桶 / 初号机 / 量产机 / 首席评委 MON.sk 1009；王下一桶（投影）1131）“当自身被弱点击破时将会离开战斗”：lb "brk" =
     doBreak 结算完（击破效果、我方“弱点击破时”都照常）后离开战斗。
   离开战斗 = 离场（gone），不算被消灭：没有击杀回能、不触发“消灭敌人时”、仇隙这类“其他敌人被消灭时”。
   没做（等用户确认）：桶的信条“受到我方攻击时添加此次攻击对应的属性弱点（至多 2 个）”这次攻击能不能马上按新弱点削韧；
   王下一桶（投影）“击破所有除自身外的敌方目标的弱点”按哪个属性击破。
（2026-12-09 白天合回仓库时：页面 tv 已是 301，断言照旧。）
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab, num

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 21 批' not in s, '已经跑过'
assert 'if (s.tv >= 301) return;' in s and 'if (s.tv >= 302) return;' not in s, '页面 tv 不是 301'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D); T = M.T
NM0 = len(MON['m'])

# ---- A：没有新一期深渊 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    d = M.L(f); assert max(x.get(k, x.get('GroupID', x.get('ID', 0))) for x in d) == v, f

STG = collections.defaultdict(set)
for st in M.L('StageConfig'):
    for w in st.get('MonsterList', []):
        for v in w.values():
            if isinstance(v, int): STG[v].add((st['StageID'], st['StageType']))


def tpl(nm):
    r = [m for m in MON['m'] if m['n'] == nm]; assert len(r) == 1, nm; return r[0]


def names(m): return sorted(SK[i]['n'] for i in m.get('k', []) + m.get('p', []))


def official_names(mid): return sorted(T(M.MS[x]['SkillName']) for x in M.MC[mid]['SkillList'] if M.MS.get(x) and T(M.MS[x].get('SkillName')))


EXTRA = ('n', 't', 'sp', 'd')
NEW = [(1004025, '杰帕德（幻象）', '杰帕德（幻象）（与布洛妮娅）', 'StrongChallengeActivity', 'L'),
       (300301301, '蕉研组的谐乐蕉师', '蕉研组的谐乐蕉师（主线）', 'Mainline', 'E'),
       (300202101, '蕉研组的财富蕉师', '蕉研组的财富蕉师（主线）', 'Mainline', 'M')]
for mid, base, nm, stype, rk in NEW:
    assert M.name(mid) == base and not any(m['n'] == nm for m in MON['m'])
    assert STG[mid] and all(t == stype for _, t in STG[mid]), (mid, STG[mid])
    old = tpl(base); assert names(old) != sorted(set(official_names(mid))), base
    # 同名同技能的模板没有：MON 里没有任何模板（不论名字）技能名集合和它一样
    assert not any(set(names(m)) == set(official_names(mid)) for m in MON['m']), nm
    o = M.build(MON, mid, nm)
    assert o['r'] == rk, (nm, o['r'])
    # 重复的同名同原文主动技能只留第一个（杰帕德 1004025 的 极寒瀑流 ×2）
    seen = {}
    for i in list(o['k']):
        key = (SK[i]['n'], SK[i]['t'], SK[i]['sp'], SK[i]['d'])
        if key in seen:
            assert nm.startswith('杰帕德') and SK[i]['n'] == '极寒瀑流', (nm, SK[i])
            assert o['x'].get(str(i)) == o['x'].get(str(seen[key])), o['x']
            o['k'].remove(i); o['q'].remove(i); o['x'].pop(str(i), None)
            assert i == len(SK) - 1; SK.pop()
        else: seen[key] = i
    # 已有同名同原文技能的附加字段照抄（全部一致才抄）
    for i in o['k'] + o.get('p', []):
        same = [k for j, k in enumerate(SK) if j < i and j not in o['k'] + o.get('p', []) and all(k[f] == SK[i][f] for f in ('n', 't', 'd'))]
        ex = {json.dumps({f: v for f, v in k.items() if f not in EXTRA}, sort_keys=True, ensure_ascii=False) for k in same}
        if len(ex) == 1:
            for f, v in json.loads(ex.pop()).items(): SK[i][f] = v
        elif len(ex) > 1: raise SystemExit(f'附加字段不一致 {nm} {SK[i]["n"]} {ex}')
    MON['m'].append(o)
    print('A', nm, {k: v for k, v in o.items() if k != 'x'}, [(SK[i]['n'], {f: v for f, v in SK[i].items() if f not in EXTRA}) for i in o['k'] + o.get('p', [])])

g = tpl('杰帕德（幻象）（与布洛妮娅）')
assert g['k'] == g['q'] and [SK[i]['n'] for i in g['k']] == ['一意之拳', '霜之惩击', '戍卫气场', '极寒瀑流', '围攻打援']
assert [SK[i]['n'] for i in g['p']] == ['钢铁意志', '同进同退', '攻防得当', '攻防得当']
k = SK[g['p'][1]]; assert k['d'].startswith('当布洛妮娅陷入无法战斗的状态时，将立即行动') and 'kr' not in k
assert SK[374]['n'] == '同仇敌忾' and SK[374].get('kr') == 1 and SK[374].get('krn') == '杰帕德' and SK[374]['d'].startswith('当杰帕德陷入无法战斗的状态时，将立即行动')
assert 374 in tpl('布洛妮娅（幻象）')['p']
k['kr'] = 1; k['krn'] = '布洛妮娅'
f = tpl('蕉研组的财富蕉师（主线）'); hk = [SK[i] for i in f['k']]
assert [x['n'] for x in hk] == ['好猴来了有学分', '坏猴来了记大过', '更换蕉程']
assert hk[0]['t'] == '群攻' and hk[0]['d'].startswith('恢复我方战技点') and 'ht' not in hk[0]
hk[0]['ht'] = '辅助'
assert hk[1].get('ht') == '辅助', hk[1]   # 从已有的同名同原文招照抄
assert '伤害' not in hk[0]['d'] and '伤害' not in hk[1]['d'] and 'x' not in f

# ---- B：离开战斗 ----
LB = {952: ('限时好运', '行动时，自身离开战斗。', 'act'),
      1009: ('桶的信条', '当自身被弱点击破时将会离开战斗。当自身受到我方攻击时，将会被添加此次攻击对应的属性弱点，至多添加2个弱点。', 'brk'),
      1131: ('桶的信条', '当自身被弱点击破时将会击破所有除【王下一桶（投影）】外的敌方目标的弱点，同时自身离开战斗。当受到我方攻击时，将会被添加此次攻击对应的属性弱点。', 'brk')}
for j, (n, d, v) in LB.items():
    assert SK[j]['n'] == n and SK[j]['d'] == d and 'lb' not in SK[j], SK[j]
    assert any(M.desc(r) == d for r in M.MS.values() if T(r.get('SkillName')) == n), n
    assert all(j in m.get('p', []) and j not in m.get('k', []) for m in MON['m'] if j in m.get('k', []) + m.get('p', [])), j
    SK[j]['lb'] = v
assert sorted(m['n'] for m in MON['m'] if 1009 in m.get('p', [])) == ['初号机', '王下一桶', '量产机', '首席评委']
assert [m['n'] for m in MON['m'] if 1131 in m.get('p', [])] == ['王下一桶（投影）']
assert [m['n'] for m in MON['m'] if 952 in m.get('p', [])] == ['「所有或一无所有•双倍好运」'] and tpl('「所有或一无所有•双倍好运」')['k'] == []
assert not any('lb' in x for j, x in enumerate(SK) if j not in LB)
assert len(MON['m']) == NM0 + 3
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


rep('    const killEnemy = (en, killer) => {\n',
    '    const leaveEn = (en, k) => {   // MON.sk.lb：离开战斗（限时好运、桶的信条）= 离场，不算被消灭：没有击杀回能、不触发“消灭敌人时”和仇隙（敌人第 21 批 tools/enemy21.py）\n'
    '      if (en.gone) return; en.gone = true; marks.push({ t, uid: en.id, label: "离开战斗", color: "var(--enemy)", from: "" });\n'
    '      addLog(`${en.name}【${k.n}】：离开战斗（离场，不算被消灭）`, false, "var(--enemy)"); syncAw();\n'
    '    };\n'
    '    const killEnemy = (en, killer) => {\n')
rep('      { const pb = brkBy; brkBy = o.id; try { fireEv("break", en); } finally { brkBy = pb; } }   // 我方“弱点击破时”的效果\n',
    '      { const pb = brkBy; brkBy = o.id; try { fireEv("break", en); } finally { brkBy = pb; } }   // 我方“弱点击破时”的效果\n'
    '      { const k = (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.lb === "brk"); if (k) leaveEn(en, k); }   // MON.sk.lb "brk"：被弱点击破时离开战斗（桶的信条，敌人第 21 批）\n')
rep('      // 召唤物 / 倒计时的回合开始：触发本体身上“召唤物回合开始时”(smTurn)，事件对象 = 这个召唤物\n',
    '      if (actor.kind === "enemy" && !FG && !rec.frz && !actor.gone) { const m = monOf(actor), k = (((m && m.p) || []).map(i => MON.sk[i])).find(z => z && z.lb === "act"); if (k) leaveEn(actor, k); }   // MON.sk.lb "act"：行动时离开战斗（限时好运；被冻结跳过的回合不算行动；敌人第 21 批）\n'
    '      // 召唤物 / 倒计时的回合开始：触发本体身上“召唤物回合开始时”(smTurn)，事件对象 = 这个召唤物\n')
# doBreak 里 m 已经是 monOf(en)
i0 = s.index('    const doBreak = (en, o, el, mx) => {'); i1 = s.index('MON.sk.lb "brk"', i0)
assert 'm = monOf(en)' in s[i0:i1] and s[i0:i1].count('const m = monOf(en)') >= 1

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 21 批')
