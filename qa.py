"""Offline passage search and optional CPU generation."""
import argparse, http.client, json, math, re
from collections import Counter
from pathlib import Path

def tokens(text):
    stop = 'a an the is are do does what how which when and or of in to can for from it on ai rmf'.split()
    return [w for w in re.findall('[a-z0-9]+', text.lower()) if w not in stop]

def index():
    pages = json.loads(Path('data/pages.json').read_text(encoding='utf8'))
    assert len(pages) == 48
    chunks = []
    frequency = Counter()
    for page, text in enumerate(pages, 1):
        words = text.split()
        for start in range(0, len(words), 75):
            passage = ' '.join(words[start:start+120])
            counts = Counter(tokens(passage))
            chunks.append((page, passage, counts))
            frequency.update(counts.keys())
            if start+120 >= len(words):
                break
    return chunks, frequency

def search(db, question, k):
    chunks, frequency = db
    def score(item):
        counts = item[2]
        return sum(math.log((len(chunks)+1)/(frequency[w]+1)) * min(2, counts[w])
                   for w in tokens(question)) / math.sqrt(40+counts.total())
    return [(p,s) for p,s,c in sorted(chunks,key=score,reverse=True)[:k] if score((p,s,c))>0]

def answer(question,hits):
    if not hits:
        return 'ABSTAIN'
    context = '\n'.join(f'[p.{p}] {s}' for p,s in hits)
    messages = [dict(role='system',content='Use only the excerpts. Answer briefly with [p.N] citations for each claim. If evidence is insufficient reply only ABSTAIN.'),
                dict(role='user',content=context+'\nQuestion: '+question)]
    body = json.dumps(dict(model='qwen',messages=messages,temperature=0,max_tokens=120,seed=42))
    client = http.client.HTTPConnection('127.0.0.1', 8080, timeout=180)
    try:
        client.request('POST','/v1/chat/completions',body,{'Content-Type':'application/json'})
        response = client.getresponse()
        if response.status != 200:
            raise RuntimeError(response.read())
        result = json.load(response)
    finally:
        client.close()
    return result['choices'][0]['message']['content'].strip()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('question')
    parser.add_argument('--generate',action='store_true')
    parser.add_argument('-k',type=int,choices=[1,3],default=3)
    args = parser.parse_args()
    hits = search(index(),args.question,args.k)
    print(answer(args.question,hits) if args.generate else 'SEARCH ONLY')
    for page, passage in hits:
        print(f'\n[PDF p.{page}] {passage}')
