import csv,hashlib,json,math
from pathlib import Path
d=Path(__file__).resolve().parent
m=json.loads((d/'receipt.json').read_text(encoding='utf-8'))
p=d/'A549_pilot_absolute_errors.csv'
if hashlib.sha256(p.read_bytes()).hexdigest()!=m['table_sha256']: raise SystemExit('HOLD: CSV hash mismatch')
with p.open(encoding='utf-8',newline='') as f: rows=list(csv.DictReader(f))
n=m['feature_count']
if n!=19720 or len(rows)!=n or any(int(r['row_id'])!=i for i,r in enumerate(rows,1)): raise SystemExit('HOLD: invalid rows')
for name in ('mean_shift','notebook_repeats','cloud_first_seen'):
 values=[float(r[name+'_abs_error']) for r in rows]
 if not all(math.isfinite(x) and x>=0 for x in values): raise SystemExit('HOLD: invalid error')
 scores={'mae':math.fsum(values)/n,'rmse':math.sqrt(math.fsum(x*x for x in values)/n)}
 if any(not math.isclose(v,m['archived_expected'][name][k],rel_tol=0,abs_tol=1e-13) for k,v in scores.items()): raise SystemExit('FAIL: score mismatch')
 print(name, json.dumps(scores))
print('PASS: post-decoder replay only; no GPU or biological validation')
