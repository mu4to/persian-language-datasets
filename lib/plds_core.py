
import os, json, zlib, hashlib, glob, collections, datetime, shutil, time

def now_iso():
    return datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')

def load_config(root):
    with open(f'{root}/config/config.json', encoding='utf8') as f:
        return json.load(f)

LEVEL_DIFFICULTY = {'L0': 1, 'L1': 2, 'L2': 3, 'L3': 4, 'L4': 5}
REQUIRED = ['family', 'level', 'task_type', 'instruction', 'input', 'output', 'explanation']
IDENTITY_FORBIDDEN = {'error_correction', 'minimal_edit', 'rewrite_formal', 'rewrite_simplify', 'spelling_correction'}

def validate(r, cfg):
    errs = []
    for k in REQUIRED:
        v = r.get(k)
        if not isinstance(v, str) or not v.strip():
            errs.append('missing_' + k)
    if errs:
        return errs
    fam = cfg['families'].get(r['family'])
    if not fam: errs.append('bad_family')
    elif r['task_type'] not in fam['task_types']: errs.append('bad_task_type')
    if r['level'] not in cfg['levels']: errs.append('bad_level')
    if 'options' in r:
        o = r['options']
        if not isinstance(o, list) or len(o) < 2 or len(set(o)) != len(o): errs.append('bad_options')
        else:
            ai = r.get('answer_index')
            if not isinstance(ai, int) or not (0 <= ai < len(o)) or o[ai] != r['output']: errs.append('answer_mismatch')
    if r['task_type'] in IDENTITY_FORBIDDEN and r['input'].strip() == r['output'].strip():
        errs.append('identity')
    if '  ' in r['input'] or '  ' in r['output']: errs.append('double_space')
    return errs

class Writer:
    def __init__(self, root, family, per_level_target=None, clean=True, shard_size=None):
        self.root, self.family = root, family
        self.cfg = load_config(root)
        self.target = per_level_target or self.cfg['target_per_family_level']
        self.shard_size = shard_size or self.cfg['shard_size']
        self.ratio = self.cfg['split_ratio']
        self.accepted = collections.Counter()
        self.by_split = collections.Counter()
        self.by_task = collections.Counter()
        self.by_sub = collections.Counter()
        self.rejects = collections.Counter()
        self.seen = {}
        self.buf = collections.defaultdict(list)
        self.shard_no = collections.Counter()
        self.t0 = time.time()
        if clean:
            for p in glob.glob(f'{root}/data/{family}/*/*/part-*.jsonl'):
                os.remove(p)

    def full(self, level):
        return self.accepted[level] >= self.target

    def split_of(self, level, group):
        h = zlib.crc32(f'{self.family}|{level}|{group}'.encode('utf8')) % 100
        a = int(self.ratio['train'] * 100); b = a + int(self.ratio['validation'] * 100)
        return 'train' if h < a else ('validation' if h < b else 'test')

    def add(self, rec, group, source='rule_based', method='programmatic'):
        r = dict(rec); r['family'] = self.family
        level = r.get('level')
        if level in self.cfg['levels'] and self.full(level):
            self.rejects['level_full'] += 1; return False
        errs = validate(r, self.cfg)
        if errs:
            for e in errs: self.rejects[e] += 1
            return False
        key = hashlib.md5((r['instruction'] + '\x1f' + r['input'] + '\x1f' + '|'.join(sorted(r.get('options', [])))).encode('utf8')).hexdigest()[:16]
        oh = hashlib.md5(r['output'].encode('utf8')).hexdigest()[:8]
        if key in self.seen:
            self.rejects['duplicate' if self.seen[key] == oh else 'conflict'] += 1
            return False
        self.seen[key] = oh
        sp = self.split_of(level, group)
        self.accepted[level] += 1
        n = self.accepted[level]
        out = {'id': f'{self.family}.{level.lower()}.{n:06d}', 'language': 'fa', 'dataset': 'persian-language-datasets',
               'family': self.family, 'subcategory': r.get('subcategory', 'general'), 'level': level,
               'task_type': r['task_type'], 'instruction': r['instruction'], 'input': r['input'], 'output': r['output']}
        if 'options' in r: out['options'] = r['options']; out['answer_index'] = r['answer_index']
        out.update({'explanation': r['explanation'], 'difficulty': r.get('difficulty', LEVEL_DIFFICULTY[level]),
                    'tags': r.get('tags', [self.family, level.lower()]), 'group_id': f'{self.family}-{level}-{group}',
                    'source': {'source_id': source}, 'generation': {'type': 'synthetic', 'method': method, 'created_at': now_iso()},
                    'validation': {'status': 'structurally_valid', 'human_review': self.cfg['defaults']['human_review']},
                    'license': {'id': self.cfg['defaults']['license']}})
        self.by_split[(level, sp)] += 1; self.by_task[r['task_type']] += 1; self.by_sub[out['subcategory']] += 1
        self.buf[(level, sp)].append(json.dumps(out, ensure_ascii=False))
        if len(self.buf[(level, sp)]) >= self.shard_size: self._flush(level, sp)
        return True

    def _flush(self, level, sp):
        lines = self.buf[(level, sp)]
        if not lines: return
        self.shard_no[(level, sp)] += 1
        d = f'{self.root}/data/{self.family}/{level}/{sp}'
        os.makedirs(d, exist_ok=True)
        with open(f'{d}/part-{self.shard_no[(level, sp)]:04d}.jsonl', 'w', encoding='utf8') as f:
            f.write('\n'.join(lines) + '\n')
        self.buf[(level, sp)] = []

    def close(self):
        for (level, sp) in list(self.buf): self._flush(level, sp)
        rep = {'family': self.family, 'target_per_level': self.target, 'total': sum(self.accepted.values()),
               'by_level': dict(self.accepted), 'by_split': {f'{l}/{s}': c for (l, s), c in self.by_split.items()},
               'by_task': dict(self.by_task), 'by_subcategory': dict(self.by_sub), 'rejects': dict(self.rejects),
               'seconds': round(time.time() - self.t0, 1), 'created_at': now_iso()}
        os.makedirs(f'{self.root}/reports', exist_ok=True)
        with open(f'{self.root}/reports/{self.family}_report.json', 'w', encoding='utf8') as f:
            json.dump(rep, f, ensure_ascii=False, indent=2)
        return rep

def read_family(root, family, level=None, split=None):
    pat = f'{root}/data/{family}/{level or "*"}/{split or "*"}/part-*.jsonl'
    for p in sorted(glob.glob(pat)):
        with open(p, encoding='utf8') as f:
            for line in f:
                yield json.loads(line)

SYSTEM_PROMPT = 'تو دستیار زبان فارسی هستی. پاسخ را دقیق بده و دلیل را کوتاه توضیح بده.'
def to_chat(r):
    u = r['instruction'] + '\n\n' + r['input']
    if r.get('options'): u += '\n\nگزینه‌ها:\n' + '\n'.join(f'{i+1}. {o}' for i, o in enumerate(r['options']))
    a = f"پاسخ: {r['output']}" + (f"\nگزینهٔ درست: {r['answer_index']+1}" if r.get('options') else '') + f"\nتوضیح: {r['explanation']}"
    return [{'role': 'system', 'content': SYSTEM_PROMPT}, {'role': 'user', 'content': u}, {'role': 'assistant', 'content': a}]

def verify_family(root, family):
    cfg = load_config(root); ids = set(); keys = {}; grp = collections.defaultdict(set); bad = collections.Counter(); n = 0
    for sp in ('train', 'validation', 'test'):
        for r in read_family(root, family, split=sp):
            n += 1
            if r['id'] in ids: bad['dup_id'] += 1
            ids.add(r['id'])
            k = (r['instruction'], r['input'], tuple(sorted(r.get('options', []))))
            if k in keys and keys[k] != r['output']: bad['conflict'] += 1
            keys[k] = r['output']
            grp[r['group_id']].add(sp)
            if validate(r, cfg): bad['invalid'] += 1
    bad['group_leak'] = sum(len(v) > 1 for v in grp.values())
    return {'records': n, 'problems': dict(bad)}
