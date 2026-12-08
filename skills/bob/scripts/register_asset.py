#!/usr/bin/env python3
"""Register local, authorized assets without rewriting or approving existing master assets."""
import argparse,hashlib,json,shutil,tempfile
from pathlib import Path
from validate_v3 import ident
from build_v3 import static_mesh
from prepare_mesh import prepare

def register(registry,source,asset_id,version,kind,license,provenance):
    registry=Path(registry).resolve();source=Path(source).resolve();r=json.loads(registry.read_text());
    if r['schema']!='bob.registry/3' or not ident(asset_id) or not ident(version):raise ValueError('Invalid registry/id/version')
    if any(a['id']==asset_id for a in r['assets']):raise ValueError('Existing master ID: create a new ID for review, never overwrite')
    if license not in ('CC0-1.0','CC-BY-4.0','original-demo') or not provenance.strip():raise ValueError('Explicit license and attribution required')
    if kind=='skinned':
        if source.suffix.lower() not in ('.gltf','.glb'):raise ValueError('Supported skinned input is self-contained glTF/GLB')
        m=prepare(source)
        if m['license']!=license:raise ValueError('Source license mismatch')
    elif kind=='static':
        if source.suffix.lower()!='.glb':raise ValueError('Use self-contained static GLB')
        # Check GLB header and JSON chunk for unsupported skeleton/animation rather than silently flattening them.
        raw=source.read_bytes();import struct
        if len(raw)<20 or raw[:4]!=b'glTF':raise ValueError('Invalid GLB')
        n=struct.unpack_from('<I',raw,12)[0];meta=json.loads(raw[20:20+n]);
        if meta.get('skins') or meta.get('animations'):raise ValueError('Animated GLB is not supported by static import')
        if any('uri' in b for b in meta.get('buffers',[])) or any('uri' in b for b in meta.get('images',[])):raise ValueError('Use embedded GLB resources')
        static_mesh(source)
    else:raise ValueError('Unknown kind')
    sha=hashlib.sha256(source.read_bytes()).hexdigest();folder=registry.parent/'registered';folder.mkdir(exist_ok=True);dest=folder/f'{asset_id}-{version}-{sha[:12]}{source.suffix.lower()}'
    if dest.exists():raise ValueError('Asset target already exists')
    shutil.copy2(source,dest);entry={'id':asset_id,'version':version,'kind':kind,'path':str(dest.relative_to(registry.parent)),'sha256':sha,'license':license,'source':provenance,'approved':False};r['assets'].append(entry)
    try:
        with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=registry.parent,delete=False) as f:json.dump(r,f,indent=2);name=f.name
        Path(name).replace(registry)
    except Exception:dest.unlink(missing_ok=True);raise
    return entry
if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('registry');p.add_argument('source');p.add_argument('--id',required=True);p.add_argument('--version',required=True);p.add_argument('--kind',choices=['static','skinned'],required=True);p.add_argument('--license',required=True);p.add_argument('--provenance',required=True);a=p.parse_args();print(json.dumps(register(a.registry,a.source,a.id,a.version,a.kind,a.license,a.provenance),indent=2))
