"""Phase 4 check (29 Nov 2026): rebuild the test's 92 papers left out for an exposure (PLAN.md "Papers"): reviewed
papers with a PMID, done at the freeze tag, not on the other exclusion lists, and in human_review/exposed.tsv; then
class each by who opened what and when (reader or verifier before the rule of 2026-10-12 14:37, or otherwise).
Reads lists and logs only, never a paper."""
import csv, json, subprocess, io
from collections import Counter, defaultdict
ROOT = '<the CatLog folder>/'
KIT = '<the kit folder>/'
TAG = 'paper-catalog-freeze-20261116'
def git_show(path):
    return subprocess.run(['git', '-C', ROOT, 'show', f'{TAG}:{path}'], capture_output=True, text=True, check=True).stdout
def read_list(path, col='pmid'):
    t = open(path).read()
    if '\t' not in t.split('\n')[0]:
        return {x.strip() for x in t.split() if x.strip()}
    return {r[col].strip() for r in csv.DictReader(io.StringIO(t), delimiter='\t') if r.get(col)}
ev = ROOT + 'paper/evidence/'
ex = set(git_show('sources/holdout_locked.txt').split())
ex |= read_list(ev + 'h2h_20261101/data/papers_ee384.tsv') | read_list(ev + 'h2h_20261101/data/papers_gold156.tsv')
ex |= read_list(KIT + 'code/paper/planning/w1_kill_test/dev_165.tsv') | read_list(KIT + 'code/paper/planning/w1_kill_test/holdout_374.tsv') | read_list(KIT + 'code/tools/w1/people_100.tsv')
ex |= read_list(ev + 'random_papers_20261104/papers.tsv') | read_list(ev + 'random_papers_20261104/papers_more.tsv')
ex |= read_list(ev + 'hard_cases_20261102/papers.tsv')
ex |= {'9355750', '10764809', '18823127', '15659395', '28286729'}
status = {}
for r in csv.DictReader(io.StringIO(git_show('papers.tsv')), delimiter='\t'):
    status[r['pmid']] = r['status']
rev = set()
for line in open(ROOT + 'human_review/decisions.jsonl'):
    p = str(json.loads(line).get('pmid') or '').strip()
    if p:
        rev.add(p)
done = {p for p in rev if status.get(p) == 'done'}
print('reviewed', len(rev), 'done at the tag', len(done))
cand = done - ex
print('after the other exclusions', len(cand))
RULE = '2026-10-12 14:37'
kind = defaultdict(set)
for r in csv.DictReader(open(ROOT + 'human_review/exposed.tsv'), delimiter='\t'):
    a = r['agent'].lower()
    rv = a.startswith('read') or a.startswith('verify')
    kind[r['pmid']].add(('reader/verifier' if rv else 'other agent: ' + r['agent']) + (' before' if r['time'] < RULE else ' after') + ' ' + r['file'])
exp = {p for p in cand if p in kind}
print('exposed among them', len(exp), '; left', len(cand - exp))
c = Counter()
for p in sorted(exp):
    a = any(k.startswith('reader/verifier') and ' before ' in k for k in kind[p])
    c[a] += 1
    if not a:
        print('not a reader/verifier exposure before the rule:', p, sorted(kind[p]))
print('reader or verifier before the rule:', c[True], 'other:', c[False])
files = Counter(k.split(' ', 2)[-1] if False else k.rsplit(' ', 1)[-1] for p in exp for k in kind[p])
print('files opened', files)
# timing of every line of the 92
lines92 = [r for r in csv.DictReader(open(ROOT + 'human_review/exposed.tsv'), delimiter='\t') if r['pmid'] in exp]
after = [r for r in lines92 if r['time'] >= RULE]
print('lines of the 92:', len(lines92), 'after the rule:', len(after), 'in papers', sorted({r['pmid'] for r in after}))
print('earliest', min(r['time'] for r in lines92), 'latest', max(r['time'] for r in lines92))
byfile = defaultdict(set)
for r in lines92:
    byfile[r['file']].add(r['pmid'])
print('papers per file:', {f: len(ps) for f, ps in sorted(byfile.items(), key=lambda x: -len(x[1]))})
print('lines after the rule:', [(r['pmid'], r['agent'], r['file'], r['time']) for r in after])
