"""Fresh frozen blind audit: detect first, compare reference timing afterward."""
import csv,json,hashlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from precision_search import search
from evaluate_multiquarter import compare
ROOT=Path(__file__).resolve().parent
def run(item):
    r,demo=item
    k=int(r['kepid']); report=search(k,include_series=demo)
    match=compare(r,report)
    c=next((x for x in report['candidates'] if x['rank']==match['rank']),None)
    record={'kepid':k,'group':r['group'],'catalog_period':float(r['koi_period']),'label':int(r['group']=='planet'),'timing':match,
            'matched_vetting':c.get('vetting') if c else None,'matched_cnn_score':c.get('cnn_score') if c else None,
            'unmatched_candidates_not_validated':sum(not x['match'] for x in match['candidates'])}
    return record,report if demo else None
if __name__=='__main__':
    p=ROOT/'results/precision_blind_audit.csv'
    assert hashlib.sha256(p.read_bytes()).hexdigest()==(p.parent/'precision_blind_audit.sha256').read_text().split()[0]
    with p.open() as f:rows=list(csv.DictReader(f))
    # Fixed first planet and first eclipse cases, regardless of outcomes.
    demos={int(rows[0]['kepid']),int(rows[2]['kepid'])}
    records=[];saved={}
    with ProcessPoolExecutor(max_workers=3) as pool:
        for record,report in pool.map(run,[(r,int(r['kepid']) in demos) for r in rows]):
            records.append(record)
            if report is not None:saved[str(record['kepid'])]=report
            v=record['matched_vetting'];print(record['kepid'],record['group'],record['timing']['status'],record['timing']['hit'],v['decision'] if v else None,flush=True)
    (p.parent/'precision_blind_audit.json').write_text(json.dumps(records,indent=2,allow_nan=False))
    (p.parent/'precision_demo_replay.json').write_text(json.dumps(saved,allow_nan=False))
