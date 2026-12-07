
import random, zlib, itertools
import plds_lex as L
ZW = L.ZW
V = L.VERBS; SUBJ = L.SUBJECTS
def wrong_person(p): return (p + 3) % 6 if p in (2, 5) else (5 if p in (0, 1) else 2)
NUMW = ['دو','سه','چهار','پنج','شش','هفت','هشت','نه']
OBJS = ['کتاب','مداد','دفتر','کیف','کلاه','شال','چتر','گل']
COLORS = ['قرمز','آبی','سبز','زرد','سیاه','سفید','نارنجی','بنفش','صورتی','خاکستری']
CV = [v for v in V if v.inf in ('خریدن','فروختن','آوردن','گرفتن','بردن')]
LABEL = {'agree': 'عدم مطابقت فاعل و فعل', 'order': 'جایگاه نادرست فعل', 'dup': 'تکرار نادرست واژه', 'plural': 'جمع بستن نادرست اسم پس از عدد',
         'adj': 'ترتیب نادرست صفت و اسم', 'prep': 'حرف اضافهٔ نادرست'}
FIX_INSTR = ['خطای جملهٔ زیر را اصلاح کنید.', 'جملهٔ زیر را با کمترین تغییر درست کنید.', 'شکل درست جملهٔ زیر را بنویسید.']
def grp(t): return str(zlib.crc32(t.encode('utf8')))
def rec(rng, level, sub, task, instr, inp, out, expl, opts=None, kind='negative'):
    r = {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl, 'tags': ['correction', level.lower(), sub, kind]}
    if opts is not None:
        o = list(dict.fromkeys(opts))
        assert out in o and len(o) >= 2
        rng.shuffle(o); r['options'] = o; r['answer_index'] = o.index(out)
    return r

def mk(rng, kind):
    S, p = rng.choice(SUBJ)
    pastf = rng.random() < 0.6
    tm = rng.choice(L.TIME_PAST if pastf else L.TIME_PRES)
    fn = L.past if pastf else L.pres
    if kind == 'simple':
        v = rng.choice(V); a = rng.choice(v.args)
        tok = [S, tm, a] + (['را'] if v.tr else []) + [fn(v, p)]
        idx = {}; g = v.inf + a
    else:
        v = rng.choice(CV); o = rng.choice(OBJS); ad = rng.choice(COLORS); n = rng.choice(NUMW)
        tok = [S, tm, n, o, ad, 'را', fn(v, p)]
        idx = {'obj': 3, 'adj': 4, 'o': o}; g = v.inf + o + ad
    return {'tok': tok, 'vi': len(tok) - 1, 'idx': idx, 'p': p, 'v': v, 'fn': fn, 'g': g}
def correct_of(b): return ' '.join(b['tok']) + '.'
def inject(b, ops, rng):
    t = list(b['tok']); vi = b['vi']; ix = b['idx']
    if 'agree' in ops:
        w = b['fn'](b['v'], wrong_person(b['p']))
        if w == t[vi]: return None
        t[vi] = w
    if 'plural' in ops: t[ix['obj']] = L.plural_ha(ix['o'])
    if 'adj' in ops: t[ix['obj']], t[ix['adj']] = t[ix['adj']], t[ix['obj']]
    if 'order' in ops:
        vb = t.pop(vi); t.insert(1, vb)
    if 'dup' in ops:
        j = rng.randrange(0, 3); t.insert(j + 1, t[j])
    s = ' '.join(t) + '.'
    return None if s == correct_of(b) else s
SINGLE_S = [('agree',), ('order',), ('dup',)]
SINGLE_C = [('agree',), ('plural',), ('adj',), ('order',), ('dup',)]
ALL5 = ['agree', 'plural', 'adj', 'order', 'dup']
PAIRS = list(itertools.combinations(ALL5, 2))
TRIPLES = list(itertools.combinations(ALL5, 3))

def g_fix(level, kind, opsets):
    def gen(rng):
        while True:
            b = mk(rng, kind); ops = rng.choice(opsets); s = inject(b, ops, rng)
            if not s: continue
            c = correct_of(b)
            yield rec(rng, level, 'sentence_errors', 'error_correction', rng.choice(FIX_INSTR), s, c,
                      'خطاها: ' + '، '.join(LABEL[o] for o in ops) + '.'), grp(b['g'] + s)
    return gen
def g_cls(level, kind, opsets):
    def gen(rng):
        while True:
            b = mk(rng, kind); ops = rng.choice(opsets); s = inject(b, ops, rng)
            if not s: continue
            lab = LABEL[ops[0]]
            dist = [LABEL[k] for k in rng.sample([k for k in LABEL if k != ops[0]], 3)]
            yield rec(rng, level, 'error_type', 'error_classification', 'نوع خطای جملهٔ زیر را مشخص کنید.', s, lab,
                      'شکل درست جمله: «' + correct_of(b) + '».', [lab] + dist), grp(b['g'] + s)
    return gen
def g_detect(level, kind, opsets):
    def gen(rng):
        while True:
            b = mk(rng, kind); ops = rng.choice(opsets); s = inject(b, ops, rng)
            if not s: continue
            others = [correct_of(mk(rng, kind)) for _ in range(3)]
            if len(set(others + [s])) < 4: continue
            yield rec(rng, level, 'error_detection', 'error_detection', 'کدام جمله از نظر دستوری خطا دارد؟', 'جمله‌های زیر را بررسی کنید.', s,
                      'شکل درست این جمله «' + correct_of(b) + '» است؛ سه جملهٔ دیگر درست‌اند.', [s] + others), grp(b['g'] + s)
    return gen
def g_choice(level):
    def gen(rng):
        while True:
            b = mk(rng, 'complex'); c = correct_of(b); errs = []
            for op in rng.sample(ALL5, 3):
                s = inject(b, (op,), rng)
                if s: errs.append(s)
            if len(set(errs)) < 3: continue
            yield rec(rng, level, 'error_detection', 'error_detection', 'کدام جمله از نظر دستوری درست است؟', 'جمله‌های زیر را بررسی کنید.', c,
                      'سه جملهٔ دیگر هرکدام یک خطای دستوری دارند.', [c] + errs, 'positive'), grp(b['g'] + c)
    return gen
PF = [('{S} با قاشق غذا خورد.', 'با', ['تا', 'بر', 'زیر']), ('{S} کتاب را روی میز گذاشت.', 'روی', ['با', 'تا']), ('{S} از مدرسه به خانه آمد.', 'از', ['با', 'بر', 'روی']),
 ('{S} برای دوستش هدیه خرید.', 'برای', ['روی', 'بر', 'تا']), ('{S} در کلاس نشست.', 'در', ['با', 'از', 'تا']), ('{S} تا شب در کتابخانه ماند.', 'تا', ['با', 'بر']),
 ('{S} به بازار رفت.', 'به', ['با', 'بر']), ('{S} کنار پنجره نشست.', 'کنار', ['با', 'تا']), ('{S} کیف را زیر صندلی گذاشت.', 'زیر', ['با', 'تا']),
 ('{S} با دوستش به پارک رفت.', 'با', ['بر', 'تا', 'زیر']), ('{S} از دوستش کتاب گرفت.', 'از', ['بر', 'تا', 'روی']), ('{S} زیر درخت خوابید.', 'زیر', ['با']),
 ('{S} با خودکار نوشت.', 'با', ['تا', 'زیر']), ('{S} برای مادرش گل خرید.', 'برای', ['روی', 'زیر']), ('{S} پشت در ایستاد.', 'پشت', ['با']), ('{S} به دوستش نامه نوشت.', 'به', ['بر', 'تا'])]
def g_prep(level):
    def gen(rng):
        items = [(S, st, c, w) for S in L.NAMES_SG for st, c, ws in PF for w in ws]
        while True:
            rng.shuffle(items)
            for S, st, c, w in items:
                good = st.format(S=S); bad = good.replace(' ' + c + ' ', ' ' + w + ' ', 1)
                if bad == good: continue
                if rng.random() < 0.5:
                    yield rec(rng, level, 'preposition', 'error_correction', rng.choice(FIX_INSTR), bad, good, 'خطا: ' + LABEL['prep'] + '؛ «' + w + '» باید «' + c + '» باشد.'), grp(bad)
                else:
                    dist = [LABEL[k] for k in rng.sample([k for k in LABEL if k != 'prep'], 3)]
                    yield rec(rng, level, 'error_type', 'error_classification', 'نوع خطای جملهٔ زیر را مشخص کنید.', bad, LABEL['prep'],
                              'شکل درست جمله: «' + good + '».', [LABEL['prep']] + dist), grp(bad)
    return gen

LEVEL_GENS = {
 'L0': [g_fix('L0', 'simple', SINGLE_S), g_detect('L0', 'simple', SINGLE_S)],
 'L1': [g_fix('L1', 'complex', SINGLE_C), g_cls('L1', 'complex', SINGLE_C)],
 'L2': [g_prep('L2'), g_fix('L2', 'simple', [('agree', 'dup'), ('order', 'dup'), ('agree', 'order')]), g_detect('L2', 'complex', SINGLE_C), g_cls('L2', 'simple', SINGLE_S)],
 'L3': [g_fix('L3', 'complex', PAIRS), g_detect('L3', 'complex', PAIRS)],
 'L4': [g_fix('L4', 'complex', TRIPLES), g_choice('L4')]}
QUOTAS = {'L0': 14000, 'L1': 20000, 'L2': 22000, 'L3': 22000, 'L4': 22000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('corr-' + str(seed) + '-' + level)
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, g = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, g)
    return w.accepted[level]
