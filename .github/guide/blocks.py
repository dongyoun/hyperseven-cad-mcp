"""Writes the code blocks of AGENTS.md to files, unchanged, so that a test runs what the guide says."""
import re, sys
from pathlib import Path

guide, out = Path(sys.argv[1]), Path(sys.argv[2])
blocks = re.findall(r'```(\w+)\n(.*?)```', guide.read_text(encoding='utf-8'), re.S)

def one(kind, *words):
    found = [t for k, t in blocks if k == kind and all(w in t for w in words)]
    assert len(found) == 1, (kind, words, len(found))
    return found[0]

out.mkdir(parents=True, exist_ok=True)
for name, text in {
    'install-linux.sh': one('bash', 'cad.tar.gz'),
    'install-npm.sh': one('bash', 'hyperseven-cad@latest --version'),
    'install-macos.sh': one('bash', 'ditto'),
    'install-windows.ps1': one('powershell', 'HyperSevenCAD.exe'),
    'build-windows.ps1': one('powershell', 'run house.json'),
    'house.json': one('json', 'arch.roof.create'),
    'image.json': one('json', 'draft.image'),
    'fix.json': one('json', 'bim.promote'),
    'fix-1.sh': one('bash', 'convert received.ifc'),
    'fix-2.sh': one('bash', 'run fix.json'),
    'build.sh': one('bash', 'run house.json'),
    'plate.json': one('json', 'geom.hole'),
    'plate.sh': one('bash', 'run plate.json'),
    'ops.sh': one('bash', 'ops arch.railing'),
}.items():
    (out / name).write_bytes(text.encode('utf-8'))
