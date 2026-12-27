import csv, statistics
for k in (1,3):
    with open(f'generation{k}.csv',encoding='utf-8-sig') as f:
        rows = list(csv.DictReader(f))
    if len(rows)!=25 or any(r[c] not in ('0','1') for r in rows for c in ('correct','hallucination')):
        raise ValueError('Complete both review fields for all 25 rows')
    print('Passages',k)
    for level in ['easy','hard','unanswerable','all']:
        group = [r for r in rows if level=='all' or r['level']==level]
        print(level,len(group), 'accuracy',statistics.mean(int(r['correct']) for r in group),
              'hallucinations',sum(int(r['hallucination']) for r in group))
    print('Mean ms',statistics.mean(float(r['ms']) for r in rows))
    for field in ['peak_MiB','server_peak_MiB']:
        print(field,max(float(r[field]) for r in rows))
    for r in sorted(rows,key=lambda r:r['hallucination'],reverse=True):
        if r['correct']=='0':
            print(r['id'],r['notes'])
