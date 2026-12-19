import hashlib,json,pathlib
s=next(a['download'] for a in json.load(open('snap.json'))['channel-map'] if a['channel']['architecture']=='amd64' and a['channel']['name']=='stable')
p=pathlib.Path('opentoonz.snap')
assert p.stat().st_size==s['size']
assert hashlib.sha3_384(p.read_bytes()).hexdigest()==s['sha3-384']
print('Snap verified')
