"""敌人第 19 批（2026-12-07 晚，每日敌人任务，没改 tv：只改 MON 数据 + 一个新的模板字段，“没有就是旧行为”，不用迁移）。
用法：python3 -I tools/enemy19.py index.html <官方 ExcelOutput + TextMapCHS 目录> <更新日志 li 文件>
官方数据：https://raw.githubusercontent.com/DimbreathBot/TurnBasedGameData/main/ 的 ExcelOutput/*.json 和 TextMap/TextMapCHS.json

A. 新敌人 0 个：官方 ChallengeGroupConfig / Story / Boss / Peak 最新仍是 1037 / 2028 / 3023 / 11（都已在 STG），MonsterConfig 仍 2781 条，
   按名字扫 MON 没有的仍只有 灵魂（3012033）、命运的大手 /（紧握）（等用户定，见差异清单「二」）。
B1. 罪血眈视（金血忆灵•裁定忘却之形（虚构叙事），官方 4064014 的 406401403，MON.sk 1294）原文和 406401003 等逐字一样：
    “锁定指定我方角色……并在数个回合内对该目标施放【罪血嚼齿】和【罪血锯刑】。施放该技能后再行动1次”。
    敌人第 15 批只给 MON.sk 390 加了 lk "罪血锯刑"，同名同原文的 1294 漏了：再行动的【罪血锯刑】（1295）仍按“轮流”打下一个角色。补上 lk。
B2. 敌人“使受到攻击的我方目标行动延后”按官方参数推条（用户定夺 A3，tv 291，默认关，敌人卡勾“按官方参数推条”才生效）的补漏：
    ① 撕裂大地的脊髓（401401302，扩散，参数 [2.2, 1.8, 0.1]）、令昼与夜都焚毁（401401308，弹射，参数 [1.2, 10, 0.1]）：
       tv 291 只看第 2 个参数（1.8 是相邻倍率、10 是段数），所以没写。官方同类技能都是“倍率（扩散多一个相邻倍率、弹射多一个段数）后面跟推条比例”，
       同一个首领（兵戈扰攘的常胜军）的将生者掀入死水 [4, 0.15]、点燃高山的坟堆 [3.2, 0.1] 也是这样，所以按第 3 个参数 10% 写进 MON.sk.odl。
    ② 延烧光束 / 压制射击：同名技能各配置的参数不同（0.3 / 0.5），tv 291 没写。按模板分开：新字段 MON.m[].odl = {MON.sk 下标: 推条 %}，
       只给“同名的官方配置全部一样”的模板写（史瓦罗 26 个配置里 0.3 和 0.5 都有，仍不写）：
       「监督机器」原型机2号 延烧光束 30%、史瓦罗（完整） 延烧光束 50%、布洛妮娅 / 布洛妮娅（完整） 压制射击 50%、布洛妮娅（幻象） 压制射击 30%。
       引擎：odlOf(模板名, 下标) = 模板的 odl 优先，没有就用 MON.sk.odl；enemyDebuff 和敌人卡的勾选框都改用它。
    不写：极乐螺旋（推条只对持有【极乐】的目标，页面没模拟【极乐】；各模板 0.2～0.4）、死亡想要更多的死亡（只对【沉沦于长眠】的目标）、
          裂地三舍，寸草不留（“使除自身外的所有目标行动延后”含其他敌人，各配置不一样）、永冬之雨（参数不像比例）。
（2026-12-07 晚推不上仓库，2026-12-08 每日校对按项目文档转录合回。）
"""
import sys, json, os, re, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from monlib import Mon, page, grab

P, D, LOGF = sys.argv[1], sys.argv[2], sys.argv[3]
s, crlf = page(P)
assert '敌人第 19 批' not in s, '已经跑过'
mM = grab(s, 'MON', r'\{'); MON = json.loads(mM.group(2)); SK = MON['sk']
M = Mon(D)
T = M.T
SN = lambda r: T(r.get('SkillName'))
PL = lambda r: [p['Value'] for p in r.get('ParamList') or []]

# ---- A：没有新一期深渊、没有新敌人 ----
assert len(M.MC) == 2781, len(M.MC)
for f, k, v in (('ChallengeGroupConfig', 'GroupID', 1037), ('ChallengeStoryGroupConfig', 'GroupID', 2028),
                ('ChallengeBossGroupConfig', 'GroupID', 3023), ('ChallengePeakGroupConfig', 'ID', 11)):
    d = M.L(f); assert max(x.get(k, x.get('GroupID', x.get('ID', 0))) for x in d) == v, f

# ---- B1 ----
r = M.MS[406401403]; d0 = '锁定指定我方角色，使自身的速度提高，并在数个回合内对该目标施放【罪血嚼齿】和【罪血锯刑】。施放该技能后再行动1次。'
assert SN(r) == '罪血眈视' and M.desc(r) == d0 and M.desc(M.MS[406401003]) == d0
assert 406401403 in M.MC[4064014]['SkillList'] and 406401404 in M.MC[4064014]['SkillList'] and SN(M.MS[406401404]) == '罪血锯刑'
k = SK[1294]; assert k['n'] == '罪血眈视' and k['d'] == d0 and k.get('ag') == 1 and 'lk' not in k, k
assert SK[390].get('lk') == '罪血锯刑'
mv = [m for m in MON['m'] if 1294 in m.get('k', [])]; assert [m['n'] for m in mv] == ['金血忆灵•裁定忘却之形（虚构叙事）'], mv
q = mv[0]['q']; i = q.index(1294); assert SK[q[(i + 1) % len(q)]]['n'] == '罪血锯刑'
k['lk'] = '罪血锯刑'

# ---- B2 ① ----
for j, sid, nm, tag, pl in ((274, 401401302, '撕裂大地的脊髓', '扩散', [2.2, 1.8, 0.1]), (280, 401401308, '令昼与夜都焚毁', '弹射', [1.2, 10, 0.1])):
    r = M.MS[sid]; assert SN(r) == nm and [round(x, 6) for x in PL(r)] == pl and '使受到攻击的我方目标行动延后' in M.desc(r), (sid, PL(r))
    k = SK[j]; assert k['n'] == nm and k['t'] == tag and 'odl' not in k and '行动延后' in k['d'], k
    # 原文写了“行动延后”的只有这一个官方配置（其他同名的是兵戈扰攘的常胜军以外的版本，没有这句、也没有第 3 个参数）
    assert [x for x, y in M.MS.items() if SN(y) == nm and '行动延后' in M.desc(y)] == [sid]
    k['odl'] = 10
for j, v in ((276, 15), (278, 10)): assert SK[j].get('odl') == v   # 同一首领的另两招（tv 291）

# ---- B2 ② ----
byname = collections.defaultdict(list)
for mid in M.MC: byname[M.name(mid)].append(mid)
WANT = {'「监督机器」原型机2号': (194, 30), '史瓦罗（完整）': (194, 50), '布洛妮娅': (369, 50), '布洛妮娅（完整）': (369, 50), '布洛妮娅（幻象）': (369, 30)}
for j, nm in ((194, '延烧光束'), (369, '压制射击')):
    assert SK[j]['n'] == nm and 'odl' not in SK[j] and '使受到攻击的我方目标行动延后' in SK[j]['d']
    for m in MON['m']:
        if j not in m.get('k', []): continue
        vals = set()
        for mid in byname[m['n']]:
            for sid in M.MC[mid].get('SkillList', []):
                r = M.MS.get(sid)
                if r and SN(r) == nm:
                    assert '使受到攻击的我方目标行动延后' in M.desc(r), sid   # 101401202 是“造成大量物理属性伤害”，推条那句一样
                    vals.add(round(PL(r)[1] * 100, 4))
        assert vals, m['n']
        if m['n'] in WANT:
            assert WANT[m['n']] == (j, vals.pop()) and not vals, (m['n'], vals)
            assert 'odl' not in m; m['odl'] = {str(j): WANT[m['n']][1]}
        else:
            assert len(vals) > 1, (m['n'], vals)   # 只剩各配置不一样的（史瓦罗）
            print('不写', m['n'], sorted(vals))
assert sum(1 for m in MON['m'] if 'odl' in m) == 5
s = s[:mM.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + s[mM.end(2):]


def rep(x, y, n=1):
    global s
    assert s.count(x) == n, (x[:120], s.count(x)); s = s.replace(x, y)


rep('  const monPhV = (u, nbars) => {',
    '  const odlOf = (mn, k) => { const sk = MON.sk[k]; if (!sk) return 0; const m = mn ? MON.m.find(x => x.n === mn) : null; return num(m && m.odl && m.odl[k] != null ? m.odl[k] : sk.odl); };   // 敌人“按官方参数推条”：模板的 MON.m[].odl（同名技能各配置参数不同时按模板分开）优先，没有就用 MON.sk[].odl（敌人第 19 批）\n'
    '  const monPhV = (u, nbars) => {')
rep('od = actor.odl && k && MON.sk[+k[1]] ? num(MON.sk[+k[1]].odl) : 0;',
    'od = actor.odl && k && MON.sk[+k[1]] ? odlOf(actor.mon, +k[1]) : 0;')
rep('${m.k.some(k => MON.sk[k].odl) ? `<label class="hint" for="odl-${u.id}" title="官方技能参数第 2 个数看起来是推条比例（原文没写数值）；勾上后没自己填推条的招按它推条">',
    '${m.k.some(k => odlOf(m.n, k)) ? `<label class="hint" for="odl-${u.id}" title="官方技能参数里倍率后面的数看起来是推条比例（原文没写数值；扩散 / 弹射排在相邻倍率 / 段数后面；同名技能各配置不同时按这个模板）；勾上后没自己填推条的招按它推条">')
rep('${m.k.filter(k => MON.sk[k].odl).map(k => `${esc(MON.sk[k].n)} ${MON.sk[k].odl}%`).join("、")}',
    '${m.k.filter(k => odlOf(m.n, k)).map(k => `${esc(MON.sk[k].n)} ${odlOf(m.n, k)}%`).join("、")}')

log = open(LOGF, encoding='utf-8').read().strip()
ul = '<ul class="hint" style="margin:8px 0 0;padding-left:18px;display:flex;flex-direction:column;gap:6px">\n'
i = s.index(ul, s.index('<details id="changelog">')) + len(ul)
s = s[:i] + log + '\n' + s[i:]
open(P, 'w', encoding='utf-8', newline='').write(s.replace('\n', '\r\n') if crlf else s)
print('ok 敌人第 19 批')
