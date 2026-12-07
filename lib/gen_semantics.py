
import random, itertools
import plds_lex as L
import gen_vocabulary as GV
ZW = L.ZW
LV = GV.LV
def fz(s): return s.replace('~', ZW)
def sh(xs, rng):
    xs = list(xs); rng.shuffle(xs); return xs
def rec(rng, level, sub, task, instr, inp, out, expl, opts=None):
    r = {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl, 'tags': ['semantics', level.lower(), sub]}
    if opts is not None:
        o = list(dict.fromkeys(opts))
        assert out in o and len(o) >= 2
        rng.shuffle(o); r['options'] = o; r['answer_index'] = o.index(out)
    return r
def mc(rng, level, sub, task, instr, inp, out, dist, expl):
    return rec(rng, level, sub, task, instr, inp, out, expl, [out] + [d for d in dist if d != out])

SYN_X = [('اندوه','غم','L4'),('شادمانی','خوشحالی','L4'),('دلاور','شجاع','L4'),('بیم','هراس','L4'),('ستایش','تحسین','L4'),('نکوهش','سرزنش','L4'),('پیمان','عهد','L4'),
 ('گفتار','سخن','L4'),('کردار','عمل','L4'),('رهایی','آزادی','L4'),('رنج','سختی','L4'),('خرد','عقل','L4'),('نبرد','جنگ','L4'),('درخشان','تابناک','L4'),('همیشه','هماره','L4'),
 ('شگفت','عجیب','L3'),('بها','قیمت','L3'),('میهن','وطن','L3'),('ناگهان','یکباره','L3'),('آهسته','کند','L2'),('بسیار','خیلی','L2')]
ANT_X = [('آزادی','بردگی','L4'),('دانایی','نادانی','L3'),('عدالت','ستم','L4'),('سود','زیان','L3'),('ساده','پیچیده','L3'),('همیشه','هرگز','L3'),('روشنایی','تاریکی','L2'),
 ('بیداری','خواب','L2'),('ثروت','فقر','L3'),('عشق','نفرت','L3'),('حقیقت','دروغ','L3'),('زندگی','مرگ','L3'),('سکوت','فریاد','L3'),('پیشرفت','پسرفت','L4'),
 ('اتحاد','تفرقه','L4'),('امنیت','ناامنی','L4'),('خوشبختی','بدبختی','L3')]
SYN_ALL = list(L.SYNONYMS) + SYN_X
ANT_ALL = list(L.ANTONYMS) + ANT_X
EXTRA = [('شاد','راضی'),('ترس','بیم'),('ترسو','بزدل'),('شجاع','دلیر'),('خوب','نیکو'),('کم','اندک'),('فراوان','بسیار'),('همراه','رفیق'),('دوست','یار'),('رفیق','دوست'),
 ('دانش','علم'),('دانا','آگاه'),('دانش','دانا'),('دانا','دانایی'),('آسان','ساده'),('سخت','دشوار'),('زیاد','فراوان'),('زیاد','بسیار'),('غم','غمگین'),('شادمانی','شاد'),
 ('ترس','ترسو'),('سخن','گفتگو'),('روشنایی','روشن'),('تاریکی','تاریک')]
parent = {}
def find(x):
    parent.setdefault(x, x)
    while parent[x] != x:
        parent[x] = parent[parent[x]]; x = parent[x]
    return x
def union(a, b):
    ra, rb = find(a), find(b)
    if ra != rb: parent[ra] = rb
for a, b, lv in SYN_ALL: union(a, b)
for a, b, lv in ANT_ALL: find(a); find(b)
for a, b in EXTRA: union(a, b)
OPP = {}
for a, b, lv in ANT_ALL:
    OPP.setdefault(find(a), set()).add(find(b)); OPP.setdefault(find(b), set()).add(find(a))
ALLW = sorted(parent.keys())
def far_words(ws, rng, k):
    bad = set()
    for w in ws:
        r = find(w); bad.add(r); bad |= OPP.get(r, set())
    return rng.sample([x for x in ALLW if find(x) not in bad], k)
def syn_trap(w, rng):
    c = [x for x in ALLW if find(x) == find(w) and x != w]
    return rng.choice(c) if c else None
def ant_trap(w, rng):
    opps = OPP.get(find(w), set())
    c = [x for x in ALLW if find(x) in opps]
    return rng.choice(c) if c else None

SYN_INSTR = ['کدام واژه هم‌معنای واژهٔ زیر است؟', 'مترادف واژهٔ زیر را انتخاب کنید.', 'نزدیک‌ترین واژه از نظر معنا به واژهٔ زیر کدام است؟', 'کدام گزینه می‌تواند جانشین واژهٔ زیر شود؟']
ANT_INSTR = ['کدام واژه متضاد واژهٔ زیر است؟', 'متضاد واژهٔ زیر را انتخاب کنید.', 'کدام گزینه در برابر واژهٔ زیر قرار می‌گیرد؟', 'واژهٔ مخالف از نظر معنا را پیدا کنید.']
def g_syn(level):
    def gen(rng):
        items = []
        for a, b, lv in SYN_ALL:
            if lv == level: items += [(a, b), (b, a)]
        for rep in range(80):
            for t, s in sh(items, rng):
                tr = ant_trap(t, rng)
                dist = (far_words([t, s], rng, 2) + [tr]) if tr else far_words([t, s], rng, 3)
                yield mc(rng, level, 'synonyms', 'synonym_choice', SYN_INSTR[rep % 4], 'واژهٔ «' + t + '»', s, dist, '«' + s + '» هم‌معنای «' + t + '» است.'), t + s
    return gen
def g_ant(level):
    def gen(rng):
        items = []
        for a, b, lv in ANT_ALL:
            if lv == level: items += [(a, b), (b, a)]
        for rep in range(80):
            for t, s in sh(items, rng):
                tr = syn_trap(t, rng)
                dist = (far_words([t, s], rng, 2) + [tr]) if tr else far_words([t, s], rng, 3)
                yield mc(rng, level, 'antonyms', 'antonym_choice', ANT_INSTR[rep % 4], 'واژهٔ «' + t + '»', s, dist, '«' + s + '» متضاد «' + t + '» است.'), t + s
    return gen

def g_analogy_pairs(level, kind):
    allp = ANT_ALL if kind == 'ant' else SYN_ALL
    rel = 'تضاد' if kind == 'ant' else 'هم‌معنایی'
    def gen(rng):
        P1 = [(a, b) for a, b, lv in allp if lv == level]
        P2 = [(a, b) for a, b, lv in allp if LV[lv] <= LV[level]]
        combos = [(p, q) for p in P1 for q in P2 if find(p[0]) != find(q[0]) and find(p[0]) != find(q[1])]
        for rep in range(3):
            rng.shuffle(combos)
            for p, q in combos:
                for flip in (False, True):
                    a, b = (p[1], p[0]) if flip else p
                    c, d = (q[1], q[0]) if flip else q
                    yield mc(rng, level, 'analogy', 'analogy', 'رابطهٔ دو واژهٔ اول را بیابید و جای خالی را کامل کنید.', '«' + a + '» : «' + b + '» :: «' + c + '» : ؟', d, far_words([c, d], rng, 3),
                             'رابطهٔ «' + a + '» و «' + b + '» ' + rel + ' است؛ پس برای «' + c + '» واژهٔ «' + d + '» درست است.'), a + c
    return gen
def g_analogy_cat(level):
    def gen(rng):
        first = [(cid, name, w) for cid, name, lv, ms in GV.CAT_LIST if lv == level for w in ms]
        second = [(cid, name, w) for cid, name, lv, ms in GV.CAT_LIST if LV[lv] <= LV[level] for w in ms]
        for rep in range(8):
            rng.shuffle(first)
            for cid1, n1, w1 in first:
                cands = [x for x in second if x[0] != cid1]
                if not cands: continue
                for cid2, n2, w2 in rng.sample(cands, min(40, len(cands))):
                    others = [c for c in GV.CAT_LIST if LV[c[2]] <= LV[level] and c[0] != cid2 and GV.ok_pair(cid2, c[0])]
                    if len(others) < 3: continue
                    dist = [c[1] for c in rng.sample(others, 3)]
                    yield mc(rng, level, 'analogy', 'analogy', 'رابطهٔ دو واژهٔ اول (عضو و دسته) را بیابید و جای خالی را کامل کنید.', '«' + w1 + '» : «' + n1 + '» :: «' + w2 + '» : ؟', n2, dist,
                             '«' + w1 + '» عضو دستهٔ «' + n1 + '» است؛ پس «' + w2 + '» عضو دستهٔ «' + n2 + '» است.'), w1 + w2
    return gen
WORK = [('پزشک','بیمارستان'),('معلم','مدرسه'),('کتابدار','کتابخانه'),('نانوا','نانوایی'),('کشاورز','مزرعه'),('نجار','کارگاه'),('آشپز','آشپزخانه'),('باغبان','باغ'),('خیاط','خیاطی'),('ورزشکار','ورزشگاه')]
def g_work(level):
    def gen(rng):
        combos = [(p, q) for p in WORK for q in WORK if p != q]
        for rep in range(4):
            rng.shuffle(combos)
            for p, q in combos:
                dist = rng.sample([w[1] for w in WORK if w[1] not in (q[1], p[1])], 3)
                yield mc(rng, level, 'analogy', 'analogy', 'رابطهٔ دو واژهٔ اول (شغل و محل کار) را بیابید و جای خالی را کامل کنید.', '«' + p[0] + '» : «' + p[1] + '» :: «' + q[0] + '» : ؟', q[1], dist,
                         '«' + p[1] + '» محل کار «' + p[0] + '» است؛ پس محل کار «' + q[0] + '» «' + q[1] + '» است.'), p[0] + q[0]
    return gen

CATM = {c[0]: c[3] for c in GV.CAT_LIST}
ENT_LV = {'fruit': 'L1', 'veg': 'L1', 'animal': 'L1', 'drink': 'L1', 'bird': 'L2', 'vehicle': 'L2'}
ENT_NAME = {'fruit': 'میوه', 'veg': 'سبزی', 'animal': 'حیوان', 'bird': 'پرنده', 'vehicle': 'وسیلهٔ نقلیه', 'drink': 'نوشیدنی'}
YES = fz('نتیجه می~شود'); NO = fz('نتیجه نمی~شود')
def ent_sentences(cid, S, p, tm, w):
    E = L.EP[p]; h = S + ' ' + tm + ' '
    if cid == 'fruit': return h + w + ' خورد' + E + '.', h + 'میوه خورد' + E + '.', h + 'سبزی خورد' + E + '.'
    if cid == 'veg': return h + w + ' خورد' + E + '.', h + 'سبزی خورد' + E + '.', h + 'میوه خورد' + E + '.'
    if cid == 'animal': return h + 'یک ' + w + ' دید' + E + '.', h + 'یک حیوان دید' + E + '.', h + 'یک پرنده دید' + E + '.'
    if cid == 'bird': return h + 'یک ' + w + ' دید' + E + '.', h + 'یک پرنده دید' + E + '.', h + 'یک ماهی دید' + E + '.'
    if cid == 'vehicle': return h + 'با ' + w + ' رفت' + E + '.', h + 'با وسیلهٔ نقلیه رفت' + E + '.', h + 'پیاده رفت' + E + '.'
    return h + w + ' نوشید' + E + '.', h + 'نوشیدنی نوشید' + E + '.', h + 'غذا نوشید' + E + '.'
def g_entail(level):
    def gen(rng):
        words = [(cid, w) for cid, lv in ENT_LV.items() if lv == level for w in CATM[cid]]
        combos = [(cid, w, S, p, tm) for cid, w in words for S, p in L.SUBJECTS for tm in L.TIME_PAST]
        rng.shuffle(combos)
        for cid, w, S, p, tm in combos:
            prem, ent, non = ent_sentences(cid, S, p, tm, w)
            for hyp, lab, ex in ((ent, YES, '«' + w + '» نوعی ' + ENT_NAME[cid] + ' است، پس جملهٔ دوم نتیجه می‌شود.'), (non, NO, 'جملهٔ دوم دربارهٔ چیز دیگری است و از جملهٔ اول نتیجه نمی‌شود.')):
                yield rec(rng, level, 'entailment', 'entailment', 'با فرض درست بودن جملهٔ اول، آیا جملهٔ دوم از آن نتیجه می‌شود؟', 'جملهٔ اول: ' + prem + '\nجملهٔ دوم: ' + hyp, lab, ex, [YES, NO]), cid + w
    return gen

PLV = [('خوردن', ['نان','کیک','غذا','شیرینی','میوه']), ('پوشیدن', ['لباس','کفش','کت','پیراهن','کلاه','شلوار']), ('خواندن', ['کتاب','نامه','مقاله','شعر','روزنامه']), ('کاشتن', ['درخت','گل','نهال','بوته'])]
WRONG_POOL = {'خوردن': ['لباس','کفش','کتاب','نامه','درخت','گل','کلاه','شعر'], 'پوشیدن': ['نان','کیک','کتاب','نامه','درخت','گل','غذا','شعر'],
 'خواندن': ['نان','کیک','لباس','کفش','درخت','گل','کلاه','غذا'], 'کاشتن': ['نان','کیک','لباس','کفش','کتاب','نامه','شعر','کلاه']}
def g_plaus(level):
    def gen(rng):
        VB = {v.inf: v for v in L.VERBS}
        tms = L.TIME_PRES if level == 'L0' else L.TIME_PAST
        combos = [(vi, o, S, p, tm) for vi, objs in PLV for o in objs for S, p in L.SUBJECTS for tm in tms]
        for rep in range(3):
            rng.shuffle(combos)
            for vi, o, S, p, tm in combos:
                v = VB[vi]; vf = L.pres(v, p) if level == 'L0' else L.past(v, p)
                yield mc(rng, level, 'plausibility', 'semantic_plausibility', 'کدام واژه برای جای خالی از نظر معنایی طبیعی است؟', S + ' ' + tm + ' ____ را ' + vf + '.', o, rng.sample(WRONG_POOL[vi], 3),
                         'فعل «' + vf + '» با «' + o + '» سازگار است و گزینه‌های دیگر با این فعل معنا نمی‌دهند.'), vi + o + S
    return gen

REL_FR = [('{S} {tm} {w} را فروخت.','خانه','منزل','L2'),('{S} {tm} {w} را نوشت.','جواب','پاسخ','L2'),('{S} {tm} {w} را پرسید.','سؤال','پرسش','L2'),
 ('{S} {tm} {w} را پیدا کرد.','راه','مسیر','L2'),('{S} {tm} {w} را دید.','پزشک','دکتر','L2'),('{S} {tm} {w} را به مدرسه برد.','بچه','فرزند','L2'),
 ('{S} {tm} با استاد {w} کرد.','دیدار','ملاقات','L3'),('{S} {tm} برای {w} آماده شد.','سفر','مسافرت','L3')]
REL_ADJ = [('زیبا','قشنگ',['خانه','باغ','تابلو','شهر','لباس','شعر','عکس'],'syn','L2'),('سخت','دشوار',['مسئله','امتحان','درس','کار','سؤال'],'syn','L2'),
 ('آسان','ساده',['مسئله','امتحان','درس','کار','سؤال'],'syn','L2'),('بزرگ','کوچک',['خانه','باغ','اتاق','ماشین','شهر','کیف','میز'],'ant','L2'),
 ('بلند','کوتاه',['درخت','دیوار','ساختمان','پل','ریسمان'],'ant','L2'),('گرم','سرد',['چای','غذا','آب','هوا','اتاق','سوپ'],'ant','L2'),
 ('تازه','کهنه',['نان','لباس','کتاب','خانه'],'ant','L2'),('روشن','تاریک',['اتاق','خیابان','کوچه','سالن'],'ant','L2'),
 ('تمیز','کثیف',['اتاق','لباس','میز','ظرف','حیاط'],'ant','L2'),('سبک','سنگین',['کیف','جعبه','بار','میز'],'ant','L3'),('ارزان','گران',['لباس','خانه','ماشین','میوه','کتاب'],'ant','L3')]
REL_LAB = [fz('هم~معنا'), 'متناقض', 'نامرتبط']
def g_rel(level):
    def gen(rng):
        frames = [f for f in REL_FR if f[3] == level]
        adjs = [a for a in REL_ADJ if a[4] == level]
        names = L.NAMES_SG
        for it in range(4000):
            r = rng.random()
            if frames and r < 0.4:
                fr, a, b, lv = rng.choice(frames); S = rng.choice(names); tm = rng.choice(L.TIME_PAST)
                x, y = (a, b) if rng.random() < 0.5 else (b, a)
                s1, s2, lab, ex = fr.format(S=S, tm=tm, w=x), fr.format(S=S, tm=tm, w=y), REL_LAB[0], 'دو جمله فقط در واژه‌های هم‌معنای «' + a + '» و «' + b + '» فرق دارند.'
            elif adjs and r < 0.8:
                a, b, nouns, kind, lv = rng.choice(adjs); n = rng.choice(nouns); d = rng.choice(['این', 'آن']); pre = rng.choice(['', 'امروز ', 'به نظر من ', 'واقعاً '])
                s1 = pre + d + ' ' + n + ' ' + a + ' است.'; s2 = pre + d + ' ' + n + ' ' + b + ' است.'
                if rng.random() < 0.5: s1, s2 = s2, s1
                lab = REL_LAB[0] if kind == 'syn' else REL_LAB[1]
                ex = 'دو واژهٔ «' + a + '» و «' + b + '» ' + ('هم‌معنا' if kind == 'syn' else 'متضاد') + ' هستند و بقیهٔ جمله یکسان است.'
            else:
                v1, v2 = rng.sample(L.VERBS, 2); S1, S2 = rng.sample(names, 2)
                a1 = rng.choice(v1.args); a2 = rng.choice(v2.args)
                if a1 == a2: continue
                s1 = L.sentence(S1, v1, a1, L.past(v1, 2), rng.choice(L.TIME_PAST)); s2 = L.sentence(S2, v2, a2, L.past(v2, 2), rng.choice(L.TIME_PAST))
                lab = REL_LAB[2]; ex = 'دو جمله دربارهٔ افراد و کارهای متفاوتی هستند و رابطهٔ معنایی ندارند.'
            yield rec(rng, level, 'sentence_relation', 'sentence_relation', 'رابطهٔ معنایی دو جمله را مشخص کنید.', 'جملهٔ اول: ' + s1 + '\nجملهٔ دوم: ' + s2, lab, ex, REL_LAB), s1[:12] + s2[-8:]
    return gen

POLY2 = [('سیر',[('خوراکی','سیر را برای غذا خرد کرد.'),('پر بودن شکم','بعد از ناهار کاملاً سیر شدم.')],'L3'),
 ('پا',[('اندام بدن','پایم درد می~کند.'),('دامنه','پای کوه چادر زدیم.')],'L3'),
 ('دل',[('شکم','دلم درد می~کند.'),('احساس','دلم برایت تنگ شده است.')],'L3'),
 ('گرم',[('دمای بالا','چای هنوز گرم است.'),('صمیمی','او آدم گرم و مهربانی است.')],'L3'),
 ('سبک',[('وزن کم','این کیف خیلی سبک است.'),('شیوه','سبک شعری او با دیگران فرق دارد.')],'L3'),
 ('برگ',[('برگ گیاه','باد برگ درخت را انداخت.'),('کاغذ','برگ امتحان را تحویل داد.')],'L3'),
 ('پایه',[('تکیه~گاه','پایهٔ میز شکسته است.'),('مقطع تحصیلی','او در پایهٔ سوم درس می~خواند.')],'L3'),
 ('ریشه',[('بخش زیرزمینی گیاه','ریشهٔ درخت در خاک فرو رفته است.'),('اصل واژه','ریشهٔ این واژه عربی است.'),('عمل ریاضی','ریشهٔ دوم عدد ۹ برابر ۳ است.')],'L4'),
 ('سطح',[('رویه','سطح میز را پاک کرد.'),('میزان','سطح دانش او بالا است.')],'L4'),
 ('مغز',[('اندام سر','مغز انسان در جمجمه قرار دارد.'),('درون میوه','مغز گردو را از پوست جدا کرد.')],'L4'),
 ('زبان',[('عضو دهان','زبانم از چای داغ سوخت.'),('نظام ارتباطی','فارسی زبان مادری او است.')],'L4'),
 ('شاخه',[('بخشی از درخت','شاخهٔ درخت شکست.'),('زیرمجموعهٔ علم','ریاضی شاخه~ای از علوم پایه است.')],'L4'),
 ('قلب',[('اندام درونی','قلبم تند می~تپد.'),('مرکز','او در قلب شهر زندگی می~کند.')],'L4')]
POLY_ALL = [(w, [(fz(l), fz(s)) for l, s in ss], lv) for w, ss, lv in POLY2] + [(w, [(l, s) for l, s in ss], 'L2') for w, ss in L.POLYSEMY.items()]
def g_poly(level):
    def gen(rng):
        items = []
        for w, ss, lv in POLY_ALL:
            if lv == level:
                labs = [s[0] for s in ss]
                for lab, sent in ss: items.append((w, lab, sent, labs))
        alllabs = sorted({s[0] for w, ss, lv in POLY_ALL for s in ss})
        for rep in range(15):
            rng.shuffle(items)
            for w, lab, sent, labs in items:
                own = set(t for l in labs for t in l.split())
                pool = [x for x in alllabs if x not in labs and not (set(x.split()) & own)]
                if len(pool) < 3: continue
                dist = ([x for x in labs if x != lab] + rng.sample(pool, 3))[:3]
                yield mc(rng, level, 'polysemy', 'word_in_context', 'واژهٔ «' + w + '» در جملهٔ زیر چه معنایی دارد؟', sent, lab, dist, 'در این جمله «' + w + '» به معنای «' + lab + '» است.'), w + lab
    return gen

def level_gens(level):
    g = [g_syn(level), g_ant(level), g_analogy_cat(level), g_analogy_pairs(level, 'ant'), g_analogy_pairs(level, 'syn')]
    if level in ('L0', 'L1'): g.append(g_plaus(level))
    if level in ('L1', 'L2'): g.append(g_entail(level))
    if level in ('L2', 'L3'): g.append(g_rel(level))
    if level in ('L2', 'L3', 'L4'): g.append(g_poly(level))
    if level == 'L2': g.append(g_work(level))
    return g
QUOTAS = {'L0': 12000, 'L1': 22000, 'L2': 26000, 'L3': 26000, 'L4': 14000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('sem-' + str(seed) + '-' + level)
    its = [g(rng) for g in level_gens(level)]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, grp = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, grp)
    return w.accepted[level]
