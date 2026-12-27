"""Portable offline replay built only from exact saved reports."""
import re,json
from dashboard import page_with_pixels
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    old=(ROOT/'examples/Exoplanet-Finder-Multi-Quarter-Replay.html').read_text()
    snap=json.loads(re.search(r'<script id="replay" type="application/json">(.*?)</script>',old,re.S).group(1))
    demo=json.loads((ROOT/'results/precision_demo_replay.json').read_text())
    demo['11904151']=json.loads((ROOT/'results/precision_kepler10_replay.json').read_text())
    snap['__precision__']=demo
    template=page_with_pixels()
    s=template.replace('<script id="replay" type="application/json">null</script>','<script id="replay" type="application/json">'+json.dumps(snap,allow_nan=False,separators=(',',':')).replace('<','\\u003c')+'</script>')
    s=s.replace('Saved search runs only. Select any of the eight example stars.','Saved Q14 runs for eight hosts; precision mode contains three recorded examples. Click Vetting examples.')
    s=s.replace('This star is not included in the portable replay. Use the Python dashboard after caching its observation.','This star/mode is not included in the portable replay. Choose a saved vetting example or use the Python dashboard with cached observations.')
    (ROOT/'examples/Exoplanet-Finder-Source-Verification.html').write_text(s)
