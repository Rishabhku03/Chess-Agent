"""Restore exact frozen local opponents for historical experiment tools."""
from pathlib import Path
import hashlib
import json
import zipfile

ROOT=Path(__file__).resolve().parents[1]

def main():
    for parent in (ROOT/'experiments',ROOT/'experiments/variants'):
        if parent.is_symlink() or parent.is_junction():
            raise ValueError('Refusing a redirected experiment directory')
    allowed=(ROOT/'experiments/variants').resolve()
    if not allowed.is_relative_to(ROOT):
        raise ValueError('Variant directory escapes the repository')
    manifest=json.loads((ROOT/'experiments/freeze.json').read_text())
    entries=[entry for entry in manifest['entries'] if entry['included']]
    if len(entries)!=70:
        raise ValueError('Expected 70 frozen opponents')
    pending=[]
    with zipfile.ZipFile(ROOT/'evaluation/evidence.zip') as archive:
        for entry in entries:
            relative=Path(entry['path'])
            if relative.parts[:2]!=('experiments','variants') or len(relative.parts)!=3:
                raise ValueError('Unexpected variant path: '+str(relative))
            target=(ROOT/relative).resolve()
            if not target.is_relative_to(allowed):
                raise ValueError('Variant path escapes its directory')
            data=archive.read(relative.as_posix())
            if hashlib.sha256(data).hexdigest()!=entry['sha256']:
                raise ValueError('Source hash mismatch: '+entry['entry_id'])
            if target.exists() and target.read_bytes()!=data:
                raise ValueError('Refusing to overwrite changed variant: '+entry['entry_id'])
            pending.append((target,data))
    for target,data in pending:
        target.parent.mkdir(parents=True,exist_ok=True)
        target.write_bytes(data)
    print('Restored 70 hash-verified opponents in experiments/variants/.')

if __name__=='__main__':
    main()
