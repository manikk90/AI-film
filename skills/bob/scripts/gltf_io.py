"""Self-contained glTF/GLB loading; reject external/unsupported resources, never fetch implicitly."""
import base64, json, struct
from pathlib import Path

def read_document(path):
    path=Path(path);raw=path.read_bytes();binary=None
    if raw[:4]==b'glTF':
        if len(raw)<20:raise ValueError('Invalid GLB header')
        magic,ver,n=struct.unpack_from('<4sII',raw,0)
        if ver!=2 or n!=len(raw):raise ValueError('Invalid GLB version/length')
        off=12;chunks={}
        while off+8<=n:
            size,kind=struct.unpack_from('<II',raw,off);off+=8
            if off+size>n or kind in chunks:raise ValueError('Invalid GLB chunk')
            chunks[kind]=raw[off:off+size];off+=size
        if off!=n or 0x4e4f534a not in chunks:raise ValueError('Missing GLB JSON')
        d=json.loads(chunks[0x4e4f534a]);binary=chunks.get(0x004e4942)
    else:d=json.loads(raw)
    if d.get('asset',{}).get('version')!='2.0':raise ValueError('Only glTF 2.0 supported')
    def embedded(uri):
        if not isinstance(uri,str) or not uri.startswith('data:') or ';base64,' not in uri:raise ValueError('Use self-contained assets; external URIs are not allowed')
        return base64.b64decode(uri.split(',',1)[1],validate=True)
    buffers=[]
    for i,b in enumerate(d.get('buffers',[])):
        v=embedded(b['uri']) if 'uri' in b else (binary if i==0 else None)
        if v is None or len(v)<b['byteLength']:raise ValueError('Missing buffer')
        buffers.append(v[:b['byteLength']])
    for im in d.get('images',[]):
        if 'uri' in im:embedded(im['uri']);continue
        if 'bufferView' not in im:raise ValueError('Missing image data')
        v=d['bufferViews'][im['bufferView']];b=buffers[v['buffer']];o=v.get('byteOffset',0);data=b[o:o+v['byteLength']]
        if len(data)!=v['byteLength']:raise ValueError('Truncated embedded image')
        im['uri']='data:'+im.get('mimeType','image/png')+';base64,'+base64.b64encode(data).decode();del im['bufferView']
    return d,buffers

def pack_glb(src,dst):
    """Make a self-contained GLB test/transfer file from a single-buffer embedded glTF."""
    d,b=read_document(src)
    if len(b)!=1:raise ValueError('Single buffer required')
    d['buffers'][0].pop('uri',None);raw=json.dumps(d,separators=(',',':')).encode();raw+=b' '*((-len(raw))%4);data=b[0]+b'\0'*((-len(b[0]))%4);body=struct.pack('<II',len(raw),0x4e4f534a)+raw+struct.pack('<II',len(data),0x004e4942)+data;Path(dst).write_bytes(struct.pack('<4sII',b'glTF',2,12+len(body))+body)
