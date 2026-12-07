
import random, zlib
import plds_lex as L
import gen_vocabulary as GV
import gen_semantics as GS
import gen_comprehension as GC
ZW = L.ZW
fa = L.to_fa_digits
UN = ['صفر','یک','دو','سه','چهار','پنج','شش','هفت','هشت','نه']
TEENS = ['ده','یازده','دوازده','سیزده','چهارده','پانزده','شانزده','هفده','هجده','نوزده']
TENS = ['','','بیست','سی','چهل','پنجاه','شصت','هفتاد','هشتاد','نود']
HUND = ['','صد','دویست','سیصد','چهارصد','پانصد','ششصد','هفتصد','هشتصد','نهصد']
def words(n):
    if n < 10: return UN[n]
    if n < 20: return TEENS[n - 10]
    if n < 100: return TENS[n // 10] + (' و ' + UN[n % 10] if n % 10 else '')
    return HUND[n // 100] + (' و ' + words(n % 100) if n % 100 else '')
def rep(rng, n): return fa(str(n)) if rng.random() < 0.5 else words(n)
def grp(t): return str(zlib.crc32(t.encode('utf8')))
def rec(rng, level, sub, task, instr, inp, out, expl, opts, kind='positive'):
    o = list(dict.fromkeys(opts))
    assert out in o and len(o) >= 2
    rng.shuffle(o)
    return {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl,
            'tags': ['evaluation', level.lower(), sub, kind], 'options': o, 'answer_index': o.index(out)}
GRADE = ['درست', 'نادرست']
GI = 'پاسخ دانش' + ZW + 'آموز را ارزیابی کنید؛ این پاسخ درست است یا نادرست؟'
OB = ['سیب', 'مداد', 'کتاب', 'پرتقال', 'دفتر', 'گل', 'بلیت', 'کیف']
def prob(rng, kind, lo, hi):
    N = rng.choice(L.NAMES_SG); o = rng.choice(OB)
    if kind == 'add':
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        return N + ' ' + fa(str(a)) + ' ' + o + ' داشت و ' + fa(str(b)) + ' ' + o + ' دیگر خرید. اکنون چند ' + o + ' دارد؟', a + b
    if kind == 'sub':
        a = rng.randint(lo + 1, hi); b = rng.randint(lo, a - 1)
        return N + ' ' + fa(str(a)) + ' ' + o + ' داشت و ' + fa(str(b)) + ' تا از آن' + ZW + 'ها را به دوستش داد. چند ' + o + ' برایش ماند؟', a - b
    if kind == 'mul':
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        return N + ' ' + fa(str(a)) + ' جعبه دارد و در هر جعبه ' + fa(str(b)) + ' ' + o + ' است. در مجموع چند ' + o + ' دارد؟', a * b
    if kind == 'div':
        a, b = rng.randint(lo, hi), rng.randint(lo, hi)
        return N + ' ' + fa(str(a * b)) + ' ' + o + ' را بین ' + fa(str(a)) + ' نفر به طور مساوی تقسیم کرد. به هر نفر چند ' + o + ' رسید؟', b
    if kind == 'two':
        a = rng.randint(lo + 5, hi); b = rng.randint(lo, hi); c = rng.randint(1, a + b - 1)
        return N + ' ' + fa(str(a)) + ' ' + o + ' داشت، ' + fa(str(b)) + ' ' + o + ' دیگر خرید و ' + fa(str(c)) + ' ' + o + ' به دوستش داد. اکنون چند ' + o + ' دارد؟', a + b - c
    a, b = rng.randint(lo, hi), rng.randint(lo, hi); c = rng.randint(1, a * b - 1)
    return N + ' ' + fa(str(a)) + ' جعبه دارد و در هر جعبه ' + fa(str(b)) + ' ' + o + ' است. او ' + fa(str(c)) + ' ' + o + ' را به دوستش داد. چند ' + o + ' برایش ماند؟', a * b - c
def wrong_num(rng, n):
    return rng.choice([x for x in {n + 1, n - 1, n + 2, n - 2, n + 10, n - 10} if x >= 0 and x != n])

def g_math(level, kinds, lo, hi, wordsok):
    def gen(rng):
        while True:
            text, ans = prob(rng, rng.choice(kinds), lo, hi)
            good = rng.random() < 0.5
            val = ans if good else wrong_num(rng, ans)
            s = rep(rng, val) if wordsok else fa(str(val))
            ref = ('\nپاسخ مرجع: ' + fa(str(ans))) if rng.random() < 0.4 else ''
            inp = 'پرسش: ' + text + ref + '\nپاسخ دانش' + ZW + 'آموز: ' + s
            yield rec(rng, level, 'arithmetic', 'answer_grading', GI, inp, GRADE[0] if good else GRADE[1],
                      'پاسخ درست ' + fa(str(ans)) + ' (' + words(ans) + ') است؛ نوشتن عدد با رقم یا با حروف هر دو پذیرفته است.', GRADE, 'positive' if good else 'negative'), grp(inp)
    return gen
def g_lexgrade(level):
    def gen(rng):
        items = []
        for a, b, lv in GS.ANT_ALL:
            if lv == level: items += [('ant', a), ('ant', b)]
        for a, b, lv in GS.SYN_ALL:
            if lv == level: items += [('syn', a), ('syn', b)]
        if not items: return
        while True:
            kind, t = rng.choice(items); root = GS.find(t)
            if kind == 'ant':
                pool = [x for x in GS.ALLW if GS.find(x) in GS.OPP.get(root, set())]
                if not pool: continue
                right = rng.choice(pool); trap = GS.syn_trap(t, rng); q = 'متضاد «' + t + '» کدام است؟'
            else:
                pool = [x for x in GS.ALLW if GS.find(x) == root and x != t]
                if not pool: continue
                right = rng.choice(pool); trap = GS.ant_trap(t, rng); q = 'مترادف «' + t + '» کدام است؟'
            wrong = trap if trap else GS.far_words([t], rng, 1)[0]
            good = rng.random() < 0.5; a = right if good else wrong
            inp = 'پرسش: ' + q + '\nپاسخ دانش' + ZW + 'آموز: ' + a
            yield rec(rng, level, 'lexical', 'answer_grading', GI, inp, GRADE[0] if good else GRADE[1],
                      ('«' + right + '» پاسخ پذیرفتنی است.') if good else ('«' + a + '» پاسخ درستی برای این پرسش نیست.'), GRADE, 'positive' if good else 'negative'), grp(inp)
    return gen
def g_cmp(level):
    def gen(rng):
        while True:
            kind = rng.choice(['add', 'sub', 'mul', 'div'])
            text, ans = prob(rng, kind, 2, 12 if kind in ('mul', 'div') else 30)
            d = fa(str(ans)); mode = rng.choice(['num', 'sent', 'right'])
            if mode == 'num': q = text + ' پاسخ را فقط با یک عدد بنویسید.'; best = d; other = 'پاسخ برابر ' + d + ' است.'; ex = 'دستور فقط عدد خواسته بود؛ پاسخ بدون توضیح بهتر است.'
            elif mode == 'sent': q = text + ' پاسخ را در یک جملهٔ کامل بنویسید.'; best = 'پاسخ برابر ' + d + ' است.'; other = d; ex = 'دستور جملهٔ کامل خواسته بود.'
            else: q = text; best = d; other = fa(str(wrong_num(rng, ans))); ex = 'فقط یکی از پاسخ‌ها از نظر محاسبه درست است.'
            if rng.random() < 0.5: A, B, lab = best, other, 'پاسخ الف'
            else: A, B, lab = other, best, 'پاسخ ب'
            inp = 'پرسش: ' + q + '\nپاسخ الف: ' + A + '\nپاسخ ب: ' + B
            yield rec(rng, level, 'comparison', 'response_comparison', 'کدام پاسخ بهتر است؟ درستی و پیروی از دستور پرسش را در نظر بگیرید.', inp, lab, ex, ['پاسخ الف', 'پاسخ ب']), grp(inp)
    return gen
def g_rubric(level):
    def gen(rng):
        cats = [c for c in GV.CAT_LIST if c[2] == level and len(c[3]) >= 4]
        if not cats: return
        while True:
            cid, name, lv, ms = rng.choice(cats); k = rng.randint(0, 3)
            good = rng.sample(ms, k)
            others = [c for c in GV.CAT_LIST if GV.LV[c[2]] <= GV.LV[level] and GV.ok_pair(cid, c[0])]
            bad = [rng.choice(rng.choice(others)[3]) for _ in range(3 - k)]
            ans = good + bad; rng.shuffle(ans)
            if len(set(ans)) < 3: continue
            inp = 'پرسش: سه مورد از «' + name + '» نام ببرید.\nپاسخ دانش' + ZW + 'آموز: ' + '، '.join(ans)
            yield rec(rng, level, 'rubric', 'rubric_scoring', 'به پاسخ دانش' + ZW + 'آموز نمرهٔ ۰ تا ۳ بدهید؛ برای هر مورد درست یک نمره.', inp, fa(str(k)),
                      'از سه پاسخ، ' + fa(str(k)) + ' مورد عضو «' + name + '» است.', [fa(str(x)) for x in range(4)]), grp(inp)
    return gen
def g_fact(level, nf):
    def gen(rng):
        while True:
            N = rng.choice(GC.NAMES); ks = rng.sample(GC.KEYS, nf); F = {k: GC.fv(rng, k) for k in ks}
            text = ' '.join(GC.sent(N, k, F[k]) for k in ks); qk = rng.choice(ks)
            good = rng.random() < 0.5
            a = GC.ans_of(qk, F[qk]) if good else GC.dist_of(rng, qk, F[qk])[0]
            if qk == 'buy' and rng.random() < 0.4: a = fa(str(GC.NUMW.index(a) + 2))
            inp = 'متن: ' + text + '\nپرسش: ' + GC.quest(N, qk, F[qk]) + '\nپاسخ دانش' + ZW + 'آموز: ' + a
            yield rec(rng, level, 'reading', 'answer_grading', GI, inp, GRADE[0] if good else GRADE[1],
                      'پاسخ درست «' + str(GC.ans_of(qk, F[qk])) + '» است و در متن آمده است.', GRADE, 'positive' if good else 'negative'), grp(inp)
    return gen
LAB = ['با متن سازگار است', 'با متن ناسازگار است', 'در متن پشتیبانی نشده است']
def g_faith(level, three):
    def gen(rng):
        while True:
            N = rng.choice(GC.NAMES); ks = rng.sample(GC.KEYS, 3); F = {k: GC.fv(rng, k) for k in ks}
            text = ' '.join(GC.sent(N, k, F[k]) for k in ks); c1, c2 = rng.sample(ks, 2)
            mode = rng.choice(['ok', 'bad', 'unk'] if three else ['ok', 'bad'])
            s1 = GC.sent(N, c1, F[c1]); s2 = GC.sent(N, c2, F[c2]); lab = LAB[0]
            if mode == 'bad': s2 = GC.sent(N, c2, GC.alt(rng, c2, F[c2])); lab = LAB[1]
            elif mode == 'unk':
                k3 = rng.choice([k for k in GC.KEYS if k not in ks]); s2 = GC.sent(N, k3, GC.fv(rng, k3)); lab = LAB[2]
            inp = 'متن: ' + text + '\nخلاصه: ' + s1 + ' ' + s2
            yield rec(rng, level, 'faithfulness', 'consistency_check', 'خلاصهٔ زیر را با متن مقایسه کنید و رابطهٔ آن را مشخص کنید.', inp, lab,
                      'خلاصه ' + lab[:-3] + ' است.' if False else 'نتیجه: ' + lab + '.', LAB if three else LAB[:2], 'positive' if mode == 'ok' else 'negative'), grp(inp)
    return gen
def g_partial(level):
    def gen(rng):
        while True:
            N = rng.choice(GC.NAMES); ks = rng.sample(GC.KEYS, 4); F = {k: GC.fv(rng, k) for k in ks}
            text = ' '.join(GC.sent(N, k, F[k]) for k in ks); score = 0; parts = []
            for i, qk in enumerate(rng.sample(ks, 2), 1):
                good = rng.random() < 0.5
                a = GC.ans_of(qk, F[qk]) if good else GC.dist_of(rng, qk, F[qk])[0]
                if good: score += 1
                if qk == 'buy' and rng.random() < 0.4: a = fa(str(GC.NUMW.index(a) + 2))
                parts.append('پرسش ' + fa(str(i)) + ': ' + GC.quest(N, qk, F[qk]) + '\nپاسخ دانش' + ZW + 'آموز: ' + a)
            inp = 'متن: ' + text + '\n' + '\n'.join(parts)
            yield rec(rng, level, 'rubric', 'rubric_scoring', 'برای هر پاسخ درست یک نمره بدهید؛ نمرهٔ کل (۰ تا ۲) را بنویسید.', inp, fa(str(score)),
                      'نمرهٔ کل ' + fa(str(score)) + ' است.', ['۰', '۱', '۲']), grp(inp)
    return gen

LEVEL_GENS = {
 'L0': [g_math('L0', ['add', 'sub'], 1, 20, False), g_lexgrade('L0'), g_rubric('L0')],
 'L1': [g_math('L1', ['add', 'sub'], 10, 99, True), g_fact('L1', 2), g_lexgrade('L1'), g_rubric('L1')],
 'L2': [g_math('L2', ['mul', 'div'], 2, 12, True), g_cmp('L2'), g_lexgrade('L2'), g_rubric('L2')],
 'L3': [g_math('L3', ['two'], 5, 40, True), g_fact('L3', 3), g_faith('L3', False), g_rubric('L3'), g_lexgrade('L3')],
 'L4': [g_math('L4', ['three'], 3, 12, True), g_partial('L4'), g_faith('L4', True), g_rubric('L4'), g_lexgrade('L4')]}
QUOTAS = {'L0': 20000, 'L1': 20000, 'L2': 20000, 'L3': 20000, 'L4': 20000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('eval-' + str(seed) + '-' + level)
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, g = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, g)
    return w.accepted[level]
