
import random, zlib
import plds_lex as L
ZW = L.ZW
fa = L.to_fa_digits
def rec(rng, level, sub, task, instr, inp, out, expl, opts):
    o = list(dict.fromkeys(opts))
    assert out in o and len(o) >= 2
    rng.shuffle(o)
    return {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl,
            'tags': ['comprehension', level.lower(), sub], 'options': o, 'answer_index': o.index(out)}
def grp(text): return str(zlib.crc32(text.encode('utf8')))
def MC(rng, level, sub, task, text, q, ans, dist, expl):
    return rec(rng, level, sub, task, 'متن را بخوانید و به پرسش پاسخ دهید.', 'متن: ' + text + '\nپرسش: ' + q, ans, expl, [ans] + [d for d in dist if d != ans]), grp(text + q)

NAMES = L.NAMES_SG
CITIES = ['تهران','شیراز','اصفهان','تبریز','مشهد','یزد','کرمان','رشت','اهواز','کرمانشاه']
HOBBIES = ['کتاب'+ZW+'خوانی','نقاشی','فوتبال','آشپزی','عکاسی','دوچرخه'+ZW+'سواری','شنا','باغبانی']
NUMW = ['دو','سه','چهار','پنج','شش','هفت','هشت','نه','ده']
BUYOBJ = ['کتاب','مداد','دفتر','سیب','پرتقال','بلیت','کیف','گل']
TM = ['صبح','ظهر','عصر','شب']
PLACES = L.PLACES
PROFS = L.PROFESSIONS
KEYS = ['city','prof','hobby','buy','place']
POOLS = {'city': CITIES, 'prof': PROFS, 'hobby': HOBBIES}
def fv(rng, k):
    if k == 'buy': return (rng.choice(NUMW), rng.choice(BUYOBJ))
    if k == 'place': return (rng.choice(PLACES), rng.choice(TM))
    return rng.choice(POOLS[k])
def alt(rng, k, v):
    if k == 'buy': return (rng.choice([x for x in NUMW if x != v[0]]), v[1])
    if k == 'place': return (rng.choice([x for x in PLACES if x != v[0]]), v[1])
    return rng.choice([x for x in POOLS[k] if x != v])
def pred(k, v):
    if k == 'city': return 'در ' + v + ' زندگی می' + ZW + 'کند'
    if k == 'prof': return v + ' است'
    if k == 'hobby': return 'به ' + v + ' علاقه دارد'
    if k == 'buy': return v[0] + ' ' + v[1] + ' خرید'
    return v[1] + ' به ' + v[0] + ' رفت'
def sent(N, k, v): return N + ' ' + pred(k, v) + '.'
def ans_of(k, v): return v[0] if k in ('buy', 'place') else v
def quest(N, k, v):
    if k == 'city': return N + ' در کدام شهر زندگی می' + ZW + 'کند؟'
    if k == 'prof': return 'شغل ' + N + ' چیست؟'
    if k == 'hobby': return N + ' به چه چیزی علاقه دارد؟'
    if k == 'buy': return N + ' چند ' + v[1] + ' خرید؟'
    return N + ' ' + v[1] + ' به کجا رفت؟'
def dist_of(rng, k, v):
    if k == 'buy': pool = [x for x in NUMW if x != v[0]]
    elif k == 'place': pool = [x for x in PLACES if x != v[0]]
    else: pool = [x for x in POOLS[k] if x != v]
    return rng.sample(pool, 3)

def g_single(level, kk):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); ks = rng.sample(KEYS, kk); F = {k: fv(rng, k) for k in ks}
            ss = [sent(N if (i == 0 or rng.random() < 0.5) else 'او', k, F[k]) for i, k in enumerate(ks)]
            qk = rng.choice(ks)
            yield MC(rng, level, 'factual', 'reading_mcq', ' '.join(ss), quest(N, qk, F[qk]), ans_of(qk, F[qk]), dist_of(rng, qk, F[qk]),
                     'پاسخ صریحاً در جملهٔ «' + ss[ks.index(qk)] + '» آمده است.')
    return gen
def g_two_who(level, kk):
    def gen(rng):
        while True:
            A, B = rng.sample(NAMES, 2); ks = rng.sample(KEYS, kk); qk = rng.choice(ks)
            FA = {k: fv(rng, k) for k in ks}; FB = {k: fv(rng, k) for k in ks}
            if FA[qk] == FB[qk]: continue
            text = ' '.join(sent(A, k, FA[k]) for k in ks) + ' ' + ' '.join(sent(B, k, FB[k]) for k in ks)
            who, val = (A, FA[qk]) if rng.random() < 0.5 else (B, FB[qk])
            others = rng.sample([n for n in NAMES if n not in (A, B)], 2)
            yield MC(rng, level, 'who_question', 'reading_mcq', text, 'کدام شخص ' + pred(qk, val) + '؟', who, [A if who == B else B] + others,
                     'فقط «' + who + '» چنین ویژگی‌ای دارد.')
    return gen
def g_seq(level):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); p = rng.sample(PLACES, 3)
            text = N + ' ابتدا به ' + p[0] + ' رفت، سپس به ' + p[1] + ' رفت و در پایان به ' + p[2] + ' رفت.'
            if rng.random() < 0.5: text += ' ' + sent(N, 'city', rng.choice(CITIES))
            t = rng.randrange(4)
            if t == 0: q, a = N + ' ابتدا به کجا رفت؟', p[0]
            elif t == 1: q, a = N + ' در پایان به کجا رفت؟', p[2]
            elif t == 2: q, a = 'پس از رفتن به ' + p[0] + '، ' + N + ' به کجا رفت؟', p[1]
            else: q, a = N + ' بلافاصله پیش از رفتن به ' + p[2] + ' کجا بود؟', p[1]
            yield MC(rng, level, 'sequence', 'reading_mcq', text, q, a, rng.sample([x for x in PLACES if x != a], 3), 'ترتیب رویدادها در جملهٔ نخست متن آمده است.')
    return gen
def g_sum(level):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); o = rng.choice(BUYOBJ); n1, n2 = rng.sample(range(2, 10), 2); t1, t2 = rng.sample(TM, 2)
            text = N + ' ' + t1 + ' ' + NUMW[n1 - 2] + ' ' + o + ' و ' + t2 + ' ' + NUMW[n2 - 2] + ' ' + o + ' دیگر خرید.'
            tot = n1 + n2
            ds = sorted(x for x in {tot + 1, tot - 1, tot + 2, tot - 2, abs(n1 - n2)} if x != tot and x > 0)
            yield MC(rng, level, 'arithmetic', 'inference_mcq', text, N + ' در مجموع چند ' + o + ' خرید؟', fa(str(tot)), [fa(str(x)) for x in rng.sample(ds, 3)],
                     fa(str(n1)) + ' + ' + fa(str(n2)) + ' = ' + fa(str(tot)))
    return gen
def g_age(level):
    def gen(rng):
        while True:
            A, B = rng.sample(NAMES, 2); a, b = rng.sample(range(8, 61), 2)
            text = A + ' ' + fa(str(a)) + ' ساله است و ' + B + ' ' + fa(str(b)) + ' ساله است.'
            if rng.random() < 0.6:
                k = rng.choice(KEYS); text += ' ' + sent(rng.choice([A, B]), k, fv(rng, k))
            r = rng.random()
            if r < 0.35:
                big = A if a > b else B; small = B if big == A else A
                yield MC(rng, level, 'comparison', 'inference_mcq', text, 'چه کسی بزرگ' + ZW + 'تر است؟', big, [small, 'هم' + ZW + 'سن هستند', 'نمی' + ZW + 'توان فهمید'], 'سن بزرگ‌تر یعنی عدد بزرگ‌تر.')
            elif r < 0.7:
                small = A if a < b else B; big = B if small == A else A
                yield MC(rng, level, 'comparison', 'inference_mcq', text, 'چه کسی کوچک' + ZW + 'تر است؟', small, [big, 'هم' + ZW + 'سن هستند', 'نمی' + ZW + 'توان فهمید'], 'سن کوچک‌تر یعنی عدد کوچک‌تر.')
            else:
                d = abs(a - b); ds = [x for x in (d + 1, d + 2, d + 3, d - 1) if x > 0 and x != d]
                yield MC(rng, level, 'arithmetic', 'inference_mcq', text, 'اختلاف سن ' + A + ' و ' + B + ' چند سال است؟', fa(str(d)), [fa(str(x)) for x in rng.sample(ds, 3)],
                         'اختلاف دو سن برابر است با ' + fa(str(d)) + '.')
    return gen
CAUSE = [('خسته','زود','خوابید'),('بیمار','به مدرسه','نرفت'),('گرسنه','نان','خورد'),('ناراحت','در اتاق','نشست'),('شاد','با صدای بلند','خندید')]
def g_cause(level):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); adj, pre, vb = rng.choice(CAUSE)
            text = N + ' ' + adj + ' بود؛ برای همین ' + pre + ' ' + vb + '.'
            if rng.random() < 0.6:
                k = rng.choice(KEYS); text = sent(N, k, fv(rng, k)) + ' ' + text
            yield MC(rng, level, 'cause_effect', 'cause_effect_mcq', text, 'چرا ' + N + ' ' + pre + ' ' + vb + '؟', 'چون ' + adj + ' بود',
                     ['چون ' + c[0] + ' بود' for c in rng.sample([c for c in CAUSE if c[0] != adj], 3)], 'متن علت را با «برای همین» بیان کرده است: ' + adj + ' بودن.')
    return gen
LAB3 = ['درست', 'نادرست', 'در متن نیامده است']
def g_tf(level, nfacts, persons, three):
    def gen(rng):
        while True:
            names = rng.sample(NAMES, persons); facts = []
            for N in names:
                for k in rng.sample(KEYS, nfacts): facts.append((N, k, fv(rng, k)))
            text = ' '.join(sent(N, k, v) for N, k, v in facts)
            mode = rng.choice(['T', 'F', 'U'] if three else ['T', 'F'])
            if mode == 'T':
                N, k, v = rng.choice(facts); st, lab, ex = sent(N, k, v), 'درست', 'این جمله با متن سازگار است.'
            elif mode == 'F':
                N, k, v = rng.choice(facts); st, lab, ex = sent(N, k, alt(rng, k, v)), 'نادرست', 'اطلاعات متن با این جمله فرق دارد.'
            else:
                N = rng.choice(names); have = set(f[1] for f in facts if f[0] == N); absent = [k for k in KEYS if k not in have]
                if not absent: continue
                k = rng.choice(absent); st, lab, ex = sent(N, k, fv(rng, k)), 'در متن نیامده است', 'دربارهٔ این موضوع در متن اطلاعاتی داده نشده است.'
            labs = LAB3 if three else LAB3[:2]
            ins = 'با توجه به متن، جملهٔ زیر درست است، نادرست است یا در متن نیامده است؟' if three else 'با توجه به متن، جملهٔ زیر درست است یا نادرست؟'
            yield rec(rng, level, 'verification', 'true_false_notgiven', ins, 'متن: ' + text + '\nجمله: ' + st, lab, ex, labs), grp(text + st)
    return gen
def g_hop(level):
    def gen(rng):
        while True:
            A, B, C = rng.sample(NAMES, 3); c1, c2 = rng.sample(CITIES, 2)
            ss = [A + ' همسایهٔ ' + B + ' است.', B + ' در ' + c1 + ' زندگی می' + ZW + 'کند.', C + ' در ' + c2 + ' زندگی می' + ZW + 'کند.']
            if rng.random() < 0.5: ss.append(sent(C, 'prof', rng.choice(PROFS)))
            rng.shuffle(ss)
            yield MC(rng, level, 'multi_hop', 'inference_mcq', ' '.join(ss), A + ' در کدام شهر زندگی می' + ZW + 'کند؟', c1, rng.sample([x for x in CITIES if x != c1], 3),
                     A + ' همسایهٔ ' + B + ' است و ' + B + ' در ' + c1 + ' زندگی می‌کند؛ پس ' + A + ' هم در ' + c1 + ' زندگی می‌کند.')
    return gen

LEVEL_GENS = {
 'L0': [g_single('L0', 1), g_single('L0', 2)],
 'L1': [g_single('L1', 3), g_two_who('L1', 2)],
 'L2': [g_seq('L2'), g_sum('L2'), g_tf('L2', 3, 1, False), g_single('L2', 5)],
 'L3': [g_age('L3'), g_cause('L3'), g_tf('L3', 2, 2, False), g_two_who('L3', 3)],
 'L4': [g_hop('L4'), g_tf('L4', 3, 2, True), g_two_who('L4', 4)]}
QUOTAS = {'L0': 20000, 'L1': 20000, 'L2': 20000, 'L3': 20000, 'L4': 20000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('comp-' + str(seed) + '-' + level)
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, g = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, g)
    return w.accepted[level]
