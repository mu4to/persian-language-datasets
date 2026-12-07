
import random, itertools, collections
import plds_lex as L
from plds_core import Writer
ZW = L.ZW
SUBJ = L.SUBJECTS
PR = L.PRON
V = L.VERBS; TR = L.TR; INTR = L.INTR
TRO = [(v, o) for v in TR for o in v.args if o != 'دوستم']
SUB_NAMES = [(s, p) for s, p in SUBJ if p == 2 and s not in PR] + [(s, 5) for s in L.NOUNS_PL]

def sh(xs, rng): xs = list(xs); rng.shuffle(xs); return xs
def rec(rng, level, sub, task, instr, inp, out, expl, opts=None, kind='positive'):
    r = {'level': level, 'subcategory': sub, 'task_type': task, 'instruction': instr, 'input': inp, 'output': out, 'explanation': expl, 'tags': ['grammar', level.lower(), sub, kind]}
    if opts is not None:
        o = list(dict.fromkeys(opts)); assert out in o and len(o) >= 2
        rng.shuffle(o); r['options'] = o; r['answer_index'] = o.index(out)
    return r
def mc(rng, level, sub, instr, inp, out, dist, expl):
    return rec(rng, level, sub, 'multiple_choice', instr, inp, out, expl, [out] + [d for d in dist if d != out])
def wrong_person(p): return (p + 3) % 6 if p in (2, 5) else (5 if p in (0, 1) else 2)
TN = ['گذشتهٔ ساده','گذشتهٔ استمراری','گذشتهٔ نقلی','حال ساده','آیندهٔ ساده','گذشتهٔ بعید','حال استمراری']
TENSE_F = {'گذشتهٔ ساده': L.past, 'حال ساده': L.pres, 'گذشتهٔ استمراری': L.pastprog, 'گذشتهٔ نقلی': L.perf,
           'گذشتهٔ بعید': lambda v, p: L.partc(v) + ' ' + L.BUD[p], 'آیندهٔ ساده': L.fut,
           'حال استمراری': lambda v, p: ['دارم','داری','دارد','داریم','دارید','دارند'][p] + ' ' + L.pres(v, p)}
TENSE_T = {'گذشتهٔ ساده': L.TIME_PAST, 'حال ساده': L.TIME_PRES, 'گذشتهٔ استمراری': ['هر روز','پارسال','همیشه','هر صبح'],
           'گذشتهٔ نقلی': ['تاکنون','قبلاً'], 'گذشتهٔ بعید': ['قبلاً','پیش از آن'], 'آیندهٔ ساده': ['فردا','هفتهٔ آینده'], 'حال استمراری': ['الان']}
CAUSE = [('خسته',('زود','خوابید')),('بیمار',('به مدرسه','نرفت')),('گرسنه',('نان را','خورد')),('مریض',('در خانه','ماند')),('شاد',('با صدای بلند','خندید')),('ناراحت',('در اتاق','نشست')),('خوشحال',('در حیاط','دوید')),('آماده',('به مدرسه','رفت'))]
VB = {v.past: v for v in V}
def eff(e, p):
    pre, verb = e
    return pre + ' ' + (L.neg_past(VB['رفت'], p) if verb == 'نرفت' else L.past(VB[verb], p))
PF = [('{S} با قاشق غذا خورد.','با',['تا','بر','زیر']),('{S} کتاب را روی میز گذاشت.','روی',['با','تا','برای']),('{S} از مدرسه به خانه آمد.','از',['با','بر','روی']),('{S} برای دوستش هدیه خرید.','برای',['روی','بر','تا']),
 ('{S} در کلاس نشست.','در',['با','از','برای']),('{S} تا شب در کتابخانه ماند.','تا',['با','بر','برای']),('{S} به بازار رفت.','به',['با','بر','زیر']),('{S} کنار پنجره نشست.','کنار',['با','برای','تا']),
 ('{S} کیف را زیر صندلی گذاشت.','زیر',['با','تا','برای']),('{S} با دوستش به پارک رفت.','با',['بر','تا','زیر']),('{S} از دوستش کتاب گرفت.','از',['بر','تا','روی']),('{S} برای امتحان درس خواند.','برای',['روی','بر','زیر']),
 ('{S} زیر درخت خوابید.','زیر',['با','برای','تا']),('{S} با خودکار نوشت.','با',['تا','بر','زیر']),('{S} برای مادرش گل خرید.','برای',['روی','بر','زیر']),('{S} پشت در ایستاد.','پشت',['با','برای','تا']),
 ('{S} جلوی مدرسه ایستاد.','جلوی',['با','برای','تا']),('{S} بین دو درخت نشست.','بین',['با','برای','تا']),('{S} به دوستش نامه نوشت.','به',['بر','زیر','تا']),('{S} کنار دریا قدم زد.','کنار',['با','برای','بر'])]

# ---------------- L0 ----------------
def g0_ident(rng):
    for v in sh(INTR, rng):
        for S, p in sh(SUBJ, rng):
            verb = L.past(v, p); s = f'{S} {verb}.'
            yield mc(rng,'L0','sentence_structure','در جملهٔ زیر کدام واژه فعل است؟',s,verb,[S],f'«{verb}» فعل جمله است و کار انجام‌شده را نشان می‌دهد.'), v.inf+S
            yield mc(rng,'L0','sentence_structure','در جملهٔ زیر کدام واژه اسم است؟',s,S,[verb],f'«{S}» اسم است و انجام‌دهندهٔ کار را نشان می‌دهد.'), v.inf+S
CLS = ['اسم','فعل','صفت','حرف اضافه','ضمیر']
def clsq(rng, s, w, c, ex):
    d = [x for x in CLS if x != c]; rng.shuffle(d)
    return mc(rng,'L0','noun_phrase','واژهٔ «'+w+'» در جملهٔ زیر کدام نوع واژه است؟',s,c,d[:3],ex)
def g0_class_pp(rng):
    PP = [(c.split(' ')[0], c.split(' ')[1], v) for v in INTR for c in v.args if len(c.split(' ')) == 2 and c.split(' ')[0] in ('به','در','از','روی','تا')]
    items = [(S, p, pr, nn, v) for S, p in SUBJ for pr, nn, v in PP]; rng.shuffle(items)
    for S, p, pr, nn, v in items:
        s = f'{S} {pr} {nn} {L.past(v, p)}.'
        for w, c in ((S,'اسم'),(pr,'حرف اضافه'),(nn,'اسم'),(L.past(v,p),'فعل')):
            ex = {'اسم':f'«{w}» اسم است.','حرف اضافه':f'«{w}» حرف اضافه است و اسم بعد از خود را به فعل مربوط می‌کند.','فعل':f'«{w}» فعل است.'}[c]
            yield clsq(rng, s, w, c, ex), v.inf+pr+nn
def g0_cop(rng):
    for i, pr in enumerate(PR):
        for pf in sh(L.PROFESSIONS, rng):
            s = f'{pr} {pf} {L.COP[i]}.'
            yield rec(rng,'L0','sentence_structure','fill_in_blank','فعل ربطی مناسب را در جای خالی بگذارید.',f'{pr} {pf} ____.',L.COP[i],f'فعل ربطی «{L.COP[i]}» با «{pr}» مطابقت دارد.'), pf
            yield mc(rng,'L0','subject_verb_agreement','فعل ربطی مناسب جمله را انتخاب کنید.',f'{pr} {pf} ____.',L.COP[i],L.COP,f'برای «{pr}» شکل «{L.COP[i]}» درست است.'), pf
            yield rec(rng,'L0','sentence_structure','guided_production','جملهٔ اسنادی ساده بسازید.',f'ساخت هدف: جملهٔ اسنادی. واژه‌ها: {pr}، {pf}',s,f'نهاد «{pr}»، مسند «{pf}» و فعل ربطی «{L.COP[i]}» است.'), pf
            for w, c in ((pr,'ضمیر'),(pf,'اسم'),(L.COP[i],'فعل')):
                yield clsq(rng, s, w, c, f'«{w}» از نوع «{c}» است.'), pf+w
        for aj in L.ADJECTIVES:
            yield rec(rng,'L0','sentence_structure','fill_in_blank','فعل ربطی مناسب را در جای خالی بگذارید.',f'{pr} {aj} ____.',L.COP[i],f'فعل ربطی «{L.COP[i]}» با «{pr}» مطابقت دارد.'), aj
            yield clsq(rng, f'{pr} {aj} {L.COP[i]}.', aj, 'صفت', f'«{aj}» صفت است و حالت «{pr}» را بیان می‌کند.'), aj+pr
def g0_subj_id(rng):
    for S, p in sh(SUB_NAMES, rng):
        for aj in L.ADJECTIVES:
            c = 'است' if p == 2 else 'هستند'
            yield mc(rng,'L0','sentence_structure','در جملهٔ زیر نهاد کدام است؟',f'{S} {aj} {c}.',S,[aj,c],f'«{S}» دربارهٔ آن خبر داده می‌شود و نهاد است.'), aj+S
def g0_plural(rng):
    for x in sh(L.OBJECTS + L.PLACES + L.FOODS, rng):
        pl = L.plural_ha(x)
        yield mc(rng,'L0','noun_phrase','شکل جمع واژهٔ «'+x+'» کدام است؟',x,pl,[x,x+'ان',x+'ی'],'اسم‌های غیرانسان معمولاً با «ها» جمع بسته می‌شوند.'), x
        yield rec(rng,'L0','noun_phrase','transformation','واژه را جمع ببندید.',x,pl,'جمع اسم غیرانسان با «ها» ساخته می‌شود.'), x+'t'
        yield rec(rng,'L0','noun_phrase','transformation','واژهٔ جمع را مفرد کنید.',pl,x,'برای مفرد کردن، نشانهٔ جمع «ها» حذف می‌شود.'), x+'s'
def g0_number(rng):
    for v in INTR:
        for S, p in SUBJ:
            if S == 'شما': continue
            num = 'جمع' if p in (3, 5) or S in L.NOUNS_PL else 'مفرد'
            yield rec(rng,'L0','subject_verb_agreement','category_classification','فاعل این جمله مفرد است یا جمع؟',f'{S} {L.past(v,p)}.',num,f'شناسهٔ فعل «{L.past(v,p)}» نشان می‌دهد فاعل {num} است.',['مفرد','جمع']), v.inf+S

# ---------------- L1 ----------------
def g1_conj(rng):
    items = [(v, ai, a, S, p) for v in V for ai, a in enumerate(v.args) for S, p in SUBJ]; rng.shuffle(items)
    for v, ai, a, S, p in items:
        for tn, fn, tm in (('گذشتهٔ ساده', L.past, L.TIME_PAST[ai%5]), ('حال ساده', L.pres, L.TIME_PRES[ai%4])):
            verb = fn(v, p)
            blank = L.sentence(S, v, a, '____', tm)[:-1] + f' ({v.inf}، {tn}).'
            yield rec(rng,'L1','verb_tense_aspect','fill_in_blank',f'فعل داخل پرانتز را در زمان {tn} با فاعل جمله صرف کنید.',blank,verb,f'فاعل «{S}» شخص و شمار فعل را تعیین می‌کند و فعل در {tn} به شکل «{verb}» درمی‌آید.'), v.inf+a
def g1_form_tense_err(rng):
    items = [(v, a, S, p) for v in V for a in v.args[:3] for S, p in SUBJ]; rng.shuffle(items)
    for v, a, S, p in items:
        for tn, fn, tm in (('گذشتهٔ ساده', L.past, 'دیروز'), ('حال ساده', L.pres, 'هر روز')):
            verb = fn(v, p); full = L.sentence(S, v, a, verb, tm); grp = v.inf+a
            others = [fn(v, q) for q in range(6) if q != p and fn(v, q) != verb]
            yield mc(rng,'L1','subject_verb_agreement','شکل درست فعل را برای جملهٔ زیر انتخاب کنید.',L.sentence(S,v,a,'____',tm),verb,rng.sample(others,3),f'فاعل «{S}» است و فعل باید با آن مطابقت کند؛ «{verb}» درست است.'), grp
            yield mc(rng,'L1','verb_tense_aspect','زمان فعل «'+verb+'» در جملهٔ زیر کدام است؟',full,tn,rng.sample([x for x in TN if x!=tn],3),f'«{verb}» در {tn} است.'), grp
            wrong = fn(v, wrong_person(p))
            if wrong != verb:
                yield rec(rng,'L1','subject_verb_agreement','error_explanation','خطای مطابقت فاعل و فعل را اصلاح کنید و دلیل را بنویسید.',L.sentence(S,v,a,wrong,tm),full,f'فاعل «{S}» است؛ فعل باید «{verb}» باشد، نه «{wrong}».',kind='negative'), grp
def g1_prep(rng):
    for S, p in sh(SUBJ, rng):
        for st, c, d in PF:
            full = st.format(S=S)
            if f' {c} ' in full:
                yield mc(rng,'L1','prepositions','حرف اضافهٔ مناسب را برای جای خالی انتخاب کنید.',full.replace(f' {c} ',' ____ ',1),c,d,f'«{c}» با معنای جمله و فعل آن سازگار است.'), c+S
def g1_np(rng):
    for n in ['دو','سه','چهار','پنج','شش','هفت','هشت']:
        for x in sh(L.OBJECTS + L.PLACES + L.FOODS, rng):
            for aj in ['جدید','قدیمی','بزرگ','کوچک','زیبا','سنگین','مفید','ارزان']:
                yield mc(rng,'L1','noun_phrase','هستهٔ گروه اسمی «'+f'{n} {x} {aj}'+'» در جملهٔ زیر کدام است؟',f'{n} {x} {aj} خریدم.',x,[n,aj,'خریدم'],f'«{x}» هسته است؛ «{n}» شمارنده و «{aj}» صفت آن است.'), x+aj
def g1_rule(rng):
    for v in V:
        for p in range(6):
            yield rec(rng,'L1','subject_verb_agreement','rule_identification','قاعدهٔ مطابقت فعل با فاعل را در جملهٔ زیر مشخص کنید.',f'{PR[p]} {L.past(v,p)}.','فعل در شخص و شمار با فاعل مطابقت دارد.',f'فاعل «{PR[p]}» و شناسهٔ فعل «{L.EP[p] or "بدون شناسه"}» هم‌خوان‌اند.'), v.inf+str(p)

# ---------------- L2 ----------------
def g2_tense(rng):
    items = [(v, ai, a, S, p) for v in V for ai, a in enumerate(v.args) for S, p in SUBJ]; rng.shuffle(items)
    for v, ai, a, S, p in items:
        for tn in ('گذشتهٔ استمراری','گذشتهٔ نقلی','گذشتهٔ بعید','حال استمراری','آیندهٔ ساده'):
            verb = TENSE_F[tn](v, p); tm = TENSE_T[tn][ai % len(TENSE_T[tn])]
            blank = L.sentence(S, v, a, '____', tm)[:-1] + f' ({v.inf}، {tn}).'
            yield rec(rng,'L2','verb_tense_aspect','fill_in_blank',f'فعل داخل پرانتز را در زمان {tn} صرف کنید.',blank,verb,f'در {tn} فعل با فاعل «{S}» مطابقت می‌یابد و به شکل «{verb}» درمی‌آید.'), v.inf+a
            if ai < 3:
                yield mc(rng,'L2','verb_tense_aspect','زمان فعل «'+verb+'» در جملهٔ زیر کدام است؟',L.sentence(S,v,a,verb,tm),tn,rng.sample([x for x in TN if x!=tn],3),f'«{verb}» ساختار {tn} دارد.'), v.inf+a+'n'
def g2_because(rng):
    for S, p in sh(SUBJ, rng):
        for adj, e in CAUSE:
            both = f'چون {S} {adj} {L.BUD[p]}، {eff(e,p)}.'; g = adj+S
            yield rec(rng,'L2','compound_sentence','transformation','دو جمله را با «چون» به یک جملهٔ مرکب تبدیل کنید.',f'{S} {adj} {L.BUD[p]}. {S} {eff(e,p)}.',both,f'بند «چون {S} {adj} {L.BUD[p]}» علت را بیان می‌کند و بند دوم نتیجه است.'), g
            yield rec(rng,'L2','compound_sentence','sentence_analysis','بند وابسته را در جملهٔ زیر مشخص کنید.',both,f'چون {S} {adj} {L.BUD[p]}','«چون» بند علت را وابسته می‌کند؛ بند دوم پایه است.'), g+'a'
            yield mc(rng,'L2','compound_sentence','پیوند مناسب برای بیان علت را در جملهٔ زیر انتخاب کنید.',f'____ {S} {adj} {L.BUD[p]}، {eff(e,p)}.','چون',['اگر','تا','هرچند'],'رابطهٔ میان دو بند علت و نتیجه است و «چون» آن را نشان می‌دهد.'), g+'m'
def g2_rel(rng):
    PRD = ['جالب','مهم','عالی']
    items = [(v, o, S, p) for v, o in TRO for S, p in SUBJ]; rng.shuffle(items)
    for v, o, S, p in items:
        pr = PRD[(len(o)+p) % 3]; head = L.indef(o); cl = f'که {S} {L.past(v,p)}'; s = f'{head} {cl} {pr} بود.'; g = o+v.inf
        yield rec(rng,'L2','compound_sentence','sentence_analysis','بند موصولی را در جملهٔ زیر مشخص کنید.',s,cl,f'بند «{cl}» هستهٔ «{head}» را توصیف می‌کند.'), g
        if p in (2, 5):
            yield mc(rng,'L2','compound_sentence','هستهٔ بند موصولی در جملهٔ زیر کدام است؟',s,head,[S,pr,L.past(v,p)],f'«{head}» همان واژه‌ای است که بند «{cl}» دربارهٔ آن توضیح می‌دهد.'), g+'h'
            yield mc(rng,'L2','sentence_structure',f'نقش دستوری «{head} {cl}» در جملهٔ زیر کدام است؟',s,'نهاد',['مفعول','متمم','قید'],f'«{head} {cl}» دربارهٔ آن خبر داده می‌شود و نهاد است.'), g+'r'
        if rng.random() < 0.3:
            yield rec(rng,'L2','compound_sentence','guided_production','جمله‌ای با ساخت «بند موصولی» بسازید.',f'ساخت هدف: بند موصولی. عنصر کلیدی: {cl}',f'{head} {cl} جالب بود.',f'جمله بند موصولی «{cl}» را دارد که هستهٔ «{head}» را توصیف می‌کند.'), g+'p'
def g2_rule(rng):
    for v in V:
        for p in range(6):
            yield rec(rng,'L2','verb_tense_aspect','rule_identification','ساختار زمان فعل را مشخص کنید.',L.perf(v,p),'گذشتهٔ نقلی = صفت مفعولی + شناسهٔ «بودن» (ام، ای، است، ایم، اید، اند).',f'«{L.perf(v,p)}» از «{L.partc(v)}» و شکل کوتاه «بودن» ساخته شده است.'), v.inf+str(p)

# ---------------- L3 ----------------
def g3_passive_front(rng):
    items = [(v, o, S, p) for v, o in TRO for S, p in SUBJ]; rng.shuffle(items)
    for v, o, S, p in items:
        tm = L.TIME_PAST[len(o) % 5]; g = o+v.inf
        act = f'{S} {tm} {o} را {L.past(v,p)}.'; pas = f'{o} {tm} توسط {S} {L.partc(v)} شد.'
        yield rec(rng,'L3','passive_voice','transformation','جملهٔ معلوم را به مجهول تبدیل کنید.',act,pas,f'مفعول «{o}» نهاد می‌شود، فاعل با «توسط» می‌آید و فعل «صفت مفعولی + شد» است.'), g
        yield rec(rng,'L3','passive_voice','transformation','جملهٔ مجهول را به معلوم تبدیل کنید.',pas,act,f'عامل «{S}» دوباره نهاد می‌شود و «{o}» مفعول با «را» است.'), g+'b'
        th = L.TIME_PRES[len(o) % 4]
        yield rec(rng,'L3','passive_voice','transformation','جملهٔ معلوم زمان حال را به مجهول تبدیل کنید.',f'{S} {th} {o} را {L.pres(v,p)}.',f'{o} {th} توسط {S} {L.partc(v)} می{ZW}شود.','در مجهول حال، صفت مفعولی با «می‌شود» می‌آید.'), g+'p'
        fr = f'{o} را {S} {tm} {L.past(v,p)}.'
        yield rec(rng,'L3','information_structure','transformation','مفعول را برای تأکید به آغاز جمله ببرید.',act,fr,f'جابه‌جایی «{o} را» به آغاز جمله ساختی نشان‌دار است و آن را برجسته می‌کند.'), g+'f'
        if p in (2, 5):
            yield mc(rng,'L3','passive_voice','کدام جمله مجهول است؟',f'فعل: {v.inf}؛ مفعول: {o}؛ فاعل: {S}',pas,[f'{S} دیروز {o} را {L.past(v,p)}.',f'{S} {o} را {L.pres(v,p)}.',f'{S} دیروز {o} را {L.perf(v,p)}.'],'در مجهول مفعول نهاد می‌شود و فعل با «شد» ساخته می‌شود.'), g+'m'
            yield mc(rng,'L3','information_structure','در جملهٔ زیر تأکید بر کدام جزء است؟',fr,o,[S,tm,L.past(v,p)],'مفعول به آغاز جمله آمده و ساخت نشان‌دار آن را برجسته می‌کند.'), g+'fm'
            yield rec(rng,'L3','information_structure','transformation','قید زمان را به آغاز جمله ببرید.',act,f'{tm} {S} {o} را {L.past(v,p)}.',f'قید «{tm}» در آغاز جمله جلوه می‌گیرد.'), g+'fa'
def g3_mood(rng):
    items = [(v, ai, a, S, p) for v in V for ai, a in enumerate(v.args) for S, p in SUBJ]; rng.shuffle(items)
    for v, ai, a, S, p in items:
        ph = f'{a} را' if v.tr else a; g = v.inf+a
        yield rec(rng,'L3','verb_tense_aspect','fill_in_blank','فعل داخل پرانتز را به وجه التزامی صرف کنید.',f'{S} می{ZW}خواه{L.EN[p]} {ph} ____ ({v.inf}، وجه التزامی).',L.subj(v,p),f'پس از «می‌خواه{L.EN[p]}» فعل التزامی می‌آید و با «{S}» مطابقت دارد.'), g
        if ai < 3:
            yield mc(rng,'L3','verb_tense_aspect','وجه فعل «'+L.subj(v,p)+'» در جملهٔ زیر کدام است؟',f'{S} می{ZW}خواه{L.EN[p]} {ph} {L.subj(v,p)}.','التزامی',['اخباری','امری','شرطی'],'فعل پس از «می‌خواهم»‌گونه ساخت‌ها التزامی است.'), g+'m'
        if p in (2, 5) and S not in PR:
            yield rec(rng,'L3','compound_sentence','fill_in_blank','فعل داخل پرانتز را در بند شرطی صرف کنید.',f'اگر {S} {ph} ____ ({v.inf})، من خوشحال می{ZW}شوم.',L.subj(v,p),f'در بند شرط واقعی پس از «اگر» فعل التزامی می‌آید و با «{S}» مطابقت دارد.'), g+'c'
        for pl in (False, True):
            def imp(vv, plural):
                s = vv.subj[:-1] if vv.subj == 'بیای' else vv.subj
                return (s + ('یید' if s == 'بیا' else 'ید')) if plural else s
            def nimp(vv, plural):
                s = 'نیا' if vv.subj == 'بیای' else 'ن' + vv.pres
                return (s + ('یید' if s == 'نیا' else 'ید')) if plural else s
            who, pp = ('شما', 4) if pl else ('تو', 1)
            yield rec(rng,'L3','verb_tense_aspect','transformation','جملهٔ خبری را به جملهٔ امر تبدیل کنید.',f'{who} {ph} {L.pres(v,pp)}.',f'{ph} {imp(v,pl)}.',f'در امر، نهاد حذف می‌شود و فعل به شکل «{imp(v,pl)}» می‌آید.'), g+'i'+str(pl)
            yield rec(rng,'L3','verb_tense_aspect','transformation','جملهٔ امر مثبت را به امر منفی تبدیل کنید.',f'{ph} {imp(v,pl)}.',f'{ph} {nimp(v,pl)}.',f'امر منفی با پیشوند «ن» ساخته می‌شود: «{nimp(v,pl)}».'), g+'n'+str(pl)
def g3_clause_order(rng):
    for S, p in sh(SUBJ, rng):
        for adj, e in CAUSE:
            first = f'{S} {eff(e,p)}، چون {adj} {L.BUD[p]}.'; second = f'چون {S} {adj} {L.BUD[p]}، {eff(e,p)}.'
            yield rec(rng,'L3','compound_sentence','transformation','جای بند وابسته را عوض کنید و آن را به آغاز جمله ببرید.',first,second,'بند وابستهٔ علت می‌تواند پیش از بند پایه بیاید؛ نهاد در بند وابسته ذکر می‌شود.'), adj+S
            yield rec(rng,'L3','compound_sentence','transformation','بند وابستهٔ آغازین را به پایان جمله ببرید.',second,first,'بند وابسته پس از بند پایه آمده و نهاد در بند پایه ذکر شده است.'), adj+S+'b'

# ---------------- L4 ----------------
def g4_agree_roles(rng):
    PREDS = [('گم شد','گم شدند','گم شدن'),('به'+ZW+'دست دوستم رسید','به'+ZW+'دست دوستم رسیدند','رسیدن به‌دست دوستم'),('روی میز ماند','روی میز ماندند','ماندن روی میز')]
    PRD = ['جالب','مهم','عالی']
    items = [(v, o, S, p) for v, o in TRO for S, p in SUBJ]; rng.shuffle(items)
    for v, o, S, p in items:
        cl = f'که {S} دیروز {L.past(v,p)}'; g = o+v.inf
        ps, pp_, base = PREDS[(len(o)+p) % 3]
        for head, good, bad, num in ((L.indef(o), ps, pp_, 'مفرد'), (L.plural_ha(o)+'یی', pp_, ps, 'جمع')):
            ok, wr = f'{head} {cl}، {good}.', f'{head} {cl}، {bad}.'
            yield rec(rng,'L4','subject_verb_agreement','error_explanation','خطای دستوری جمله را اصلاح کنید و دلیل را توضیح دهید.',wr,ok,f'هستهٔ «{head}» {num} است؛ فعل جملهٔ پایه با هسته مطابقت می‌کند، نه با فاعل بند موصولی («{S}»).',kind='negative'), g+num
            if p in (2, 5): yield mc(rng,'L4','subject_verb_agreement','کدام جمله از نظر مطابقت فاعل و فعل درست است؟',f'{head} {cl}، ____ ({base})',ok,[wr],f'فعل پایه با هستهٔ {num} «{head}» مطابقت می‌کند.'), g+num+'m'
        pr = PRD[(len(o)+p) % 3]; head = L.indef(o); c2 = f'که {S} {L.past(v,p)}'; s = f'{head} {c2} {pr} بود.'
        yield rec(rng,'L4','sentence_structure','sentence_analysis','جملهٔ زیر را چندلایه تحلیل کنید: بند پایه، بند وابسته، هسته، نهاد، مسند و فعل.',s,f'بند وابسته: {c2} (موصولی)؛ هسته: {head}؛ نهاد جملهٔ پایه: {head} {c2}؛ مسند: {pr}؛ فعل ربطی: بود.',f'بند موصولی وابستهٔ «{head}» است و کل گروه اسمی نهاد جملهٔ پایه است؛ «{pr}» مسند است.'), g+'ml'
        if p in (2, 5):
            yield mc(rng,'L4','sentence_structure',f'نقش «{S}» در جملهٔ زیر کدام است؟',s,'نهاد بند موصولی',['نهاد جملهٔ پایه','مفعول','مسند'],f'«{S}» فاعل فعل «{L.past(v,p)}» در بند موصولی است.'), g+'ro'
def g4_ambig(rng):
    PAIRS = [('معلم','دانش'+ZW+'آموز'),('پزشک','پرستار'),('مهندس','نقاش'),('خبرنگار','نویسنده'),('کارمند','راننده'),('مدیر','منشی'),('وکیل','قاضی'),('استاد','دانشجو')]
    AJ = ['باهوش','مهربان','خسته','زرنگ','کوشا','آرام','پرتلاش','صبور']
    dv = VB['دید']
    items = [(S, p, a, b, aj) for S, p in SUBJ for a, b in PAIRS for aj in AJ]; rng.shuffle(items)
    for S, p, A, B, aj in items:
        s = f'{S} {A} و {B} {aj} را {L.past(dv,p)}.'; g = aj+A
        yield rec(rng,'L4','syntactic_ambiguity','sentence_analysis','ابهام نحوی جمله را تحلیل کنید و دو خوانش را بنویسید.',s,f'ابهام در حوزهٔ صفت «{aj}»: ۱) فقط «{B}» {aj} است؛ ۲) هر دو ({A} و {B}) {aj} هستند.',f'صفت «{aj}» می‌تواند فقط به «{B}» یا به هر دو اسم عطف‌شده مربوط شود.',kind='ambiguity'), g
        u1, u2 = f'{S} {A} را و {B} {aj} را {L.past(dv,p)}.', f'{S} {A} {aj} و {B} {aj} را {L.past(dv,p)}.'
        yield mc(rng,'L4','syntactic_ambiguity','کدام جمله ابهام جملهٔ زیر را برطرف می‌کند و فقط خوانش «هر دو صفت‌دار» را نشان می‌دهد؟',s,u2,[u1,s],'تکرار صفت برای هر دو اسم، خوانش «هر دو» را روشن می‌کند.',), g+'m'
        N = ['مرد','زن','کودک','پسر','دختر'][(len(aj)+p) % 5]; I = ['دوربین','تلسکوپ','دوربین دوچشمی','عینک'][(len(A)+p) % 4]
        s2 = f'{S} {N} را با {I} {L.past(dv,p)}.'
        yield rec(rng,'L4','syntactic_ambiguity','sentence_analysis','ابهام نحوی جمله را تحلیل کنید و دو خوانش را بنویسید.',s2,f'ابهام در وابستگی «با {I}»: ۱) دیدن به‌وسیلهٔ {I} انجام شده است؛ ۲) {N} همراه خود {I} داشته است.',f'گروه «با {I}» هم متمم فعل و هم وابستهٔ «{N}» می‌تواند باشد.',kind='ambiguity'), N+I+A
def g4_gap_prodrop(rng):
    names = [s for s, p in SUBJ if p == 2 and s not in PR]
    items = [(v, S1, S2, o1, o2) for v in TR for S1 in names for S2 in names if S1 != S2 for o1, o2 in itertools.permutations(v.args[:4], 2)]; rng.shuffle(items)
    for v, S1, S2, o1, o2 in items:
        vb = L.past(v, 2); inp = f'{S1} {o1} را {vb} و {S2} {o2} را.'
        yield rec(rng,'L4','ellipsis_movement','transformation','جملهٔ دارای حذف را بدون حذف بازنویسی کنید.',inp,f'{S1} {o1} را {vb} و {S2} {o2} را {vb}.',f'فعل «{vb}» در بند دوم به قرینه حذف شده است.'), v.inf+o1+o2
        yield rec(rng,'L4','ellipsis_movement','sentence_analysis','فعل حذف‌شده در بند دوم را مشخص کنید.',inp,vb,f'بند دوم فاقد فعل است و فعل «{vb}» از بند اول فهمیده می‌شود.'), v.inf+o1+o2+'q'
        a = v.args[(len(S1)+len(S2)) % len(v.args)]; p = (0, 1, 3, 4)[len(o1) % 4]; tm = L.TIME_PAST[len(o2) % 5]
        ph = f'{a} را' if v.tr else a
        yield rec(rng,'L4','ellipsis_movement','sentence_analysis','فاعل حذف‌شدهٔ جمله را مشخص کنید و نشانهٔ آن را بنویسید.',f'{tm} {ph} {L.past(v,p)}.',f'فاعل پنهان: {PR[p]}؛ نشانه: شناسهٔ «{L.EP[p]}» در «{L.past(v,p)}».','فاعل را می‌توان حذف کرد، چون شناسهٔ فعل شخص و شمار را نشان می‌دهد.'), v.inf+a+str(p)
def g4_style(rng):
    COLV = [v for v in TR if v.inf in L.COLLOQUIAL_OK]
    items = [(v, o, S, p) for v in COLV for o in v.args for S, p in SUBJ]; rng.shuffle(items)
    for v, o, S, p in items:
        for tn, ff, cf, tm in (('گذشته', L.past, L.col_past, 'دیروز'), ('حال', L.pres, L.col_pres, 'هر روز')):
            fs = f'{S} {tm} {o} را {ff(v,p)}.'; cs = f'{L.col_pron(S)} {tm} {o} رو {cf(v,p)}.'; g = v.inf+o
            yield rec(rng,'L4','grammar_vs_style','transformation','جملهٔ رسمی را به گونهٔ محاوره‌ای تبدیل کنید.',fs,cs,'در گونهٔ محاوره‌ای «را» به «رو» و شناسه‌ها به شکل گفتاری درمی‌آیند؛ این تفاوت سبک است نه خطا.'), g+tn
            yield rec(rng,'L4','grammar_vs_style','transformation','جملهٔ محاوره‌ای را به نوشتار رسمی تبدیل کنید.',cs,fs,'در نوشتار رسمی «رو» به «را» و فعل به شکل معیار برمی‌گردد.'), g+tn+'r'
            if p in (2, 5):
                yield rec(rng,'L4','grammar_vs_style','category_classification','سبک جملهٔ زیر را مشخص کنید.',cs,'محاوره‌ای','«رو» و شناسه‌های گفتاری نشانهٔ سبک محاوره‌اند و جمله دستورمند است.',['رسمی','محاوره‌ای']), g+tn+'c'
        fs = f'{S} دیروز {o} را {L.past(v,p)}.'; wr = f'{S} دیروز {o} را {L.past(v,wrong_person(p))}.'
        if wr != fs:
            yield rec(rng,'L4','grammar_vs_style','category_classification','تفاوت دو جمله خطای دستوری است یا تفاوت سبک؟',f'الف) {fs}\nب) {wr}','خطای دستوری','جملهٔ «ب» در مطابقت فاعل و فعل نادرست است؛ این تفاوت سبک نیست.',['تفاوت سبک','خطای دستوری'],kind='negative'), v.inf+o+'e'
        yield rec(rng,'L4','grammar_vs_style','category_classification','تفاوت دو جمله خطای دستوری است یا تفاوت سبک؟',f'الف) {fs}\nب) {o} را {S} دیروز {L.past(v,p)}.','تفاوت سبک','هر دو جمله درست‌اند؛ جملهٔ «ب» ساخت نشان‌دار دارد و مفعول را برجسته می‌کند.',['تفاوت سبک','خطای دستوری']), v.inf+o+'f'

LEVEL_GENS = {
 'L0': [g0_ident, g0_class_pp, g0_cop, g0_subj_id, g0_plural, g0_number],
 'L1': [g1_conj, g1_form_tense_err, g1_prep, g1_np, g1_rule],
 'L2': [g2_tense, g2_because, g2_rel, g2_rule],
 'L3': [g3_passive_front, g3_mood, g3_clause_order],
 'L4': [g4_agree_roles, g4_ambig, g4_gap_prodrop, g4_style]}
QUOTAS = {'L0': 7000, 'L1': 22000, 'L2': 20000, 'L3': 28000, 'L4': 23000}

def run_level(w, level, quota, seed=2026):
    rng = random.Random(f'{seed}-{level}')
    its = [g(rng) for g in LEVEL_GENS[level]]
    while its and w.accepted[level] < quota:
        for it in list(its):
            if w.accepted[level] >= quota: break
            try: r, grp = next(it)
            except StopIteration: its.remove(it); continue
            w.add(r, grp)
    return w.accepted[level]
