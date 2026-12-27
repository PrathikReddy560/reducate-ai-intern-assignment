import csv, re

rows = []
with open('data/haryana.csv') as source:
    for r in csv.DictReader(source):
        name = re.sub(r'\[.*?\]', '', r['University'])
        field = r['Specialization'].lower()
        fit = 50 if 'technology' in field else 30 if 'management' in field else 20 if field=='general' else 10
        maturity = min(30,max(0,2*(2025-int(r['Established']))))
        evidence = 20 if r['Inspection report?'].startswith('Yes') else 0
        rows.append([name,fit+maturity+evidence,fit,maturity,evidence,*list(r.values())[1:]])
rows.sort(key=lambda row:(-row[1],row[0]))
assert len(set(r[0] for r in rows))==25
with open('scores.csv','w',newline='') as out:
    writer = csv.writer(out)
    writer.writerow('rank university score fit maturity documentation location inspection established specialization reference source'.split())
    for rank,row in enumerate(rows,1):
        writer.writerow([rank,*row])
