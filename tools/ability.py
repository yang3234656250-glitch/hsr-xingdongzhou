"""官方 Config/ConfigAbility、ConfigAI、ConfigCharacter 的可读打印：变量哈希还原成名字、表达式还原成式子。
用法：python3 -I ab.py <文件.json> [正则：只打印匹配的 Ability / Modifier / Decision] [更多用来收集变量名的 .json…]
哈希 = .NET 字符串哈希（5381 / 1566083941）；表达式 OpCodes：00 i 常数、01 i 变量、02 加、03 减、04 乘、05 除、0e 取负、10 n 函数调用、11 结束。
（敌人第 32 批写的，原文在项目文档「敌人任务-2026-12-21-敌人第32批-未推送补丁.md」，2026-12-26 合回仓库。）"""
import json, sys, re, base64
def h(s):
    a = b = 5381
    for i, c in enumerate(s):
        if i % 2 == 0: a = ((a << 5) + a ^ ord(c)) & 0xffffffff
        else: b = ((b << 5) + b ^ ord(c)) & 0xffffffff
    r = (a + b * 1566083941) & 0xffffffff
    return r - (1 << 32) if r >> 31 else r
NAMES = {h(x): x for x in ('int', 'max', 'min', 'floor', 'ceil', 'round', 'abs', 'rand')}
def strs(x):
    if isinstance(x, dict):
        for v in x.values(): yield from strs(v)
    elif isinstance(x, list):
        for v in x: yield from strs(v)
    elif isinstance(x, str) and len(x) < 90: yield x
def learn(d):
    for x in strs(d): NAMES.setdefault(h(x), x)
PAR = {}
def learnpar(d):
    if isinstance(d, dict):
        for k, v in d.items():
            if k == 'Floats' and isinstance(v, dict):
                for a, b in v.items():
                    r = (b or {}).get('ReadInfo') or {}
                    if r.get('Type') == 'SkillParam': PAR[int(a)] = f"{r.get('TriggerKey')}参数{int(r.get('Index') or 0) + 1}"
                    elif r.get('Type') not in (None, 'None'): PAR[int(a)] = json.dumps(r, ensure_ascii=False)
            else: learnpar(v)
    elif isinstance(d, list):
        for v in d: learnpar(v)
def nm(i):
    i = int(i); return PAR.get(i) or NAMES.get(i) or f'#{i}'
def expr(p):
    b = base64.b64decode(p.get('OpCodes') or ''); F = [v.get('Value', 0) for v in p.get('FixedValues') or []]; H = p.get('DynamicHashes') or []
    st = []; i = 0
    try:
        while i < len(b):
            o = b[i]; i += 1
            if o == 0: st.append(str(F[b[i]])); i += 1
            elif o == 1: st.append(nm(H[b[i]])); i += 1
            elif o in (2, 3, 4, 5): y = st.pop(); x = st.pop(); st.append(f'({x}{"+-*/"[o - 2]}{y})')
            elif o == 0x10: n = b[i]; i += 1; a = [st.pop() for _ in range(n)][::-1]; f = st.pop(); st.append(f'{f}({",".join(a)})')
            elif o == 0x0e: st.append(f'(-{st.pop()})')
            elif o == 0x11: break
            else: return f'?{b.hex()} {F} {[nm(z) for z in H]}'
        return ' '.join(st)
    except Exception: return f'?{b.hex()} {F} {[nm(z) for z in H]}'
def s(x):
    if isinstance(x, dict):
        t = x.get('$type', '').replace('RPG.GameCore.', '')
        if x and set(x) <= {'IsDynamic', 'FixedValue', 'PostfixExpr'}: return expr(x['PostfixExpr']) if x.get('IsDynamic') else str((x.get('FixedValue') or {}).get('Value', 0))
        if set(x) == {'Value'}: return s(x['Value'])
        if set(x) == {'Hash'}: return nm(x['Hash'])
        if t == 'TargetAlias': return '@' + str(s(x.get('Alias')))
        return t + '{' + ', '.join(f'{k}:{s(v)}' for k, v in x.items() if k not in ('$type', 'ContextScope') and v not in ([], {}, None, '')) + '}'
    if isinstance(x, list): return '[' + ', '.join(s(v) for v in x) + ']'
    return str(x)
SKIP = re.compile(r'TriggerEffect|Anim|ShowUIPage|WaitSecond|Sound|Voice|Camera|Attach|DebugLog|SkillExecutionStart|PerformFinish|LookAt|TurnTo|Radial|Material|Visible|Transform|Rigid|Timeline|TimeSlow|Shake|ScreenEff|WaitEffect|Light|Dissolve|Mesh|Formation|Effect$')
def out(x, ind=0, key='', W=1200):
    pad = ' ' * ind
    if not isinstance(x, dict): print(pad + key + ' ' + s(x)[:W]); return
    t = x.get('$type', '').replace('RPG.GameCore.', '')
    big = {k: v for k, v in x.items() if k not in ('Sequence', 'PredicateList', 'DynamicValues') and ((isinstance(v, list) and v and isinstance(v[0], dict)) or k in ('Modifiers', 'RootTask', 'TaskListTemplate') and v)}
    if t and SKIP.search(t) and not big: return
    print((pad + (key + ' ' if key else '') + t + ' ' + ', '.join(f'{k}={s(v)}' for k, v in x.items() if k not in big and k not in ('$type', 'ContextScope', 'DisplayData') and v not in ([], {}, None, '')))[:W])
    for k, v in big.items():
        print(pad + ' .' + k)
        if isinstance(v, dict) and k != 'RootTask':
            for a, b in v.items(): out(b, ind + 3, a, W)
        elif isinstance(v, dict): out(v, ind + 3, '', W)
        else:
            for y in v: out(y, ind + 3, '', W)
if __name__ == '__main__':
    d = json.load(open(sys.argv[1], encoding='utf-8')); flt = re.compile(sys.argv[2]) if len(sys.argv) > 2 and sys.argv[2] else None
    for f in [sys.argv[1]] + sys.argv[3:]:
        e = json.load(open(f, encoding='utf-8')); learn(e)
        if 'ConfigCharacter' in f: learnpar(e)
    items = [(a.get('Name', ''), a) for a in d.get('AbilityList', []) if isinstance(a, dict)] + [('MOD ' + n, m) for n, m in (d.get('GlobalModifiers') or {}).items()] + [(a.get('DecisionName', ''), a) for a in d.get('DecisionList', [])]
    for n, a in items:
        if n.endswith('_Camera') or (flt and not flt.search(n)): continue
        out(a, 0, n)
