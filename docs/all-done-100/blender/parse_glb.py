import json, struct, sys, os
def parse(path):
    data=open(path,'rb').read()
    assert data[:4]==b'glTF', "not glTF"
    magic,ver,total=struct.unpack('<III', data[:12])
    off=12; j=None; binlen=0; chunks=[]
    while off<len(data):
        clen,ctype=struct.unpack('<II', data[off:off+8]); chunks.append((ctype,clen))
        if ctype==0x4E4F534A: j=json.loads(data[off+8:off+8+clen])
        if ctype==0x004E4942: binlen=clen
        off+=8+clen
    imgs=j.get('images',[]) or []
    # embedded image sizes: bufferViews
    bvs=j.get('bufferViews',[]) or []
    def img_bytes(im):
        if 'bufferView' in im: return bvs[im['bufferView']].get('byteLength')
        return None
    mats=[]
    for m in j.get('materials',[]) or []:
        pbr=m.get('pbrMetallicRoughness',{}) or {}
        mats.append({"name":m.get('name'),"alphaMode":m.get('alphaMode'),"alphaCutoff":m.get('alphaCutoff'),
            "baseColorTex": (pbr.get('baseColorTexture') or {}).get('index'),
            "metallicRoughTex": (pbr.get('metallicRoughnessTexture') or {}).get('index'),
            "normalTex": (m.get('normalTexture') or {}).get('index'),
            "roughness": pbr.get('roughnessFactor'), "metallic": pbr.get('metallicFactor')})
    meshes=[]
    for m in j.get('meshes',[]) or []:
        prims=m.get('primitives',[])
        meshes.append({"name":m.get('name'),"primitives":len(prims),
            "morph_targets":[len(p.get('targets',[])) for p in prims],
            "material_indices":[p.get('material') for p in prims]})
    out={"file":path,"size_bytes":len(data),"size_mb":round(len(data)/1048576,2),"version":ver,
        "meshes":meshes,"mesh_count":len(meshes),
        "materials":mats,"material_count":len(mats),
        "textures":j.get('textures'),"texture_count":len(j.get('textures') or []),
        "images":[{"index":i,"mimeType":im.get('mimeType'),"name":im.get('name'),"bufferView_bytes":img_bytes(im)} for i,im in enumerate(imgs)],
        "image_count":len(imgs),"node_count":len(j.get('nodes') or []),"skin_count":len(j.get('skins') or []),
        "animation_count":len(j.get('animations') or []),"accessor_count":len(j.get('accessors') or []),
        "extensionsUsed":j.get('extensionsUsed'),"extensionsRequired":j.get('extensionsRequired'),
        "chunks":chunks,"bin_bytes":binlen}
    return out
if __name__=="__main__":
    for p in sys.argv[1:]:
        o=parse(p)
        print(json.dumps(o,indent=2))
        outp=p+".json"
        json.dump(o,open(outp,"w"),indent=2)
        print("WROTE",outp)
