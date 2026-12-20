"""Repack the two CC BY 4.0 survey derivatives from 2youg1/ame-garden.
Run with a local path to the pinned upstream repository. See NOTICE.md.
No upstream program is compiled or bundled.
"""
import gzip
import hashlib
from pathlib import Path
import sys

REVISION = '38ecda63e9b456350306db6445a068742e08687c13a755e9ccfb0227eda4114b'
HASHES = {
    'site.bin': ('ame.bin', 'd0430339ebec44428e9aa1bb92616be59cb0b21a1888d9f528a0ce98f70ad3e5'),
    'crown.dat': ('ame-crown.bin', 'f5a056510cefe333c492e5bd8675202ce9c03ee4fd53408f4d5f31a8e658cfc2'),
}
out = Path(__file__).resolve().parents[1] / 'game' / 'realms'
for name, (target, digest) in HASHES.items():
    data = (Path(sys.argv[1]) / 'assets' / name).read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError(f'{name}: expected survey files from revision {REVISION}')
    (out / target).write_bytes(gzip.compress(data, compresslevel=5 if name == 'site.bin' else 6, mtime=0))
