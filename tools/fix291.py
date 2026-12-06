"""tv 291（2026-12-06）：差异清单第 164 批（用户定夺 A3 选②）
敌人“使受到攻击的我方目标行动延后”原文没写数值；官方 MonsterSkillConfig 的 ParamList 第 2 个参数看起来是推条比例。
用户定：把它当推条 % 写进模板（MON.sk[].odl），默认关，敌人卡上勾“按官方参数推条”（u.odl）才生效；卡上自己填了推条的招以填的为准。
只写同名技能各配置第 2 个参数一致、且 ≤0.5 的招：盘根 ×2 30%、虬根•丰饶之势 / 破灭之势 / 万曲 10%、将生者掀入死水 15%、点燃高山的坟堆 10%、除恶务尽 20%、
永冬余响 50%、他者凝视 20%、霜冻重击 50%、致狂乱 / 徒留悲剧残响 25%、律起，神恩独作 10%、律落，天民和鸣 20%（各 3 个版本）。
不写：各配置不一致的延烧光束 [0.3, 0.5]、压制射击 [0.3, 0.5]、死亡想要更多的死亡 [0.05, 0.15]；参数明显不是比例的撕裂大地的脊髓 1.8、令昼与夜都焚毁 10、永冬之雨 2.2 / 2.5。

用法：python3 tools/fix291.py index.html <官方 json 目录>（MON 部分用 /home/claude/tbgd 的官方 ExcelOutput 核对过，这里直接写下标）
"""
import sys, os, json, re
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixlib import Fix

TV = 291
F = Fix(sys.argv[1], TV, sys.argv[2])
ODL = {55: 30, 62: 30, 65: 10, 66: 10, 72: 10, 276: 15, 278: 10, 580: 20, 631: 50, 990: 20, 1004: 50, 1167: 25, 1169: 25,
       1301: 10, 1306: 10, 1314: 10, 1302: 20, 1307: 20, 1315: 20}
NM = {55: '盘根', 62: '盘根', 65: '虬根•丰饶之势', 66: '虬根•破灭之势', 72: '虬根•万曲', 276: '将生者掀入死水', 278: '点燃高山的坟堆', 580: '除恶务尽', 631: '永冬余响',
      990: '他者凝视', 1004: '霜冻重击', 1167: '致狂乱', 1169: '徒留悲剧残响', 1301: '律起，神恩独作', 1306: '律起，神恩独作', 1314: '律起，神恩独作',
      1302: '律落，天民和鸣', 1307: '律落，天民和鸣', 1315: '律落，天民和鸣'}
m = re.search(r'(const MON = )(\{.*?\});\r?\n', F.s)
MON = json.loads(m.group(2))
for j, v in ODL.items():
    sk = MON['sk'][j]; assert sk['n'] == NM[j] and '行动延后' in sk['d'] and 'odl' not in sk, (j, sk['n'])
    sk['odl'] = v
F.s = F.s[:m.start(2)] + json.dumps(MON, ensure_ascii=False, separators=(',', ':')) + F.s[m.end(2):]
F.rep('    const enemyDebuff = (actor, tgs, x, tag) => {\n      if (!x || !tgs.length) return;',
      '    const enemyDebuff = (actor, tgs, x, tag) => {\n'
      '      { const k = /^sk(\\d+)$/.exec(String(tag || "")), od = actor.odl && k && MON.sk[+k[1]] ? num(MON.sk[+k[1]].odl) : 0; if (od > 0 && !(x && num(x.dl))) x = Object.assign({}, x || {}, { dl: od }); }   // 敌人卡勾了“按官方参数推条”：没自己填推条的招用官方参数（用户定，tv 291）\n'
      '      if (!x || !tgs.length) return;')
F.rep('          <details class="skx"${u.skx ? " open" : ""}><summary>技能的推条 / 减速（游戏数据里没写数值，需要的话自己填）</summary>',
      '          ${m.k.some(k => MON.sk[k].odl) ? `<label class="hint" for="odl-${u.id}" title="官方技能参数第 2 个数看起来是推条比例（原文没写数值）；勾上后没自己填推条的招按它推条"><input type="checkbox" id="odl-${u.id}" ${u.odl ? "checked" : ""} data-u="${i}" data-f="odl"> 按官方参数推条（${m.k.filter(k => MON.sk[k].odl).map(k => `${esc(MON.sk[k].n)} ${MON.sk[k].odl}%`).join("、")}）</label>` : ""}\n'
      '          <details class="skx"${u.skx ? " open" : ""}><summary>技能的推条 / 减速（游戏数据里没写数值，需要的话自己填）</summary>')
log = """<li><b>2026-12-06（差异清单第 164 批）：tv 291（tools/fix291.py）</b>。用户定：敌人“使受到攻击的我方目标行动延后”按官方技能参数第 2 个数推条（原文没写数值），<b>默认关</b>，敌人卡上勾“按官方参数推条”才生效（自己填了推条的招以填的为准）。有数值的：盘根 30%、虬根三招 10%、将生者掀入死水 15%、点燃高山的坟堆 10%、除恶务尽 20%、永冬余响 50%、他者凝视 20%、霜冻重击 50%、致狂乱 / 徒留悲剧残响 25%、律起 10%、律落 20%。各配置不一致或参数看着不像比例的（延烧光束、压制射击、死亡想要更多的死亡、撕裂大地的脊髓、令昼与夜都焚毁、永冬之雨）没写。<b>对已有配置</b>：不勾就完全不变。</li>"""
record = """2026-12-06（差异清单第 164 批）：tv 291（tools/fix291.py）。MON.sk[].odl + 敌人卡 u.odl（用户定，默认关）。"""
F.finish('差异清单第 164 批（敌人官方推条参数）', log, record)
print('done tv', TV)
