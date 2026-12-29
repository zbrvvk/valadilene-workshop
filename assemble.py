"""Rebuild the Blender file from the parts in the v84 data branch. No network or dependencies."""
import hashlib
import json
import sys
from pathlib import Path
import tempfile
import os

SHA256 = "cb5f4f1be7e0a92f3909eb23f6bc9bd0828d2733e7d0949e733443d7e34635d3"
SIZE = 395662535
NAME = 'Valadilene-LXXXIV-Community.blend'

def assemble(root, target):
    if target.exists() or target.is_symlink():
        raise FileExistsError(f'Already exists: {target}')
    meta=json.loads((root/'parts.json').read_text(encoding='utf8'))
    if meta['filename']!=NAME or meta['sha256']!=SHA256 or meta['bytes']!=SIZE or len(meta['parts'])!=68:
        raise ValueError('Different build or damaged manifest')
    digest=hashlib.sha256()
    with tempfile.TemporaryDirectory(dir=target.parent) as tmp:
        new=Path(tmp)/'city'
        with new.open('xb') as file:
            for i,part in enumerate(meta['parts']):
                name=f'city.{i:03d}'
                src=root/name
                if src.is_symlink() or part['name']!=name or src.stat().st_size>5898240:
                    raise ValueError('Unexpected part '+name)
                data=src.read_bytes()
                if len(data)!=part['bytes'] or hashlib.sha256(data).hexdigest()!=part['sha256']:
                    raise ValueError('Bad part '+name)
                file.write(data)
                digest.update(data)
        if digest.hexdigest()!=SHA256 or new.stat().st_size!=SIZE:
            raise ValueError('Assembled file failed verification')
        if target.exists() or target.is_symlink():
            raise FileExistsError(str(target))
        os.rename(new,target)
    print('Verified',digest.hexdigest(),target.name)

if __name__=='__main__':
    root=Path(sys.argv[1]) if len(sys.argv)>1 else Path(__file__).resolve().parent/'model'
    assemble(root,Path.cwd()/NAME)
