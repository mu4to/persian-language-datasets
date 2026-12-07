
import random, zlib, itertools
import plds_lex as L
import gen_comprehension as GC
ZW = L.ZW
fa = L.to_fa_digits
NAMES = L.NAMES_SG
PLACES = L.PLACES
def grp(t): return str(zlib.crc32(t.encode('utf8')))
def rec(rng, level, sub, task, instr, inp, out, expl, opts=None, kind='positive'):
    r = {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl, 'tags': ['writing', level.lower(), sub, kind]}
    if opts is not None:
        o = list(dict.fromkeys(opts))
        assert out in o and len(o) >= 2
        rng.shuffle(o); r['options'] = o; r['answer_index'] = o.index(out)
    return r

COLV = [v for v in L.TR if v.inf in L.COLLOQUIAL_OK]
def reg_pair(rng):
    v = rng.choice(COLV); p = rng.choice((0, 1, 3, 4)); o = rng.choice(v.args)
    if rng.random() < 0.7:
        tm = rng.choice(L.TIME_PRES); fo = L.PRON[p] + ' ' + tm + ' ' + o + ' را ' + L.pres(v, p) + '.'; co = L.PRON[p] + ' ' + tm + ' ' + o + ' رو ' + L.col_pres(v, p) + '.'
    else:
        tm = rng.choice(L.TIME_PAST); fo = L.PRON[p] + ' ' + tm + ' ' + o + ' را ' + L.past(v, p) + '.'; co = L.PRON[p] + ' ' + tm + ' ' + o + ' رو ' + L.col_past(v, p) + '.'
    return fo, co
def g_rewrite(level, k):
    def gen(rng):
        while True:
            ps = [reg_pair(rng) for _ in range(k)]
            f = ' '.join(p[0] for p in ps); c = ' '.join(p[1] for p in ps)
            if rng.random() < 0.5: inp, out, ins = f, c, 'متن رسمی زیر را به زبان محاوره‌ای بازنویسی کنید.'
            else: inp, out, ins = c, f, 'متن محاوره‌ای زیر را به نگارش رسمی بازنویسی کنید.'
            yield rec(rng, level, 'register_rewrite', 'style_rewrite', ins, inp, out, 'در گونهٔ محاوره‌ای «را» به «رو» و فعل‌ها به شکل گفتاری درمی‌آیند و در نگارش رسمی بالعکس.'), grp(inp)
    return gen

CUES = {2: ['ابتدا', 'در پایان'], 3: ['ابتدا', 'سپس', 'در پایان'], 4: ['ابتدا', 'سپس', 'بعد از آن', 'در پایان']}
TMS = ['صبح', 'ظهر', 'عصر', 'شب']
def g_order(level, n):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); ps = rng.sample(PLACES, n)
            if rng.random() < 0.5: sents = [N + ' ' + CUES[n][i] + ' به ' + ps[i] + ' رفت.' for i in range(n)]
            else:
                ts = sorted(rng.sample(range(4), n)); sents = [N + ' ' + TMS[t] + ' به ' + ps[i] + ' رفت.' for i, t in enumerate(ts)]
            perm = list(range(n)); rng.shuffle(perm)
            if perm == list(range(n)): continue
            shown = [sents[i] for i in perm]
            pos = {perm[j]: j for j in range(n)}
            correct = [pos[i] + 1 for i in range(n)]
            cs = '، '.join(fa(str(x)) for x in correct)
            alls = list(itertools.permutations(range(1, n + 1))); rng.shuffle(alls)
            dist = ['، '.join(fa(str(x)) for x in p) for p in alls if list(p) != correct][:3]
            inp = 'جمله‌ها:\n' + '\n'.join(fa(str(j + 1)) + '. ' + shown[j] for j in range(n))
            yield rec(rng, level, 'ordering', 'sentence_ordering', 'شمارهٔ جمله‌ها را به ترتیب منطقی رویدادها بنویسید.', inp, cs,
                      'ترتیب رویدادها را واژه‌هایی مثل «ابتدا»، «سپس»، «در پایان» یا زمان روز (صبح، ظهر، عصر، شب) نشان می‌دهند.', [cs] + dist), grp(inp)
    return gen

CAUSE = [('خسته', 'زود', 'خوابید'), ('بیمار', 'به مدرسه', 'نرفت'), ('گرسنه', 'نان', 'خورد'), ('ناراحت', 'در اتاق', 'نشست'), ('شاد', 'با صدای بلند', 'خندید')]
CONTR = [('خسته', 'به کار ادامه داد'), ('بیمار', 'سر کار رفت'), ('گرسنه', 'غذا نخورد'), ('ناراحت', 'لبخند زد'), ('عصبانی', 'آرام ماند')]
OBJS = ['کتاب', 'مداد', 'دفتر', 'کیف', 'کلاه', 'شال', 'چتر', 'گل']
CONN = ['بنابراین', 'اما', 'زیرا', 'همچنین']
def g_connector(level, kinds):
    def gen(rng):
        while True:
            N = rng.choice(NAMES); kind = rng.choice(kinds); pre = rng.choice(['', 'دیروز ', 'امروز ', 'صبح '])
            if kind == 'result':
                adj, a, vb = rng.choice(CAUSE); s = pre + N + ' ' + adj + ' بود، ____ ' + a + ' ' + vb + '.'; ans = 'بنابراین'; ex = 'جملهٔ دوم نتیجهٔ جملهٔ اول است.'
            elif kind == 'reason':
                adj, a, vb = rng.choice(CAUSE); s = pre + N + ' ' + a + ' ' + vb + '، ____ ' + adj + ' بود.'; ans = 'زیرا'; ex = 'جملهٔ دوم علت جملهٔ اول را می‌گوید.'
            elif kind == 'contrast':
                adj, c = rng.choice(CONTR); s = pre + N + ' ' + adj + ' بود، ____ ' + c + '.'; ans = 'اما'; ex = 'میان دو جمله تضاد یا برخلاف انتظار بودن وجود دارد.'
            else:
                o1, o2 = rng.sample(OBJS, 2); s = pre + N + ' ' + o1 + ' خرید؛ ____ ' + o2 + ' خرید.'; ans = 'همچنین'; ex = 'جملهٔ دوم کاری دیگر از همان نوع را به جملهٔ اول می‌افزاید.'
            yield rec(rng, level, 'cohesion', 'connector_choice', 'حرف ربط مناسب را برای جای خالی انتخاب کنید.', s, ans, ex, CONN), grp(s)
    return gen

OPEN_F = ['با سلام و احترام', 'با عرض سلام و ادب', 'با سلام و وقت بخیر']
OPEN_I = ['سلام دوست خوبم', 'سلام عزیزم', 'هی، سلام!']
CLOSE_F = ['با احترام و تشکر', 'ارادتمند شما', 'با آرزوی موفقیت شما', 'با تشکر فراوان']
CLOSE_I = ['قربانت، فعلاً', 'مواظب خودت باش', 'تا بعد، خداحافظ', 'دوستدار تو']
ROLES_F = ['استاد دانشگاه', 'مدیر شرکت', 'مسئول اداره', 'رئیس بانک', 'سردبیر مجله']
ROLES_I = ['دوست صمیمی', 'برادر', 'خواهر', 'دوست دوران مدرسه', 'هم' + ZW + 'اتاقی']
def g_convention(level):
    def gen(rng):
        while True:
            formal = rng.random() < 0.5; opening = rng.random() < 0.5; nm = rng.choice(NAMES)
            role = rng.choice(ROLES_F if formal else ROLES_I)
            good_pool = (OPEN_F if formal else OPEN_I) if opening else (CLOSE_F if formal else CLOSE_I)
            bad_pool = (OPEN_I if formal else OPEN_F) if opening else (CLOSE_I if formal else CLOSE_F)
            ans = rng.choice(good_pool); dist = rng.sample(bad_pool, 3)
            part = 'آغاز' if opening else 'پایان'
            inp = 'موقعیت: ' + nm + ' می' + ZW + 'خواهد نامه' + ZW + 'ای برای ' + role + ' بنویسد.'
            yield rec(rng, level, 'letter_conventions', 'convention_choice', 'کدام ' + part + ' برای این نامه مناسب‌تر است؟', inp, ans,
                      'مخاطب «' + role + '» ' + ('رسمی' if formal else 'دوستانه') + ' است و ' + part + ' نامه باید با همین سبک هماهنگ باشد.', [ans] + dist), grp(inp + ans)
    return gen

def g_restruct(level, mode):
    VB = {v.past: v for v in L.VERBS}
    def eff(e, p):
        pre, vb = e
        return pre + ' ' + (L.neg_past(VB['رفت'], p) if vb == 'نرفت' else L.past(VB[vb], p))
    def gen(rng):
        while True:
            if mode == 'simple':
                S, p = rng.choice(L.SUBJECTS); adj, a, vb = rng.choice(CAUSE); tm = rng.choice(L.TIME_PAST); e = eff((a, vb), p)
                comp = 'چون ' + S + ' ' + adj + ' ' + L.BUD[p] + '، ' + tm + ' ' + e + '.'
                simp = S + ' ' + adj + ' ' + L.BUD[p] + '. برای همین ' + tm + ' ' + e + '.'
                ex = 'علت و نتیجه با «چون ... ،» در یک جملهٔ مرکب یا با «برای همین» در دو جملهٔ ساده بیان می‌شود.'
            else:
                N = rng.choice(NAMES); adj, c = rng.choice(CONTR)
                comp = 'اگرچه ' + N + ' ' + adj + ' بود، ' + c + '.'
                simp = N + ' ' + adj + ' بود. با این حال ' + c + '.'
                ex = 'مفهوم تضاد با «اگرچه ... ،» در یک جمله یا با «با این حال» در دو جمله بیان می‌شود.'
            if rng.random() < 0.5: inp, out, ins = comp, simp, 'جملهٔ مرکب زیر را به دو جملهٔ ساده تبدیل کنید و معنا را حفظ کنید.'
            else: inp, out, ins = simp, comp, 'دو جملهٔ ساده را با حفظ معنا به یک جملهٔ مرکب تبدیل کنید.'
            yield rec(rng, level, 'restructuring', 'sentence_restructuring', ins, inp, out, ex), grp(inp)
    return gen

def g_summary(level, unk):
    def gen(rng):
        while True:
            N = rng.choice(GC.NAMES); ks = rng.sample(GC.KEYS, 3); F = {k: GC.fv(rng, k) for k in ks}
            text = ' '.join(GC.sent(N, k, F[k]) for k in ks); c1, c2 = rng.sample(ks, 2)
            good = GC.sent(N, c1, F[c1]) + ' ' + GC.sent(N, c2, F[c2])
            w1 = GC.sent(N, c1, GC.alt(rng, c1, F[c1])) + ' ' + GC.sent(N, c2, F[c2])
            w2 = GC.sent(N, c1, F[c1]) + ' ' + GC.sent(N, c2, GC.alt(rng, c2, F[c2]))
            if unk:
                k3 = rng.choice([k for k in GC.KEYS if k not in ks]); w3 = GC.sent(N, c1, F[c1]) + ' ' + GC.sent(N, k3, GC.fv(rng, k3))
            else:
                w3 = GC.sent(N, c1, GC.alt(rng, c1, F[c1])) + ' ' + GC.sent(N, c2, GC.alt(rng, c2, F[c2]))
            if len({good, w1, w2, w3}) < 4: continue
            inp = 'متن: ' + text
            yield rec(rng, level, 'summary', 'summary_selection', 'کدام خلاصه با متن سازگار است؟', inp, good,
                      'فقط این خلاصه اطلاعات را همان‌گونه که در متن آمده است بازگو می‌کند.', [good, w1, w2, w3]), grp(inp + good)
    return gen

LEVEL_GENS = {
 'L0': [g_rewrite('L0', 1), g_order('L0', 2)],
 'L1': [g_rewrite('L1', 2), g_order('L1', 3), g_connector('L1', ['result', 'contrast'])],
 'L2': [g_connector('L2', ['result', 'reason', 'contrast', 'add']), g_convention('L2'), g_restruct('L2', 'simple'), g_order('L2', 4)],
 'L3': [g_restruct('L3', 'concess'), g_summary('L3', False), g_rewrite('L3', 3), g_order('L3', 3)],
 'L4': [g_rewrite('L4', 4), g_summary('L4', True), g_connector('L4', ['result', 'reason', 'contrast', 'add']), g_order('L4', 4)]}
QUOTAS = {'L0': 8000, 'L1': 21000, 'L2': 24000, 'L3': 24000, 'L4': 23000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('writ-' + str(seed) + '-' + level)
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, g = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, g)
    return w.accepted[level]
