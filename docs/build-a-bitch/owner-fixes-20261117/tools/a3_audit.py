#!/usr/bin/env python3
"""Stream A A3: FULL texture audit of served GLBs (JSON+BIN read only, no Blender).
For each GLB:
 - every mesh prim: material name + TEXCOORD_0? + COLOR_0?
 - every material: ALL texture slots (baseColor, metallicRoughness, normal,
   occlusion, emissive, clearcoat/specular ext) resolved to image names + factors
 - every image: mean RGB (PIL decode of embedded bytes) + dims, and whether any
   texture references it (UNREFERENCED flag)
 - miswire heuristic: baseColorTexture whose image name smells like a
   normal/roughness/metallic/bump map
Usage: python3 a3_audit.py <glb...> > a3-audit-full.txt"""
import json, struct, sys, os, io

try:
    from PIL import Image
    import statistics
    HAVE_PIL = True
except Exception:
    HAVE_PIL = False

def load(path):
    with open(path, 'rb') as f:
        raw = f.read()
    magic, ver, length = struct.unpack('<III', raw[:12])
    assert magic == 0x46546C67, path
    clen, ctype = struct.unpack('<II', raw[12:20])
    g = json.loads(raw[20:20+clen])
    return g, raw

def extract_image(g, raw, im):
    bv = im.get('bufferView')
    if bv is None:
        return None
    b = g['bufferViews'][bv]
    # BIN chunk starts after JSON chunk (20 + clen, padded to 4) + 8-byte BIN header
    clen = struct.unpack('<I', raw[12:16])[0]
    bin_start = 20 + clen
    # align to 4
    bin_start = (bin_start + 3) & ~3
    bin_data_off = bin_start + 8
    off = b.get('byteOffset', 0)
    ln = b['byteLength']
    return raw[bin_data_off+off: bin_data_off+off+ln]

NONCOLOR = ('normal', 'rough', 'metal', 'bump', 'specular', 'occlusion',
            'height', 'displacement', 'mask', '_ao', 'wetmap')

for path in sys.argv[1:]:
    print('=' * 110)
    print('==', path, os.path.getsize(path), 'B')
    try:
        g, raw = load(path)
    except Exception as e:
        print('  READ FAIL:', e); continue
    imgs = g.get('images', [])
    texs = g.get('textures', [])
    mats = g.get('materials', [])
    meshes = g.get('meshes', [])
    print(f"  mats={len(mats)} tex={len(texs)} imgs={len(imgs)} meshes={len(meshes)} "
          f"nodes={len(g.get('nodes', []))} accessors={len(g.get('accessors', []))}")
    # texture -> image name (source may live under EXT_texture_webp)
    def tex_img(ti):
        if ti is None or ti >= len(texs):
            return None
        t = texs[ti]
        si = t.get('source')
        if si is None:
            si = t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')
        if si is None or si >= len(imgs):
            return f'TEX[{ti}] NO-SOURCE'
        return imgs[si].get('name')
    # referenced images
    ref = set()
    for t in texs:
        si = t.get('source')
        if si is None:
            si = t.get('extensions', {}).get('EXT_texture_webp', {}).get('source')
        if si is not None:
            ref.add(si)
    # --- images with pixel stats ---
    print('  IMAGES (mean RGB via PIL; UNREF = no texture references it):')
    for i, im in enumerate(imgs):
        tag = '' if i in ref else ' UNREFERENCED'
        stat = ''
        if HAVE_PIL:
            try:
                b = extract_image(g, raw, im)
                if b:
                    pil = Image.open(io.BytesIO(b)).convert('RGB')
                    orig = pil.size
                    pil.thumbnail((48, 48))
                    px = list(pil.getdata())
                    n = len(px)
                    mr = sum(p[0] for p in px)//n; mg = sum(p[1] for p in px)//n; mb = sum(p[2] for p in px)//n
                    stat = f" {orig[0]}x{orig[1]} mean=({mr},{mg},{mb})"
            except Exception as e:
                stat = f" PIL-FAIL:{e}"
        print(f"    img[{i}] {im.get('name')!r} {im.get('mimeType')}{tag}{stat}")
    # --- meshes / prims ---
    print('  MESHES (prim material + TEXCOORD_0? + COLOR_0?):')
    for mi, m in enumerate(meshes):
        for pi, p in enumerate(m.get('primitives', [])):
            attrs = sorted(p.get('attributes', {}).keys())
            midx = p.get('material')
            mname = mats[midx].get('name') if midx is not None and midx < len(mats) else None
            print(f"    mesh[{mi}] {m['name']!r} prim{pi} mat={mname!r} "
                  f"UV={'TEXCOORD_0' in attrs} COLOR0={'COLOR_0' in attrs} attrs={attrs}")
    # --- full material table ---
    print('  MATERIALS (all slots):')
    for i, mat in enumerate(mats):
        pbr = mat.get('pbrMetallicRoughness', {})
        bct = tex_img(pbr.get('baseColorTexture', {}).get('index'))
        mrt = tex_img(pbr.get('metallicRoughnessTexture', {}).get('index'))
        nt = tex_img(mat.get('normalTexture', {}).get('index'))
        ot = tex_img(mat.get('occlusionTexture', {}).get('index'))
        et = tex_img(mat.get('emissiveTexture', {}).get('index'))
        ext = mat.get('extensions', {})
        cc = ext.get('KHR_materials_clearcoat', {})
        sp = ext.get('KHR_materials_specular', {})
        cct = tex_img(cc.get('clearcoatTexture', {}).get('index')) if cc else None
        spt = tex_img(sp.get('specularTexture', {}).get('index')) if sp else None
        spct = tex_img(sp.get('specularColorTexture', {}).get('index')) if sp else None
        flag = ''
        if bct:
            low = bct.lower()
            if any(k in low for k in NONCOLOR):
                flag = ' <-- MISWIRE? baseColor image smells non-color'
        print(f"    mat[{i}] {mat.get('name')!r} base={bct!r} fac={pbr.get('baseColorFactor')} "
              f"metRough={mrt!r} norm={nt!r} occ={ot!r} emis={et!r} "
              f"clearcoat={cct!r} spec={spt!r} specCol={spct!r}{flag}")
