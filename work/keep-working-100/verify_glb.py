import json, struct, hashlib, sys, os
for p in sys.argv[1:]:
    d=open(p,'rb').read()
    assert d[:4]==b'glTF', p
    ln=struct.unpack('<I', d[12:16])[0]
    j=json.loads(d[20:20+ln])
    print(os.path.basename(p), len(d), hashlib.sha256(d).hexdigest()[:16],
          "meshes", len(j.get('meshes',[])), "images", len(j.get('images',[])),
          "anims", len(j.get('animations',[])), "materials", len(j.get('materials',[])),
          "skins", len(j.get('skins',[])))
