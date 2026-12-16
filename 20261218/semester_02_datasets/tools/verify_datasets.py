from pathlib import Path
import hashlib, json
ROOT = Path(__file__).resolve().parents[1]
rows = json.loads((ROOT/'metadata/source_manifest.json').read_text(encoding='utf-8'))
failed = []
for row in rows:
    p = ROOT/row['local_path']
    ok = p.is_file() and hashlib.sha256(p.read_bytes()).hexdigest() == row['sha256']
    print('OK' if ok else 'FAIL', row['local_path'], row['status'])
    if not ok: failed.append(row['local_path'])
print(f'{len(rows)-len(failed)}/{len(rows)} starter files verified; provenance is separate from license approval.')
raise SystemExit(bool(failed))
