"""Reproduce the exact offline demo from saved HTTP results and prior replay."""
import json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parent
if __name__=='__main__':
    old=(ROOT/'examples/Exoplanet-Finder-Transit-Lab-Replay.html').read_text()
    snap=json.loads(re.search(r'<script id="replay" type="application/json">(.*?)</script>',old,flags=re.S).group(1))
    snap['__multi__']={'11904151':json.loads((ROOT/'results/multiquarter_kepler10_replay.json').read_text())}
    s=(ROOT/'web/dashboard.html').read_text().replace('<script id="replay" type="application/json">null</script>','<script id="replay" type="application/json">'+json.dumps(snap,allow_nan=False).replace('<','\\u003c')+'</script>')
    s=s.replace('Saved search runs only. Select any of the eight example stars.','Saved Q14 runs for eight hosts; Q13–15 example is Kepler-10 only.')
    s=s.replace('This star is not included in the portable replay. Use the Python dashboard after caching its observation.','This star/mode is not included in the portable replay. Kepler-10 has a saved multi-quarter demo; use the Python dashboard for other cached stars.')
    (ROOT/'examples/Exoplanet-Finder-Multi-Quarter-Replay.html').write_text(s)
