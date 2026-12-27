"""Unpack the exact sealed benchmark predictions stored in Git as gzip parts."""
import argparse
import gzip
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / 'results'

def restore(results=RESULTS):
    archive = results / 'final_prediction_archive'
    manifest = json.loads((archive / 'manifest.json').read_text())
    chunks = []
    for part in manifest['parts']:
        name = part['name']
        if Path(name).name != name:
            raise ValueError('Invalid archive part name')
        data = (archive / name).read_bytes()
        if len(data) != part['bytes'] or hashlib.sha256(data).hexdigest() != part['sha256']:
            raise ValueError('Archive part mismatch: ' + name)
        chunks.append(data)
    payload = b''.join(chunks)
    if len(payload) != manifest['archive_bytes'] or hashlib.sha256(payload).hexdigest() != manifest['archive_sha256']:
        raise ValueError('Archive mismatch')
    records = json.loads(gzip.decompress(payload))
    expected = json.loads((results / 'final_prediction_freeze.json').read_text())
    if set(records) != set(expected):
        raise ValueError('Prediction IDs differ')
    files = {}
    for name, text in records.items():
        if Path(name).name != name or not name.endswith('.json') or not name[:-5].isdigit():
            raise ValueError('Invalid prediction path')
        data = text.encode('utf-8')
        if hashlib.sha256(data).hexdigest() != expected[name]:
            raise ValueError('Prediction hash mismatch: ' + name)
        files[name] = data
    output = results / 'final_predictions'
    output.mkdir(exist_ok=True)
    for name, data in files.items():
        path = output / name
        if path.exists() and path.read_bytes() != data:
            raise FileExistsError('Refusing to overwrite different prediction: ' + name)
    for name, data in files.items():
        (output / name).write_bytes(data)
    return len(files)

if __name__ == '__main__':
    argparse.ArgumentParser(description=__doc__).parse_args()
    print(f'Restored and verified {restore()} sealed prediction files.')
