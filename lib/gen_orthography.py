
import random, itertools
import plds_lex as L
ZW = L.ZW
V = L.VERBS; TR = L.TR; INTR = L.INTR; SUBJ = L.SUBJECTS; PR = L.PRON
def sh(xs, rng): xs = list(xs); rng.shuffle(xs); return xs
def rec(rng, level, sub, task, instr, inp, out, expl, opts=None, kind='positive'):
    r = {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl, 'tags': ['orthography', level.lower(), sub, kind]}
    if opts is not None:
        o = list(dict.fromkeys(opts)); assert out in o and len(o) >= 2
        rng.shuffle(o); r['options'] = o; r['answer_index'] = o.index(out)
    return r
def mc(rng, level, sub, task, instr, inp, out, dist, expl, kind='positive'):
    return rec(rng, level, sub, task, instr, inp, out, expl, [out] + [d for d in dist if d != out], kind)

SWAP = {'ص':'ث','ث':'ص','ض':'ظ','ظ':'ض','ذ':'ظ','ط':'ت','ق':'غ','غ':'ق','ح':'ه','ز':'ذ','آ':'ا'}
CONF = [('صندلی','ص','L0'),('صدا','ص','L0'),('صبر','ص','L1'),('صورت','ص','L1'),('صفحه','ص','L1'),('صنعت','ص','L2'),('مصرف','ص','L2'),('صحبت','ص','L2'),('صحنه','ص','L3'),('خلاصه','ص','L2'),('صبح','ص','L0'),('صف','ص','L0'),('مصلحت','ص','L3'),('اصلاح','ص','L3'),('صحیح','ص','L2'),
 ('ثابت','ث','L2'),('ثروت','ث','L2'),('مثال','ث','L1'),('ثانیه','ث','L1'),('حادثه','ث','L3'),('کثیف','ث','L2'),('ثبت','ث','L3'),('بحث','ث','L2'),('مثبت','ث','L3'),
 ('ضروری','ض','L2'),('ضعیف','ض','L1'),('حاضر','ض','L1'),('مریض','ض','L1'),('ضرب','ض','L2'),('تضاد','ض','L3'),('فضا','ض','L2'),('عضو','ض','L2'),('ضمیر','ض','L2'),('ضبط','ض','L3'),('مضمون','ض','L3'),('رضایت','ض','L3'),('اضافه','ض','L2'),
 ('ظرف','ظ','L1'),('ظهر','ظ','L1'),('منظور','ظ','L2'),('ملاحظه','ظ','L3'),('نظم','ظ','L2'),('ظلم','ظ','L2'),('حفظ','ظ','L2'),('نظافت','ظ','L2'),('انتظار','ظ','L2'),('منظره','ظ','L3'),('لحظه','ظ','L1'),('حافظه','ظ','L2'),
 ('ذهن','ذ','L2'),('ذخیره','ذ','L3'),('عذر','ذ','L2'),('غذا','ذ','L0'),('ذوق','ذ','L2'),('گذشته','ذ','L1'),('لذت','ذ','L2'),('مذهب','ذ','L3'),('پذیرفتن','ذ','L3'),
 ('طبیعت','ط','L1'),('طرح','ط','L2'),('طولانی','ط','L2'),('خطر','ط','L2'),('ارتباط','ط','L3'),('اطلاع','ط','L2'),('مطلب','ط','L2'),('سطح','ط','L3'),('طراحی','ط','L3'),('قطار','ط','L1'),('نقطه','ط','L2'),('اطراف','ط','L3'),('طبقه','ط','L2'),('مطالعه','ط','L2'),
 ('قیمت','ق','L1'),('قاشق','ق','L0'),('قدم','ق','L1'),('قهوه','ق','L1'),('قایق','ق','L1'),('قانون','ق','L2'),('اتاق','ق','L0'),('دقیق','ق','L2'),('تحقیق','ق','L3'),('صندوق','ق','L2'),('شوق','ق','L2'),('قدیمی','ق','L1'),
 ('غذا','غ','L0'),('غلط','غ','L1'),('غرور','غ','L2'),('غایب','غ','L2'),('باغ','غ','L0'),('دماغ','غ','L2'),('دروغ','غ','L1'),('غروب','غ','L2'),('غنی','غ','L3'),
 ('حتی','ح','L1'),('حیاط','ح','L0'),('حرف','ح','L0'),('حساب','ح','L1'),('حیوان','ح','L1'),('حرکت','ح','L2'),('حافظه','ح','L2'),('حضور','ح','L2'),('حمایت','ح','L3'),('حقوق','ح','L3'),('حدود','ح','L3'),('سلاح','ح','L3'),
 ('زحمت','ز','L1'),('زیاد','ز','L0'),('زمین','ز','L0'),('زبان','ز','L0'),('زمان','ز','L1'),('روز','ز','L0'),('آزمون','ز','L2'),
 ('آموزش','آ','L1'),('آسمان','آ','L0'),('آینده','آ','L1'),('آواز','آ','L1'),('آخر','آ','L1'),('آرام','آ','L1')]
CONF = list(dict.fromkeys(CONF))
def misspell(word, letter):
    i = word.index(letter); return word[:i] + SWAP[letter] + word[i+1:]
TANVIN = [('حتماً','حتمن','L2'),('اصلاً','اصلن','L2'),('مثلاً','مثلن','L2'),('قطعاً','قطعن','L3'),('معمولاً','معمولن','L2'),('واقعاً','واقعن','L2'),('کاملاً','کاملن','L3'),
 ('فوراً','فورن','L2'),('تقریباً','تقریبن','L3'),('اتفاقاً','اتفاقن','L3'),('لطفاً','لطفن','L1'),('مخصوصاً','مخصوصن','L3'),('ابتدائاً','ابتدائن','L4')]
FRAMES = ['واژهٔ «{w}» را روی تخته نوشت.','معلم از ما خواست واژهٔ «{w}» را املا کنیم.','در متن واژهٔ «{w}» دیده می'+ZW+'شد.','او واژهٔ «{w}» را در دفترش یادداشت کرد.','دانش'+ZW+'آموز واژهٔ «{w}» را درست نوشت.',
 'برای املای «{w}» از فرهنگ لغت کمک گرفتیم.','واژهٔ «{w}» در این جمله تکرار شده است.','کلمهٔ «{w}» را با دقت بخوانید.','در دیکته واژهٔ «{w}» آمد.','املای «{w}» را بررسی کنید.',
 'مریم واژهٔ «{w}» را بلند خواند.','در فهرست واژه‌ها «{w}» هم هست.','سارا «{w}» را زیر خط کشید.','علی «{w}» را روی کاغذ نوشت.','واژهٔ «{w}» پرکاربرد است.',
 'آیا املای «{w}» را می'+ZW+'دانید؟','نویسنده در متن «{w}» را به کار برد.','برای تمرین، «{w}» را سه بار بنویسید.','واژهٔ «{w}» در کتاب درسی آمده است.','معلم «{w}» را روی تابلو نوشت.']
NOUNS = sorted({o for v in TR for o in v.args if ' ' not in o and o not in ('دوستم',)} | set(L.OBJECTS + L.PLACES + L.FOODS))
H_NOUNS = [n for n in NOUNS if n.endswith('ه')]
ADJS = ['بلند','کوتاه','بزرگ','کوچک','سریع','قوی','ضعیف','مهربان','زرنگ','آرام','باهوش','کوشا','ارزان','گران','سبک','سنگین','تمیز','کثیف','تازه','قدیمی','جدید','زیبا','شاد','روشن','تاریک','گرم','سرد','دور','نزدیک','سخت','آسان','ساده','دقیق','منظم','صبور','شجاع','خوشحال','پرتلاش']
def comp(a): return a + ('' if a[-1] in 'ادرزژو' else ZW) + 'تر'
def sup(a): return a + ('' if a[-1] in 'ادرزژو' else ZW) + 'ترین'
SUF = ['ام','ات','اش','مان','تان','شان']
def to_ar(s): return L.to_arabic_letters(s)

def sp_words(level):
    def gen(rng):
        items = [(w, l) for w, l, lv in CONF if lv == level]
        for w, l in sh(items, rng):
            wr = misspell(w, l)
            others = [misspell(w, l2) for l2 in 'صثضظذطقغحزآ' if l2 in w and l2 != l]
            yield mc(rng, level, 'spelling', 'spelling_choice', 'املای درست کدام است؟', f'واژهٔ «{wr}»', w, [wr] + others, f'املای درست «{w}» است؛ در «{wr}» حرف مشتبه به‌جای حرف درست آمده است.'), w
            yield rec(rng, level, 'spelling', 'spelling_correction', 'املای نادرست را اصلاح کنید.', wr, w, f'شکل درست «{w}» است.', None, 'negative'), w + 'c'
            for fr in sh(FRAMES, rng):
                yield rec(rng, level, 'spelling', 'spelling_correction', 'املای نادرست جمله را اصلاح کنید.', fr.format(w=wr), fr.format(w=w), f'واژهٔ «{wr}» نادرست است و شکل درست آن «{w}» است.', None, 'negative'), w + fr[:6]
                yield mc(rng, level, 'spelling', 'spelling_choice', 'در جملهٔ زیر املای درست را برای جای خالی انتخاب کنید.', fr.format(w='____'), w, [wr], f'املای درست واژه «{w}» است.'), w + fr[:6] + 'm'
    return gen

# ---- L0
def g0_numbers(rng):
    for n in sh(range(0, 1000), rng):
        fa = L.to_fa_digits(str(n)); ar = L.to_ar_digits(str(n)); lat = str(n)
        for src, nm in ((lat, 'لاتین'), (ar, 'عربی')):
            yield rec(rng, 'L0', 'digits', 'script_normalization', f'عدد با ارقام {nm} نوشته شده است؛ آن را با ارقام فارسی بنویسید.', src, fa, 'در نگارش فارسی از ارقام فارسی ۰ تا ۹ استفاده می'+ZW+'شود.', None), str(n)
        yield mc(rng, 'L0', 'digits', 'spelling_choice', 'شکل درست عدد با ارقام فارسی کدام است؟', f'عدد {lat}', fa, [ar, lat], 'ارقام فارسی با ارقام عربی (٠١٢) و لاتین متفاوت‌اند.'), str(n)+'m'
def g0_end_punct(rng):
    items = [(v, S, p, a) for v in V for S, p in SUBJ for a in v.args]; rng.shuffle(items)
    for v, S, p, a in items:
        tm = L.TIME_PAST[(len(a)+p) % 5]; s = L.sentence(S, v, a, L.past(v, p), tm)
        yield rec(rng, 'L0', 'punctuation', 'punctuation_insertion', 'علامت پایان جمله را اضافه کنید.', s[:-1], s, 'جملهٔ خبری با نقطه پایان می'+ZW+'یابد.', None), v.inf+a
        q = 'آیا ' + s[:-1] + '؟'
        yield rec(rng, 'L0', 'punctuation', 'punctuation_insertion', 'علامت پایان جمله را اضافه کنید.', 'آیا ' + s[:-1], q, 'جملهٔ پرسشی با علامت سؤال «؟» پایان می'+ZW+'یابد.', None), v.inf+a+'q'
# ---- L1
def g1_zwnj_verb(rng):
    items = [(v, ai, a, S, p) for v in V for ai, a in enumerate(v.args) for S, p in SUBJ]; rng.shuffle(items)
    for v, ai, a, S, p in items:
        for kind, fn, tm in (('مضارع', L.pres, L.TIME_PRES[ai % 4]), ('ماضی استمراری', L.pastprog, 'هر روز')):
            good = fn(v, p); wrongs = L.zwnj_errors(good); g = v.inf + a
            sblank = L.sentence(S, v, a, '____', tm)
            yield mc(rng, 'L1', 'zwnj', 'zwnj_placement', 'شکل درست فعل را (با رعایت نیم‌فاصله) انتخاب کنید.', sblank, good, wrongs, 'پیشوند «می» با نیم‌فاصله از بن فعل جدا می'+ZW+'شود.'), g
            for w in wrongs:
                yield rec(rng, 'L1', 'zwnj', 'spelling_correction', 'نیم‌فاصله را در جملهٔ زیر اصلاح کنید.', L.sentence(S, v, a, w, tm), L.sentence(S, v, a, good, tm), f'شکل درست فعل «{good}» با نیم‌فاصله است.', None, 'negative'), g + 'c'
def g1_plural(rng):
    for n in sh(NOUNS, rng):
        pl = L.plural_ha(n); wr = n + ' ها'
        yield mc(rng, 'L1', 'zwnj', 'zwnj_placement', 'شکل درست جمع واژه را انتخاب کنید.', f'جمع «{n}»', pl, [wr], 'نشانهٔ جمع «ها» به‌صورت متصل یا با نیم‌فاصله نوشته می'+ZW+'شود، نه با فاصله.'), n
        for fr in ['علی {} را خرید.','در اتاق {} زیادی بود.','او {} را مرتب کرد.','ما {} را دیدیم.','مریم {} را آورد.','برای {} هزینه کردیم.']:
            yield rec(rng, 'L1', 'zwnj', 'spelling_correction', 'فاصله‌گذاری نشانهٔ جمع را اصلاح کنید.', fr.format(wr), fr.format(pl), f'«{pl}» درست است؛ «ها» با فاصله جدا نمی'+ZW+'شود.', None, 'negative'), n + fr[:5]
def g1_comma_list(rng):
    names = L.NAMES_SG
    for _ in range(40000):
        k = rng.choice((3, 4)); ns = rng.sample(names, k); v = rng.choice(INTR); c = rng.choice(v.args); tm = rng.choice(L.TIME_PAST)
        lst = '، '.join(ns[:-1]) + ' و ' + ns[-1]; lstn = ' '.join(ns[:-1]) + ' و ' + ns[-1]
        yield rec(rng, 'L1', 'punctuation', 'punctuation_insertion', 'ویرگول فارسی (،) را در جای مناسب بگذارید.', f'{lstn} {tm} {c} {L.past(v,5)}.', f'{lst} {tm} {c} {L.past(v,5)}.', 'در شمارش چند نام، میان اسم‌ها ویرگول فارسی «،» می'+ZW+'آید و پیش از آخرین مورد «و» به کار می'+ZW+'رود.', None), ''.join(ns)+v.inf
# ---- L2
def g2_zwnj_neg_comp(rng):
    items = [(v, ai, a, S, p) for v in V for ai, a in enumerate(v.args) for S, p in SUBJ]; rng.shuffle(items)
    for v, ai, a, S, p in items:
        tm = L.TIME_PRES[ai % 4]; good = L.neg_pres(v, p); g = v.inf + a
        yield mc(rng, 'L2', 'zwnj', 'zwnj_placement', 'شکل درست فعل منفی را انتخاب کنید.', L.sentence(S, v, a, '____', tm), good, L.zwnj_errors(good), 'نشانهٔ نفی استمراری «نمی» با نیم‌فاصله به بن فعل می'+ZW+'چسبد.'), g
        good2 = L.neg_past(v, p); t2 = 'دیروز'
        if not good2.startswith('نیا'):
            yield rec(rng, 'L2', 'zwnj', 'spelling_correction', 'پیشوند نفی را در فعل جمله درست کنید.', L.sentence(S, v, a, 'ن ' + good2[1:], t2), L.sentence(S, v, a, good2, t2), 'پیشوند نفی «ن» بدون فاصله به فعل می'+ZW+'چسبد.', None, 'negative'), g + 'n'
def g2_comp_sup(rng):
    for adj in sh(ADJS, rng):
        c, s = comp(adj), sup(adj)
        yield mc(rng, 'L2', 'zwnj', 'zwnj_placement', 'شکل درست صفت برتر را انتخاب کنید.', f'صفت برتر «{adj}»', c, [adj + ' تر'], 'پسوند «ـتر» به صفت می'+ZW+'چسبد؛ بعد از حروف چسبان نیم‌فاصله می'+ZW+'آید.'), adj
        yield mc(rng, 'L2', 'zwnj', 'zwnj_placement', 'شکل درست صفت عالی را انتخاب کنید.', f'صفت عالی «{adj}»', s, [adj + ' ترین'], 'پسوند «ـترین» به صفت می'+ZW+'چسبد.'), adj + 's'
        for A, B in itertools.permutations(L.NAMES_SG[:12], 2):
            yield rec(rng, 'L2', 'zwnj', 'spelling_correction', 'فاصله‌گذاری صفت برتر را اصلاح کنید.', f'{A} از {B} {adj} تر است.', f'{A} از {B} {c} است.', f'«{c}» درست است؛ پسوند «ـتر» جدا از صفت نوشته نمی'+ZW+'شود.', None, 'negative'), adj + A + B
def g2_pron_suffix(rng):
    for n in sh(H_NOUNS, rng):
        for i, sf in enumerate(SUF):
            good = n + ZW + sf; bad = [n + sf, n + ' ' + sf]
            yield mc(rng, 'L2', 'zwnj', 'zwnj_placement', 'شکل درست واژه با ضمیر متصل را انتخاب کنید.', f'{n} + {L.PRON[i]}', good, bad, 'پس از «ه» غیرملفوظ، ضمیر متصل با نیم‌فاصله نوشته می'+ZW+'شود.'), n + str(i)
            for fr in ['{} را پیدا کردم.','{} بزرگ است.','دربارهٔ {} صحبت کردیم.','{} قدیمی است.']:
                yield rec(rng, 'L2', 'zwnj', 'spelling_correction', 'نیم‌فاصله را در جمله اصلاح کنید.', fr.format(bad[0]), fr.format(good), f'«{good}» با نیم‌فاصله درست است.', None, 'negative'), n + str(i) + fr[:3]
def g2_indef(rng):
    for n in sh(H_NOUNS, rng):
        good = n + ZW + 'ای'
        for fr in ['علی {} خرید.','او {} را دید.','ما {} ساختیم.','مریم {} آورد.']:
            for bad in (n + 'ای', n + ' ای'):
                yield rec(rng, 'L2', 'zwnj', 'spelling_correction', 'نشانهٔ نکره را در جمله اصلاح کنید.', fr.format(bad), fr.format(good), f'«{good}» درست است؛ «ی» نکره پس از «ه» با نیم‌فاصله می'+ZW+'آید.', None, 'negative'), n + fr[:3] + bad
def g2_arabic_letters(rng):
    items = [(v, S, p, a) for v in V for S, p in SUBJ for a in v.args]; rng.shuffle(items)
    for v, S, p, a in items:
        s = L.sentence(S, v, a, L.past(v, p), L.TIME_PAST[(len(a)+p) % 5]); ar = to_ar(s)
        if ar != s:
            yield rec(rng, 'L2', 'script', 'script_normalization', 'حروف عربی «ي» و «ك» را با «ی» و «ک» فارسی جایگزین کنید.', ar, s, 'در نگارش فارسی از «ی» و «ک» فارسی استفاده می'+ZW+'شود.', None, 'negative'), v.inf + a
# ---- L3
def g3_punct(rng):
    CAUSE = [('خسته',('زود','خوابید')),('بیمار',('به مدرسه','نرفت')),('گرسنه',('نان را','خورد')),('مریض',('در خانه','ماند')),('شاد',('با صدای بلند','خندید')),('ناراحت',('در اتاق','نشست')),('خوشحال',('در حیاط','دوید')),('آماده',('به مدرسه','رفت'))]
    VB = {v.past: v for v in V}
    def eff(e, p):
        pre, verb = e
        return pre + ' ' + (L.neg_past(VB['رفت'], p) if verb == 'نرفت' else L.past(VB[verb], p))
    items = [(S, p, adj, e) for S, p in SUBJ for adj, e in CAUSE]; rng.shuffle(items)
    for S, p, adj, e in items:
        good = f'چون {S} {adj} {L.BUD[p]}، {eff(e,p)}.'; bad = good.replace('،', '')
        yield rec(rng, 'L3', 'punctuation', 'punctuation_insertion', 'ویرگول را در جای مناسب جملهٔ مرکب بگذارید.', bad, good, 'پس از بند وابستهٔ آغازین ویرگول می'+ZW+'آید.', None), adj + S
        good2 = f'{S} {adj} {L.BUD[p]}؛ برای همین {eff(e,p)}.'; bad2 = f'{S} {adj} {L.BUD[p]} برای همین {eff(e,p)}.'
        yield rec(rng, 'L3', 'punctuation', 'punctuation_insertion', 'نشانهٔ نگارشی مناسب را در جمله بگذارید.', bad2, good2, 'میان دو جملهٔ مستقل و مرتبط می'+ZW+'توان از نقطه‌ویرگول «؛» استفاده کرد.', None), adj + S + 's'
    for S, p in SUBJ:
        for v in TR:
            for a in v.args:
                yield rec(rng, 'L3', 'punctuation', 'punctuation_insertion', 'دونقطه و گیومه را در جای مناسب بگذارید.', f'{S} گفت شما {a} را {L.pres(v,4)}.', f'{S} گفت: «شما {a} را {L.pres(v,4)}».', 'پس از فعل گفتن، نقل‌قول با دونقطه و گیومهٔ فارسی «» نشان داده می'+ZW+'شود.', None), v.inf + a + S
def g3_tanvin(rng):
    for w, bad, lv in TANVIN:
        for S, p in SUBJ:
            for v in INTR:
                if rng.random() < 0.5: continue
                c = rng.choice(v.args)
                yield rec(rng, 'L3', 'spelling', 'spelling_correction', 'املای نادرست قید را در جمله اصلاح کنید.', f'{S} {bad} {c} {L.past(v,p)}.', f'{S} {w} {c} {L.past(v,p)}.', f'«{w}» با تنوین نصب (ـاً) نوشته می'+ZW+'شود؛ «{bad}» نادرست است.'.replace('{bad}', bad), None, 'negative'), w + S + v.inf
        yield mc(rng, 'L3', 'spelling', 'spelling_choice', 'املای درست قید را انتخاب کنید.', f'قید «{bad}»', w, [bad], 'قیدهای عربی‌تبار با تنوین نصب نوشته می'+ZW+'شوند.'), w
def g3_homophone(rng):
    for w, frame, other in L_HOMO:
        yield mc(rng, 'L3', 'spelling', 'spelling_choice', 'با توجه به معنای جمله، املای درست را انتخاب کنید.', frame, w, [other], f'با توجه به معنا، «{w}» درست است و «{other}» واژهٔ دیگری با معنای متفاوت است.'), w
# ---- L4
def g4_multi_error(rng):
    items = [(v, S, p, a) for v in V for S, p in SUBJ for a in v.args]; rng.shuffle(items)
    for v, S, p, a in items:
        n = rng.randint(2, 9); tm = L.TIME_PRES[(len(a)+p) % 4]
        base = f'{S} {tm} {L.to_fa_digits(str(n))} {a} را {L.pres(v,p)}.'
        ops = []
        if ZW in L.pres(v, p): ops.append('zw')
        if any(c in base for c in 'یک'): ops.append('ar')
        ops += ['dig', 'dot']
        for k, _rep in itertools.product((2, 3), range(3)):
            if len(ops) < k: continue
            ch = rng.sample(ops, k); s = base; expl = []
            for o in ch:
                if o == 'zw': s = s.replace(L.pres(v, p), L.pres(v, p).replace(ZW, rng.choice(['', ' ']))); expl.append('نیم‌فاصله')
                if o == 'dig': s = s.replace(L.to_fa_digits(str(n)), str(n) if rng.random() < .5 else L.to_ar_digits(str(n))); expl.append('رقم')
                if o == 'dot': s = s[:-1]; expl.append('نقطه')
            if 'ar' in ch: s = to_ar(s); expl.append('حروف عربی')
            if s != base:
                yield rec(rng, 'L4', 'mixed_errors', 'spelling_correction', 'همهٔ خطاهای نگارشی جمله را (نیم‌فاصله، ارقام، حروف و نشانه‌گذاری) اصلاح کنید.', s, base, 'خطاها: ' + '، '.join(expl) + '.', None, 'negative'), v.inf + a + str(k) + str(_rep)
def g4_long_norm(rng):
    for S, p in SUBJ:
        for v in TR:
            for a in v.args:
                n = rng.randint(10, 999); s1 = L.sentence(S, v, a, L.past(v, p), 'دیروز')
                s2 = f'{L.NAMES_SG[(len(a)+p)%20]} {n} {a} را برای {S} آورد.'
                good = s1 + ' ' + s2.replace(str(n), L.to_fa_digits(str(n)))
                bad = to_ar(s1) + ' ' + to_ar(s2.replace(str(n), L.to_ar_digits(str(n))))
                if good != bad:
                    yield rec(rng, 'L4', 'script', 'script_normalization', 'متن را از نظر حروف و ارقام فارسی‌سازی کنید.', bad, good, 'حروف «ي»، «ك» و ارقام عربی باید با «ی»، «ک» و ارقام فارسی جایگزین شوند.', None, 'negative'), v.inf + a + S

def _imp(v):
    return v.subj[:-1] if v.subj == 'بیای' else v.subj
def g3_vocative(rng):
    items = [(N, v, o) for N in L.NAMES_SG for v in TR for o in v.args]; rng.shuffle(items)
    for N, v, o in items:
        yield rec(rng, 'L3', 'punctuation', 'punctuation_insertion', 'ویرگول و علامت تعجب را در جملهٔ امری (خطاب) بگذارید.', f'{N} {o} را {_imp(v)}', f'{N}، {o} را {_imp(v)}!', 'پس از منادا ویرگول می'+ZW+'آید و جملهٔ امری می'+ZW+'تواند با علامت تعجب پایان یابد.', None), N + v.inf + o
def g3_colon_list(rng):
    items = [(S, p, v, c) for S, p in SUBJ for v in TR for c in itertools.combinations(v.args, 3)]; rng.shuffle(items)
    for S, p, v, c in items:
        lst = f'{c[0]}، {c[1]} و {c[2]}'; lstn = f'{c[0]} {c[1]} و {c[2]}'
        yield rec(rng, 'L3', 'punctuation', 'punctuation_insertion', 'دونقطه و ویرگول‌ها را در فهرست بگذارید.', f'{S} این چیزها را {L.past(v,p)} {lstn}', f'{S} این چیزها را {L.past(v,p)}: {lst}.', 'پیش از شمارش فهرست دونقطه می'+ZW+'آید و میان موارد ویرگول فارسی «،» به کار می'+ZW+'رود.', None), S + v.inf + c[0] + c[1]

L_HOMO = [(w, f, o) for (w, f, o) in L.__dict__.get('HOMOPHONES', [])]

LEVEL_GENS = {
 'L0': [sp_words('L0'), g0_numbers, g0_end_punct],
 'L1': [sp_words('L1'), g1_zwnj_verb, g1_plural, g1_comma_list],
 'L2': [sp_words('L2'), g2_zwnj_neg_comp, g2_comp_sup, g2_pron_suffix, g2_indef, g2_arabic_letters],
 'L3': [sp_words('L3'), g3_punct, g3_tanvin, g3_homophone, g3_vocative, g3_colon_list],
 'L4': [g4_multi_error, g4_long_norm, sp_words('L4')]}
QUOTAS = {'L0': 11000, 'L1': 19000, 'L2': 22500, 'L3': 23800, 'L4': 26000}

def run_level(w, level, quota, seed=2026):
    rng = random.Random(f'orth-{seed}-{level}')
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, grp = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, grp)
    return w.accepted[level]
