"""Self-contained IAM policy lab. Only reads synthetic local fixtures."""
import csv, json
from pathlib import Path
from datetime import date
from collections import Counter

ROOT = Path(__file__).resolve().parent
AS_OF = date(2026,12,31)
RULES = {
    'F01': ['Admin MFA','High','Identity team','IA-2'],
    'F02': ['Offboarding','High','HR + IT','AC-2'],
    'F03': ['Unapproved role','Medium','App owner','AC-6'],
    'F04': ['Guest review','Medium','Sponsor','AC-2']
}

def assess(a):
    if a['enabled'] != 'yes':
        return {}
    issues = {}
    if a['role']=='Admin' and a['mfa_required']!='yes':
        issues['F01']='Admin access without an MFA requirement'
    if a['status']=='departed':
        issues['F02']='Account still enabled after departure'
    if a['role']!=a['approved_role']:
        issues['F03']=a['role']+' assigned, '+a['approved_role']+' approved'
    if a['status']=='guest':
        reasons=[]
        if not a['sponsor'].strip(): reasons.append('Missing sponsor')
        try:
            if date.fromisoformat(a['review_due']) < AS_OF: reasons.append('Review overdue')
        except ValueError: reasons.append('Review date missing or invalid')
        if reasons: issues['F04']=', '.join(reasons)
    return issues

def read(name):
    with (ROOT/name).open() as f:
        rows=list(csv.DictReader(f))
    result={a['id']:a for a in rows}
    if len(rows)!=len(result) or not rows: raise ValueError('Duplicate ID or empty input')
    for a in rows:
        for key in ['enabled','mfa_required','mfa_registered']:
            if a[key] not in ['yes','no']: raise ValueError(key)
        if a['status'] not in ['staff','departed','guest']: raise ValueError('status')
    return result

def run():
    before,after=read('before.csv'),read('after.csv')
    if before.keys()!=after.keys(): raise ValueError('Unmatched account inventory')
    records=[]
    for uid,a in before.items():
        b=after[uid]
        if any(a[k]!=b[k] for k in ['status','approved_role']): raise ValueError('Baseline changed')
        x,y=assess(a),assess(b)
        for rule in sorted(x.keys()|y.keys()):
            fields={'F01':['mfa_required'],'F02':['enabled'],'F03':['role'],'F04':['sponsor','review_due']}[rule]
            def vals(r):
                return ' / '.join(r[k] or 'missing' for k in fields)
            records.append(dict(id=uid,rule=rule,issue=x.get(rule,y.get(rule)),before=vals(a),after=vals(b),
                state='Open' if rule in x and rule in y else 'New' if rule in y else 'Cleared'))
    out=ROOT/'evidence'
    out.mkdir(exist_ok=True)
    with (out/'changes.csv').open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=['id','rule','issue','before','after','state'])
        w.writeheader()
        w.writerows(records)
    for stage,data in [('before',before),('after',after)]:
        counts=Counter(r for a in data.values() for r in assess(a))
        print(stage,len(data),'identities',dict(counts))
    payload=json.dumps(dict(rules=RULES,rows=records,total=len(before)),indent=2).replace('<',r'\u003c')
    (out/'results.json').write_text(payload)
    (ROOT/'index.html').write_text((ROOT/'dashboard.template').read_text().replace('DATA_HERE',payload))
    return records
if __name__=='__main__': run()
