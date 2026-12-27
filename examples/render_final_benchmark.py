"""Self-contained review report; generated only from the sealed benchmark."""
import html,json,base64
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];R=ROOT/'results'
def render():
    e=html.escape
    result=json.loads((R/'final_benchmark.json').read_text());s=result['summary']
    def value(x):return '—' if x is None else f'{x:.3f}'
    rows=[]
    for r in result['hosts']:
        m=r['matched'];a=r['alias'];status='Exact' if m else 'Alias only' if a else 'Miss' if r['status']=='searched' else 'Unavailable'
        rank=m['rank'] if m else a['rank'] if a else '—'
        color='yes' if m else 'warn' if a else 'no'
        cells=[f"KIC {r['kepid']}",r['name'] or r['koi'],r['group'].replace('_',' '),f"{r['reference_period']:.6f}",status,str(rank),value(m['default_cnn'] if m else None),value(m['corrected_cnn'] if m else None),value(m['hybrid'] if m else None),m['strict'].replace('_',' ') if m else 'not assessed',', '.join(map(str,r['quarters']))]
        rows.append('<tr data-group="'+e(r['group'])+'" data-status="'+status+'">'+''.join(f'<td class="{color if i==4 else ""}">{e(v)}</td>' for i,v in enumerate(cells))+'</tr>')
    cards=[('Attempted',s['all']['attempted'],'New KIC hosts'),('Usable',s['all']['available'],'At least two quarters'),('Planet timings',f"{s['planet']['exact_top3']}/{s['planet']['attempted']}",'Exact, top three'),('Negative timings',f"{s['negatives']['exact_top3']}/{s['negatives']['attempted']}",'Exact, top three')]
    cardhtml=''.join(f'<div><small>{a}</small><strong>{b}</strong><span>{c}</span></div>' for a,b,c in cards)
    pic=base64.b64encode((ROOT/'Transit-Lab-Blind-Benchmark.png').read_bytes()).decode()
    content=f"""<!doctype html><html lang="en"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Transit Lab • Blind benchmark</title>
<style>*{{box-sizing:border-box}}body{{background:#10151d;color:#e7e9ef;margin:0;font:15px system-ui,sans-serif}}main{{max-width:1350px;padding:24px;margin:auto}}h1{{color:#e2b46c;margin:0}}p{{line-height:1.55;color:#bbc6d5}}.cards{{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:12px}}.cards div{{background:#19202c;border:1px solid #394658;padding:16px;border-radius:12px}}strong{{display:block;font-size:2rem;color:#65d6c4}}small,span{{display:block;color:#bbc6d5}}img{{width:100%;border-radius:12px;margin:20px 0}}.table{{overflow:auto;border:1px solid #394658;border-radius:12px}}table{{border-collapse:collapse;width:100%;white-space:nowrap;font-size:13px}}th,td{{padding:10px 12px;text-align:left;border-bottom:1px solid #394658}}th{{background:#253141;position:sticky;top:0}}.yes{{color:#65d6c4}}.warn{{color:#e2b46c}}.no{{color:#ed8e77}}select{{background:#19202c;color:white;padding:8px;border:1px solid #394658;border-radius:6px;margin:0 12px 12px 0}}a{{color:#65d6c4}}</style>
<main><h1>TRANSIT LAB / blind benchmark</h1><p>Observed Kepler Q13–15 photometry only. The search received KIC IDs, not catalog periods, epochs or labels. The reference answers were used only after the predictions were saved and hashed. No new training, no simulated observations.</p>
<div class="cards">{cardhtml}</div><img src="data:image/png;base64,{pic}" alt="Search recovery and matched model results, including measured light-curve examples">
<h2>Every star, including failures</h2><p>Exact means the recovered period and event times agree across the observed baseline. Alias only indicates a compatible half/double period, not exact recovery. Scores shown only for exact matches; an unavailable or missed event cannot be classified. Scores are not planet probabilities. Negative groups are from the saved NASA DR25 catalog, not independently human-certified; this selected sample is not representative of sky prevalence.</p>
<label>Reference group <select id="g"><option value="">All</option><option value="planet">Planets</option><option value="eclipse">Stellar eclipse</option><option value="contamination">Contamination</option><option value="not_transit_like">Non-transit-like</option></select></label><label>Search outcome <select id="s"><option value="">All</option><option>Exact</option><option>Alias only</option><option>Miss</option><option>Unavailable</option></select></label><span id="count"></span>
<div class="table"><table><thead><tr><th>KIC</th><th>Reference</th><th>Group</th><th>Period (day)</th><th>Timing</th><th>Rank</th><th>Default CNN</th><th>Corrected CNN</th><th>Hybrid</th><th>Strict decision</th><th>Quarters</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div>
<p>Source: <a href="https://exoplanetarchive.ipac.caltech.edu/docs/Q1Q17-DR25-KOIcompanion.html">NASA Kepler DR25</a> and <a href="https://registry.opendata.aws/mast-kepler/">MAST archive mirror</a>. Experimental educational pipeline, not confirmation or novel discovery.</p></main>
<script>function filter(){{const g=document.getElementById('g').value,s=document.getElementById('s').value;let n=0;for(const r of document.querySelectorAll('tbody tr')){{r.hidden=!!((g&&r.dataset.group!==g)||(s&&r.dataset.status!==s));if(!r.hidden)n++}}document.getElementById('count').textContent=n+' stars shown'}}document.getElementById('g').addEventListener('change',filter);document.getElementById('s').addEventListener('change',filter);filter()</script></html>"""
    (ROOT/'Transit-Lab-Blind-Benchmark.html').write_text(content)
if __name__=='__main__':render()
