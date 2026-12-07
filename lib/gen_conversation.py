
import random, zlib
import plds_lex as L
ZW = L.ZW
fa = L.to_fa_digits
def fz(s): return s.replace('~', ZW)
def rec(rng, level, sub, task, instr, inp, out, expl, opts):
    o = list(dict.fromkeys(opts))
    assert out in o and len(o) >= 2
    rng.shuffle(o)
    return {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl,
            'tags': ['conversation', level.lower(), sub], 'options': o, 'answer_index': o.index(out)}
def grp(text): return str(zlib.crc32(text.encode('utf8')))
def fmt(turns): return '\n'.join(('الف: ' if s == 'الف' else 'ب: ') + t for s, t in turns)
def near(rng, x, k=3):
    c = sorted({x + d for d in (-3, -2, -1, 1, 2, 3, 5) if x + d >= 1 and x + d != x})
    return rng.sample(c, k)

NAMES = L.NAMES_SG
PLACES = L.PLACES
ITEMS = ['کتاب','دفتر','مداد','کیف','سیب','پرتقال','بلیت','گل','چتر','کلاه','شال','دستکش','ساعت','عینک','لیوان','بشقاب','قاشق','چراغ','کفش','جوراب']
FOODS = [fz(x) for x in ['چلوکباب','قورمه~سبزی','پیتزا','کوکو','آش','دیزی','جوجه~کباب','لازانیا']]
DRINKS = ['دوغ','چای','نوشابه','آب','قهوه']
DAYS = [fz(x) for x in ['شنبه','یکشنبه','دوشنبه','سه~شنبه','چهارشنبه','پنجشنبه','جمعه']]

def sc_shop(rng):
    it = rng.choice(ITEMS); pr = rng.randint(2, 20); n = rng.randint(2, 5)
    turns = [('الف', 'ببخشید، ' + it + ' دارید؟'), ('ب', 'بله، ' + it + ' داریم.'), ('الف', 'قیمت هر کدام چقدر است؟'),
             ('ب', 'قیمت هر کدام ' + fa(str(pr)) + ' هزار تومان است.'), ('الف', 'لطفاً ' + fa(str(n)) + ' تا بدهید.'),
             ('ب', 'بفرمایید؛ ' + fa(str(n)) + ' تا ' + it + ' می' + ZW + 'شود ' + fa(str(pr * n)) + ' هزار تومان.')]
    qa = [('چه چیزی خریداری شد؟', it, rng.sample([x for x in ITEMS if x != it], 3)),
          ('قیمت هر کدام چند هزار تومان بود؟', fa(str(pr)), [fa(str(x)) for x in near(rng, pr)]),
          ('چند تا خریداری شد؟', fa(str(n)), [fa(str(x)) for x in near(rng, n)]),
          ('مجموع پرداختی چند هزار تومان شد؟', fa(str(pr * n)), [fa(str(x)) for x in near(rng, pr * n)])]
    return {'turns': turns, 'echo': [1, 5], 'qa': qa}
def sc_dir(rng):
    pl = rng.choice(PLACES); side = rng.choice(['راست', 'چپ']); m = rng.choice(range(5, 35, 5))
    turns = [('الف', 'ببخشید، ' + pl + ' کجاست؟'), ('ب', 'برای رفتن به ' + pl + '، مستقیم بروید و سر چهارراه به ' + side + ' بپیچید.'),
             ('الف', 'فاصله' + ZW + 'اش چقدر است؟'), ('ب', 'حدود ' + fa(str(m)) + ' دقیقه پیاده راه است.'), ('الف', 'خیلی ممنون.'), ('ب', 'خواهش می' + ZW + 'کنم، موفق باشید.')]
    other = 'چپ' if side == 'راست' else 'راست'
    qa = [('شخص دنبال کدام مکان بود؟', pl, rng.sample([x for x in PLACES if x != pl], 3)),
          ('در چهارراه باید به کدام سمت بپیچد؟', side, [other, 'مستقیم برود', 'برگردد']),
          ('چند دقیقه راه است؟', fa(str(m)), [fa(str(x)) for x in near(rng, m)])]
    return {'turns': turns, 'echo': [1], 'qa': qa}
def sc_rest(rng):
    f = rng.choice(FOODS); d = rng.choice(DRINKS); t = rng.randint(8, 60)
    turns = [('الف', 'سلام، یک ' + f + ' و یک ' + d + ' لطفاً.'), ('ب', 'حتماً؛ یک ' + f + ' و یک ' + d + '. چیز دیگری میل دارید؟'),
             ('الف', 'نه، ممنون. لطفاً حساب کنید.'), ('ب', 'بفرمایید؛ جمعاً ' + fa(str(t)) + ' هزار تومان می' + ZW + 'شود.'),
             ('الف', 'ممنون، دست شما درد نکند.'), ('ب', 'نوش جان.')]
    qa = [('مشتری چه غذایی سفارش داد؟', f, rng.sample([x for x in FOODS if x != f], 3)),
          ('مشتری چه نوشیدنی‌ای سفارش داد؟', d, rng.sample([x for x in DRINKS if x != d], 3)),
          ('جمع صورتحساب چند هزار تومان شد؟', fa(str(t)), [fa(str(x)) for x in near(rng, t)])]
    return {'turns': turns, 'echo': [1], 'qa': qa}
def sc_appt(rng):
    day = rng.choice(DAYS); h = rng.randint(8, 18); nm = rng.choice(NAMES)
    turns = [('الف', 'سلام، می' + ZW + 'خواهم برای ' + day + ' ساعت ' + fa(str(h)) + ' وقت بگیرم.'),
             ('ب', 'برای ' + day + ' ساعت ' + fa(str(h)) + ' وقت خالی داریم. لطفاً نام خود را بفرمایید.'), ('الف', 'اسم من ' + nm + ' است.'),
             ('ب', 'ممنون، ' + nm + '. وقت شما برای ' + day + ' ساعت ' + fa(str(h)) + ' ثبت شد.'), ('الف', 'متشکرم.'), ('ب', 'خواهش می' + ZW + 'کنم، منتظرتان هستیم.')]
    qa = [('وقت برای چه روزی ثبت شد؟', day, rng.sample([x for x in DAYS if x != day], 3)),
          ('وقت برای چه ساعتی ثبت شد؟', fa(str(h)), [fa(str(x)) for x in near(rng, h)]),
          ('نام شخصی که وقت گرفت چیست؟', nm, rng.sample([x for x in NAMES if x != nm], 3))]
    return {'turns': turns, 'echo': [1, 3], 'qa': qa}
SC = [sc_shop, sc_dir, sc_rest, sc_appt]
def intro(rng):
    nm = rng.choice(NAMES)
    return [('الف', 'سلام، من ' + nm + ' هستم.'), ('ب', 'سلام ' + nm + '، خوش آمدید.')]

def g_next(level, late, use_intro):
    def gen(rng):
        while True:
            sc = rng.choice(SC); d = sc(rng)
            idx = d['echo'][-1] if late else d['echo'][0]
            pre = intro(rng) if use_intro else []
            turns = pre + d['turns']; j = idx + len(pre); correct = turns[j][1]
            wrong = None
            for _ in range(10):
                d2 = sc(rng)
                if d2['turns'][idx][1] != d['turns'][idx][1]: wrong = d2['turns'][idx][1]; break
            if wrong is None: continue
            others = []
            for _ in range(2):
                s2 = rng.choice([s for s in SC if s is not sc]); d3 = s2(rng)
                others.append(d3['turns'][rng.choice([1, 3, 5])][1])
            inp = 'گفتگو:\n' + fmt(turns[:j])
            yield rec(rng, level, 'next_turn', 'next_turn_choice', 'گفتگو را بخوانید و مناسب‌ترین پاسخ نفر بعد را انتخاب کنید.', inp, correct,
                      'پاسخ درست باید با اطلاعات گفته‌شده در گفتگو (مثل کالا، مکان، روز یا ساعت) هماهنگ باشد.', [correct, wrong] + others), grp(inp)
    return gen
def g_qa(level, use_intro):
    def gen(rng):
        while True:
            d = rng.choice(SC)(rng); pre = intro(rng) if use_intro else []
            q, a, dist = rng.choice(d['qa'])
            inp = 'گفتگو:\n' + fmt(pre + d['turns']) + '\nپرسش: ' + q
            yield rec(rng, level, 'dialogue_qa', 'dialogue_qa', 'گفتگو را بخوانید و به پرسش پاسخ دهید.', inp, a, 'پاسخ صریحاً در گفتگو آمده است.', [a] + dist), grp(inp)
    return gen

INT = {
 'احوال' + ZW + 'پرسی': ['سلام {name}، حال شما چطور است؟', 'سلام، {name} جان، خوبی؟', 'وقت بخیر {name}، امیدوارم حالتان خوب باشد.'],
 'تشکر': ['{name}، خیلی ممنون از کمکت.', 'دستت درد نکند {name}، لطف کردی.', 'از شما سپاسگزارم {name}.'],
 'عذرخواهی': ['{name}، ببخشید که دیر آمدم.', 'متأسفم {name}، اشتباه از من بود.', '{name} جان، معذرت می' + ZW + 'خواهم.'],
 'خداحافظی': ['خداحافظ {name}، به امید دیدار.', '{name}، من دیگر باید بروم؛ شب بخیر.', 'فعلاً خداحافظ {name}.'],
 'دعوت': ['{name}، فردا شب به خانهٔ ما می' + ZW + 'آیی؟', '{name} جان، دوست دارم تو را به شام دعوت کنم.', 'جمعه با هم به {place} برویم؟'],
 'درخواست': ['{name}، ممکن است {item} را برایم بیاوری؟', 'ببخشید، می' + ZW + 'شود {item} خود را به من بدهید؟', 'لطفاً {item} را به من بدهید.'],
 'پرسش مسیر': ['ببخشید، {place} کجاست؟', '{name}، راه {place} از کدام طرف است؟', 'می' + ZW + 'توانید بگویید {place} کجاست؟'],
 'شکایت': ['{name}، {item} از همان روز اول خراب بود.', 'من از وضعیت {place} راضی نیستم.', 'متأسفانه خدمات {place} مناسب نبود.']}
REPLY = {
 'احوال' + ZW + 'پرسی': ['سلام، ممنونم؛ شما چطورید؟', 'سلام، خوبم. شما چه خبر؟'],
 'تشکر': ['خواهش می' + ZW + 'کنم.', 'قابلی ندارد.'],
 'عذرخواهی': ['اشکالی ندارد.', 'مهم نیست، فراموشش کنید.'],
 'خداحافظی': ['خداحافظ، موفق باشید.', 'به امید دیدار، شب بخیر.'],
 'دعوت': ['با کمال میل، می' + ZW + 'آیم.', 'ممنون از دعوتتان، حتماً می' + ZW + 'آیم.'],
 'درخواست': ['بله، حتماً.', 'چشم، الان می' + ZW + 'دهم.'],
 'پرسش مسیر': ['مستقیم بروید و سر چهارراه بپیچید.', 'از همین خیابان بروید، همان‌جاست.'],
 'شکایت': ['متأسفیم؛ مشکل را بررسی می' + ZW + 'کنیم.', 'پوزش می' + ZW + 'خواهیم، پیگیری می' + ZW + 'کنیم.']}
PRE = ['', 'خب، ', 'راستش ', 'ببینید، ']
ALL8 = list(INT.keys()); BASIC4 = ALL8[:4]
def utter(rng, label):
    t = rng.choice(INT[label])
    return rng.choice(PRE) + t.format(name=rng.choice(NAMES), place=rng.choice(PLACES), item=rng.choice(ITEMS))
def g_intent_cls(level, labels):
    def gen(rng):
        while True:
            lab = rng.choice(labels); u = utter(rng, lab)
            yield rec(rng, level, 'intent', 'intent_classification', 'هدف گوینده از جملهٔ زیر چیست؟', u, lab, 'ساختار و واژه‌های جمله نشان می‌دهد هدف گوینده «' + lab + '» است.',
                      [lab] + rng.sample([x for x in labels if x != lab], 3)), grp(u)
    return gen
def g_intent_next(level, labels):
    def gen(rng):
        while True:
            lab = rng.choice(labels); u = utter(rng, lab); r = rng.choice(REPLY[lab])
            others = [rng.choice(REPLY[x]) for x in rng.sample([x for x in labels if x != lab], 3)]
            inp = 'گفتگو:\n' + fmt([('الف', u)])
            yield rec(rng, level, 'next_turn', 'next_turn_choice', 'گفتگو را بخوانید و مناسب‌ترین پاسخ نفر بعد را انتخاب کنید.', inp, r,
                      'پاسخ مناسب باید با هدف گوینده («' + lab + '») هماهنگ باشد.', [r] + others), grp(inp)
    return gen

COLV = [v for v in L.TR if v.inf in L.COLLOQUIAL_OK]
def reg_pair(rng):
    v = rng.choice(COLV); p = rng.choice((0, 1, 3, 4)); o = rng.choice(v.args)
    if rng.random() < 0.7:
        tm = rng.choice(L.TIME_PRES); fo = L.PRON[p] + ' ' + tm + ' ' + o + ' را ' + L.pres(v, p) + '.'; co = L.PRON[p] + ' ' + tm + ' ' + o + ' رو ' + L.col_pres(v, p) + '.'
    else:
        tm = rng.choice(L.TIME_PAST); fo = L.PRON[p] + ' ' + tm + ' ' + o + ' را ' + L.past(v, p) + '.'; co = L.PRON[p] + ' ' + tm + ' ' + o + ' رو ' + L.col_past(v, p) + '.'
    return fo, co
def g_style_cls(level):
    def gen(rng):
        while True:
            fo, co = reg_pair(rng); s, lab = (fo, 'رسمی') if rng.random() < 0.5 else (co, 'محاوره' + ZW + 'ای')
            yield rec(rng, level, 'register', 'register_choice', 'سبک جملهٔ زیر رسمی است یا محاوره‌ای؟', s, lab,
                      'نشانه‌هایی مثل «را/رو» و شکل فعل سبک جمله را مشخص می‌کند.', ['رسمی', 'محاوره' + ZW + 'ای']), grp(s)
    return gen
SIMPLE_F = ['استاد دانشگاه', 'مدیر شرکت', 'مصاحبه' + ZW + 'کنندهٔ استخدام', 'یک فرد مسن غریبه', 'مسئول بانک']
SIMPLE_I = ['دوست صمیمی', 'برادر کوچک' + ZW + 'تر', 'هم' + ZW + 'کلاسی نزدیک', 'هم' + ZW + 'اتاقی', 'دوست دوران کودکی']
SUBTLE_F = ['سخنرانی رسمی در همایش', 'گزارش اداری', 'مصاحبهٔ تلویزیونی رسمی', 'نامهٔ درخواست به دانشگاه', 'جلسهٔ هیئت' + ZW + 'مدیره']
SUBTLE_I = ['گپ دوستانه در کافه', 'پیام صمیمی به خواهر', 'تماس تلفنی با دوست قدیمی', 'پیام گروهی دوستان', 'صحبت با هم' + ZW + 'تیمی' + ZW + 'ها در زمین فوتبال']
def g_role(level, RF, RI):
    def gen(rng):
        while True:
            fo, co = reg_pair(rng); formal = rng.random() < 0.5
            role = rng.choice(RF if formal else RI)
            inp = 'موقعیت: ' + role
            ans = fo if formal else co
            yield rec(rng, level, 'register', 'register_choice', 'در موقعیت زیر کدام جمله مناسب‌تر است؟', inp + '\nجمله‌ها را با هم مقایسه کنید.', ans,
                      'موقعیت «' + role + '» ' + ('رسمی' if formal else 'دوستانه') + ' است؛ پس سبک ' + ('رسمی' if formal else 'محاوره‌ای') + ' مناسب‌تر است.', [fo, co]), grp(inp + fo)
    return gen
def g_corr(level):
    def gen(rng):
        while True:
            t = rng.randrange(3)
            if t == 0:
                f1, f2 = rng.sample(FOODS, 2)
                turns = [('الف', 'سلام، یک ' + f1 + ' می' + ZW + 'خواهم.'), ('ب', 'حتماً.'), ('الف', 'ببخشید، نظرم عوض شد؛ به جای ' + f1 + ' یک ' + f2 + ' بیاورید.'), ('ب', 'بله، ' + f2 + ' می' + ZW + 'آورم.')]
                q, a, dist = 'مشتری در نهایت چه غذایی سفارش داد؟', f2, [f1] + rng.sample([x for x in FOODS if x not in (f1, f2)], 2)
            elif t == 1:
                d1, d2 = rng.sample(DAYS, 2); h = rng.randint(8, 18)
                turns = [('الف', 'سلام، می' + ZW + 'خواهم برای ' + d1 + ' ساعت ' + fa(str(h)) + ' وقت بگیرم.'), ('ب', 'بله، وقت خالی داریم.'), ('الف', 'نه، ببخشید؛ برای ' + d2 + ' بهتر است.'), ('ب', 'باشد، برای ' + d2 + ' ثبت می' + ZW + 'کنم.')]
                q, a, dist = 'وقت نهایی برای چه روزی ثبت شد؟', d2, [d1] + rng.sample([x for x in DAYS if x not in (d1, d2)], 2)
            else:
                it = rng.choice(ITEMS); n1, n2 = rng.sample(range(2, 8), 2); pr = rng.randint(2, 15)
                turns = [('الف', 'لطفاً ' + fa(str(n1)) + ' تا ' + it + ' بدهید.'), ('ب', 'بفرمایید. هر کدام ' + fa(str(pr)) + ' هزار تومان است.'),
                         ('الف', 'نه، ببخشید؛ همان ' + fa(str(n2)) + ' تا کافی است.'), ('ب', 'باشد.')]
                if rng.random() < 0.5:
                    q, a, dist = 'مشتری در نهایت چند تا ' + it + ' خواست؟', fa(str(n2)), [fa(str(n1))] + [fa(str(x)) for x in near(rng, n2, 2)]
                else:
                    tot = pr * n2
                    q, a, dist = 'در نهایت مجموع پرداختی چند هزار تومان می' + ZW + 'شود؟', fa(str(tot)), [fa(str(pr * n1))] + [fa(str(x)) for x in near(rng, tot, 2)]
            if len(set([a] + dist)) < 3: continue
            inp = 'گفتگو:\n' + fmt(turns) + '\nپرسش: ' + q
            yield rec(rng, level, 'self_correction', 'dialogue_qa', 'گفتگو را بخوانید و به پرسش پاسخ دهید.', inp, a, 'گوینده نظرش را عوض کرده است؛ پاسخ باید بر پایهٔ آخرین تصمیم او باشد.', [a] + dist), grp(inp)
    return gen

LEVEL_GENS = {
 'L0': [g_style_cls('L0'), g_intent_next('L0', BASIC4), g_intent_cls('L0', BASIC4)],
 'L1': [g_next('L1', False, False), g_intent_next('L1', ALL8), g_intent_cls('L1', ALL8)],
 'L2': [g_next('L2', True, False), g_qa('L2', False)],
 'L3': [g_role('L3', SIMPLE_F, SIMPLE_I), g_next('L3', True, True), g_qa('L3', True)],
 'L4': [g_corr('L4'), g_role('L4', SUBTLE_F, SUBTLE_I), g_qa('L4', True)]}
QUOTAS = {'L0': 8000, 'L1': 22000, 'L2': 26000, 'L3': 26000, 'L4': 18000}
def run_level(w, level, quota, seed=2026):
    rng = random.Random('conv-' + str(seed) + '-' + level)
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, g = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, g)
    return w.accepted[level]
