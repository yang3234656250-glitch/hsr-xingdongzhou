"""tv 294（2026-12-06）：用户定夺 A5 选①——盾反 / 复还照杰帕德【以牙还牙】的写法（MON.sk.ctr）。
- 盾反（顿派菲昌英、盾之意志、银鬃尉官、银鬃尉官邓恩 608；（完整）913；（错误）914）→ 反击招【穿刺】607；复还（姹紫嫣红 1056 → 折叶 1057；缃叶之杪 / （幻象）新加一条复还 → 折叶 1139）。
- 反击状态到它下一个回合开始结束（和以牙还牙一样），不限次数（原文没写）；我方这次攻击结算完马上打攻击者，不占敌人回合；原文“自身行动提前 / 获得 1 个额外回合”没写数值，没做。
- 只算“单体攻击”：新字段 sk.cts，这次攻击只打到 1 个敌人时才反击（扩散 / 群攻打到多个敌人不算）。
- 这些招加进敌人模板的技能列表（k），默认出招顺序（q）不变：要用时在敌人卡的出招顺序里加上。
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 294
F = Fix(sys.argv[1], TV, sys.argv[2])
m = re.search(r'(const MON = )(\{.*?\});\r?\n', F.s)
MON = json.loads(m.group(2)); SK = MON['sk']
assert SK[607]['n'] == '穿刺' and SK[1057]['n'] == '折叶' and SK[1139]['n'] == '折叶'
for j in (608, 913, 914): assert SK[j]['n'] == '盾反' and 'ctr' not in SK[j]; SK[j]['ctr'] = 607; SK[j]['cts'] = 1
assert SK[1056]['n'] == '复还'; SK[1056]['ctr'] = 1057; SK[1056]['cts'] = 1
SK.append(dict(SK[1056], ctr=1139)); NEW = len(SK) - 1
ADD = {'「铁盾」顿派菲昌英': 608, '盾之意志': 608, '银鬃尉官': 608, '银鬃尉官邓恩': 608, '银鬃尉官（完整）': 913, '银鬃尉官（错误）': 914,
       '姹紫嫣红': 1056, '缃叶之杪': NEW, '缃叶之杪（幻象）': NEW}
n = 0
for mm in MON['m']:
    if mm['n'] in ADD:
        assert ADD[mm['n']] not in mm['k']; mm['k'] = mm['k'] + [ADD[mm['n']]]; n += 1
assert n == len(ADD), n
F.s = F.s[:m.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + F.s[m.end(2):]
F.rep('actor.ctr = { k: sk.ctr, n: sk.ctn != null ? num(sk.ctn) : null };', 'actor.ctr = { k: sk.ctr, n: sk.ctn != null ? num(sk.ctn) : null, s: sk.cts ? 1 : 0 };')
F.rep('        const c = en.ctr, sk = c && MON.sk[c.k]; if (!sk || en.gone) continue;\n',
      '        const c = en.ctr, sk = c && MON.sk[c.k]; if (!sk || en.gone) continue;\n'
      '        if (c.s && hitEns().length !== 1) continue;   // 盾反 / 复还：只算单体攻击（这次只打到 1 个敌人，tv 294）\n')
log = """<li><b>2026-12-06（用户定夺 A5）：tv 294（tools/fix294.py）</b>。敌人<b>盾反</b>（「铁盾」顿派菲昌英、盾之意志、银鬃尉官、银鬃尉官邓恩、银鬃尉官（完整）/（错误））和<b>复还</b>（姹紫嫣红、缃叶之杪）照杰帕德【以牙还牙】的写法做了：施放后进入反击状态，到它下一个回合开始结束；期间受到我方<b>单体</b>攻击（这次只打到它 1 个敌人）后，马上对攻击者施放【穿刺】/【折叶】（不占敌人回合，伤害按模板倍率）。原文“自身行动提前 / 获得 1 个额外回合”没写数值，没做。这些招加进了敌人的技能列表，默认出招顺序不变，要用时在敌人卡的出招顺序里加上。<b>对已有配置</b>：不变。</li>"""
record = "2026-12-06：tv 294（tools/fix294.py）。盾反 / 复还 MON.sk.ctr + cts（只算单体攻击），加进模板技能列表。"
F.finish('盾反 / 复还（用户定夺 A5）', log, record)
print('done', TV, NEW)
