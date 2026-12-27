import csv, hashlib
from collections import Counter
from pathlib import Path
from qa import index, search

db = index()
assert hashlib.sha256(Path('data/rmf.pdf').read_bytes()).hexdigest() == '7576edb531d9848825814ee88e28b1795d3a84b435b4b797d3670eafdc4a89f1'
assert search(db,'What is risk tolerance?',1)[0][0] == 12
assert not search(db,'zzzzzzzzz',3)
with open('data/questions.csv') as f:
    tests = list(csv.DictReader(f))
assert Counter(q['level'] for q in tests) == dict(easy=10,hard=10,unanswerable=5)
for k in (1,3):
    with open(f'search{k}.csv',encoding='utf8') as f:
        rows = list(csv.DictReader(f))
    assert len(rows)==25
    for q,r in zip(tests,rows):
        assert q['question']==r['question']
        assert r['evidence']=='\n'.join(f'[p.{p}] {s}' for p,s in search(db,q['question'],k))
print('PDF, search and 50 saved passage sets verified')
