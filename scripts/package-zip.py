#!/usr/bin/env python3
import zipfile
import os
import pathlib

root = pathlib.Path(__file__).resolve().parent.parent
out = root / 'olive-cream-theme.zip'
exclude = {'.git', '.codebuddy'}

with zipfile.ZipFile(out, 'w', zipfile.ZIP_DEFLATED) as zf:
    for p in root.rglob('*'):
        if p.is_file():
            rel = p.relative_to(root)
            parts = set(rel.parts)
            if parts & exclude:
                continue
            zf.write(p, rel)

print('zipped:', out, os.path.getsize(out))
