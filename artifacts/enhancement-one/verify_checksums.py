"""Verify all packaged payloads against the supplied SHA-256 manifest."""
import hashlib
import json
from pathlib import Path

root = Path(__file__).resolve().parent
manifest = json.loads((root / 'PACKAGE_SHA256.json').read_text())
failures = []
for name, expected in manifest.items():
    path = (root / name).resolve()
    if not path.is_relative_to(root) or not path.is_file():
        failures.append(name)
    elif hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        failures.append(name)
if failures:
    raise SystemExit('Missing or altered payloads: ' + ', '.join(failures))
print(f'All {len(manifest)} payload checksums match.')
