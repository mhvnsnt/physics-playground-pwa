#!/usr/bin/env python3
# Pond-method re-export for the three favorites, ONE Blender invocation.
# Usage: blender --background --python export_all.py -- --jobs <jobs.json> --outdir <dir>
# jobs.json: [{"model":..., "blend":..., "char_meshes":[...], "armatures":[...],
#              "tex_dirs":[...], "glb_name": "Adri_phone.glb"}, ...]
# Per model: copy original -> work blend (original NEVER touched), hide
# non-character objects, delete Mask-masked verts in the export copy only,
# keep face-named shape keys (+ all keys on small meshes <2000 verts),
# relink textures, export selected GLB with skins + morphs.
import bpy, json, sys, os, shutil, re

argv = sys.argv[sys.argv.index('--') + 1:]
jobs_path = argv[argv.index('--jobs') + 1]
outdir = argv[argv.index('--outdir') + 1]
os.makedirs(outdir, exist_ok=True)
jobs = json.load(open(jobs_path))

FACE_WORDS = re.compile(r'brow|eye|lid|lash|lip|mouth|jaw|cheek|chin|nose|tongue|'
                        r'smile|frown|blink|wink|squint|puff|sneer|dimple|nasolabial|'
                        r'nostril|teeth|tooth|forehead|temple', re.I)

def resolve(name):
    """Object by name, else by mesh-data name, else case-insensitive contains."""
    o = bpy.data.objects.get(name)
    if o is not None:
        return o, 'exact'
    for ob in bpy.data.objects:
        if ob.type == 'MESH' and ob.data.name == name:
            return ob, 'data-name'
    low = name.lower()
    for ob in bpy.data.objects:
        if low in ob.name.lower():
            return ob, 'contains'
    return None, 'MISSING'

def delete_masked_verts(ob, log):
    """For each Mask modifier: delete its vertex-group verts (Pond method),
    then remove the modifier. Returns list of (modifier, group, before, after)."""
    done = []
    for m in list(ob.modifiers):
        if m.type != 'MASK':
            continue
        gname = m.vertex_group
        if not gname or gname not in ob.vertex_groups:
            log.append((ob.name, m.name, 'NO-GROUP', gname))
            continue
        vg = ob.vertex_groups[gname]
        before = len(ob.data.vertices)
        bpy.context.view_layer.objects.active = ob
        bpy.ops.object.select_all(action='DESELECT')
        ob.select_set(True)
        bpy.ops.object.mode_set(mode='EDIT')
        bpy.ops.mesh.select_all(action='DESELECT')
        ob.vertex_groups.active_index = vg.index
        bpy.ops.object.vertex_group_select()
        if getattr(m, 'invert_vertex_group', False):
            bpy.ops.mesh.select_all(action='SELECT')
            bpy.ops.object.vertex_group_deselect()
        bpy.ops.mesh.delete(type='VERT')
        bpy.ops.object.mode_set(mode='OBJECT')
        after = len(ob.data.vertices)
        ob.modifiers.remove(m)
        done.append((ob.name, m.name, gname, before, after,
                     len(ob.data.shape_keys.key_blocks) if ob.data.shape_keys else 0))
    return done

def prune_shape_keys(ob, log):
    """Keep face-named keys + ALL keys on small meshes (<2000 verts).
    Basis is never deleted. Returns (kept, dropped)."""
    me = ob.data
    if not me.shape_keys:
        return [], []
    small = len(me.vertices) < 2000
    kept, dropped = [], []
    for k in list(me.shape_keys.key_blocks):
        if k.name == 'Basis':
            kept.append(k.name)
            continue
        if small or FACE_WORDS.search(k.name):
            kept.append(k.name)
        else:
            # Capture the name BEFORE removing: shape_key_remove kills
            # the RNA struct, so k.name after removal raises ReferenceError
            # (Adri export crash 2026-11-06 01:31 UTC).
            kname = k.name
            ob.shape_key_remove(k)
            dropped.append(kname)
    log.append((ob.name, len(me.vertices), kept, dropped))
    return kept, dropped

# Prebuilt RGBA eyelash texture (black strands, alpha = luminance of the
# DAZ white-on-black Kiriko_Eyelashes.jpg). Built by PIL from the original
# texture; the converter wires it for lash materials so the GLB carries a
# real alpha channel. Path is absolute so the exporter can embed it.
LASH_RGBA = os.path.join(os.path.dirname(os.path.abspath(__file__)),
                         'kiriko_eyelashes_rgba.png')

def _follow_color(nt, node, socket_name):
    """Walk back from node.inputs[socket_name] to a usable color source.

    Returns (node, output_socket_name) for a GROUP (LIE-composited color) or
    TEX_IMAGE, following through Gamma and Mix nodes (Mix: prefer B, then A
    — Panty-1 mixes its BlackedBlack texture in through B, 2026-11-06).
    Returns None if the chain hits an unsupported node."""
    links = node.inputs[socket_name].links if socket_name in node.inputs else []
    if not links:
        return None
    src = links[0].from_node
    out_name = links[0].from_socket.name
    if src.type in ('GROUP', 'TEX_IMAGE'):
        return (src, out_name)
    if src.type == 'GAMMA':
        return _follow_color(nt, src, 'Color')
    if src.type == 'MIX':
        for s in ('B', 'A'):
            r = _follow_color(nt, src, s)
            if r is not None:
                return r
    return None

def _follow_normal(nt, node, socket_name):
    """Walk back from node.inputs[socket_name] to a Bump/Normal Map node."""
    links = node.inputs[socket_name].links if socket_name in node.inputs else []
    if not links:
        return None
    src = links[0].from_node
    if src.type in ('BUMP', 'NORMAL_MAP'):
        return (src, 'Normal')
    return None

def _class_params(name):
    """Roughness/metallic/alpha by material name. Scalars are PROPOSED
    phone defaults (no measured roughness data exists for these files)."""
    low = name.lower()
    if 'cornea' in low or 'eyemoisture' in low:
        return (0.10, 0.0, 0.40)   # transparent wet shells over the eye
    if 'lips' in low or 'mouth' in low:
        return (0.35, 0.0, 1.0)
    if 'lash' in low:
        # lash strands: the Kiriko_Eyelashes texture carries the alpha;
        # Principled alpha stays 1.0 so the exporter uses the texture alpha
        return (0.30, 0.0, 1.0)
    if 'layer' in low:
        # texture-less transparent shell layers (eyebrow Layer1/2): mostly
        # clear sheen — alpha 0.25 is a GUESS, verify on the proof stills
        return (0.30, 0.0, 0.25)
    if 'pupil' in low or 'iris' in low or 'sclera' in low:
        return (0.25, 0.0, 1.0)
    if 'teeth' in low:
        return (0.30, 0.0, 1.0)
    if 'nail' in low:
        return (0.30, 0.0, 1.0)
    if 'helmet' in low:
        return (0.40, 0.60, 1.0)
    if 'panty' in low:
        return (0.80, 0.0, 1.0)
    if 'hair' in low:
        return (0.60, 0.0, 1.0)
    return (0.55, 0.0, 1.0)       # skin default

def convert_daz_material(mat, log):
    """DAZ-group -> Principled converter (Kiriko, 2026-11-06).

    Kiriko's materials have no Principled BSDF: the Surface comes from
    DAZ shader groups (DAZ Diffuse/Glossy/Dual Lobe/Top Coat + moisture
    shells) fed by LIE image-layer groups that composite the base color
    (tattoos/decals over the base texture). The glTF exporter only reads
    a direct Principled BSDF, so it exported 31 bare materials + 0 images.
    Fix (export copy only, original untouched): add a Principled BSDF,
    feed its Base Color from the composited color that feeds 'DAZ Diffuse'
    (usually a LIE group's Color output), feed Normal from the Bump node
    that feeds 'DAZ Diffuse', set scalar roughness/metallic/alpha by class,
    and rewire Material Output Surface to the Principled. The old DAZ
    groups stay in the tree, unconnected — harmless, and the LIE groups
    + their TEX_IMAGEs stay wired so the exporter embeds them.
    Returns True if converted, False if already Principled. Materials
    with no color texture at all (transparent shells) still get a
    Principled node with a plain base color + class alpha."""
    if mat is None or not mat.use_nodes:
        return False
    nt = mat.node_tree
    for n in nt.nodes:
        if n.type == 'BSDF_PRINCIPLED':
            return False
    diffuse = None
    for n in nt.nodes:
        if n.type == 'GROUP' and n.node_tree and \
                n.node_tree.name.startswith('DAZ Diffuse'):
            diffuse = n
            break
    color_src, normal_src = None, None
    if diffuse is not None:
        color_src = _follow_color(nt, diffuse, 'Color')
        normal_src = _follow_normal(nt, diffuse, 'Normal')
    if color_src is None:
        # fallback: a LIE group at material level, else a base texture
        for n in nt.nodes:
            if n.type == 'GROUP' and n.node_tree and \
                    n.node_tree.name.startswith('LIE'):
                color_src = (n, 'Color')
                break
        if color_src is None:
            for n in nt.nodes:
                if n.type == 'TEX_IMAGE' and n.image and \
                        (n.image.name.endswith('_B') or
                         n.image.name.endswith('_D') or
                         'Base' in n.image.name):
                    color_src = (n, 'Color')
                    break
    rough, metal, alpha = _class_params(mat.name)
    bsdf = nt.nodes.new('ShaderNodeBsdfPrincipled')
    bsdf.location = (300, 0)
    color_note = ''
    if color_src is not None:
        nt.links.new(color_src[0].outputs[color_src[1]],
                     bsdf.inputs['Base Color'])
        color_note = color_src[0].name
    elif 'lash' in mat.name.lower() and os.path.exists(LASH_RGBA):
        # Eyelashes: the DAZ texture is white strands on black (luminance
        # drives transparency). The prebuilt RGBA PNG (black strands,
        # alpha = luminance) is wired instead so the exporter embeds a
        # real alpha channel; Alpha 0.999 forces alphaMode BLEND.
        img = bpy.data.images.load(LASH_RGBA)
        tex = nt.nodes.new('ShaderNodeTexImage')
        tex.image = img
        tex.location = (-300, 0)
        nt.links.new(tex.outputs['Color'], bsdf.inputs['Base Color'])
        bsdf.inputs['Alpha'].default_value = 0.999
        color_note = 'kiriko_eyelashes_rgba.png (black strands, alpha=lum)'
    else:
        # No texture at all (Cornea, EyeMoisture-5, eyebrow Layer1/2):
        # any lone texture in the tree (eyelash alpha mask), else the
        # DAZ Diffuse Color default, else white — with the class alpha so
        # the transparent shells stay transparent.
        lone_tex = next((n for n in nt.nodes
                         if n.type == 'TEX_IMAGE' and n.image), None)
        if lone_tex is not None:
            nt.links.new(lone_tex.outputs['Color'],
                         bsdf.inputs['Base Color'])
            color_note = lone_tex.name + ' (lone tex)'
        else:
            base = (1.0, 1.0, 1.0)
            if diffuse is not None and 'Color' in diffuse.inputs and \
                    not diffuse.inputs['Color'].links:
                try:
                    base = tuple(diffuse.inputs['Color'].default_value)[:3]
                except Exception:
                    pass
            bsdf.inputs['Base Color'].default_value = base + (1.0,)
            color_note = 'default %s' % (base,)
    if normal_src is not None:
        nt.links.new(normal_src[0].outputs[normal_src[1]],
                     bsdf.inputs['Normal'])
    bsdf.inputs['Roughness'].default_value = rough
    bsdf.inputs['Metallic'].default_value = metal
    # real roughness / metallic maps when the DAZ file ships them
    # (Panty_Roughness, Panty_Metallic, Kiriko_Base_M) — these override
    # the class scalars above
    for n in nt.nodes:
        if n.type == 'TEX_IMAGE' and n.image:
            nm = n.image.name
            if 'Roughness' in nm:
                nt.links.new(n.outputs['Color'],
                             bsdf.inputs['Roughness'])
            elif 'Metallic' in nm or nm.endswith('_M'):
                nt.links.new(n.outputs['Color'],
                             bsdf.inputs['Metallic'])
    if alpha < 1.0:
        bsdf.inputs['Alpha'].default_value = alpha
    out = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
    if out is not None:
        for l in list(out.inputs['Surface'].links):
            nt.links.remove(l)
        nt.links.new(bsdf.outputs['BSDF'], out.inputs['Surface'])
    log.append((mat.name, 'CONVERTED color=' + color_note +
                ' normal=' + (normal_src[0].name if normal_src else 'none') +
                ' rough=%.2f metal=%.2f alpha=%.2f' % (rough, metal, alpha)))
    return True

for job in jobs:
    model = job['model']
    src = job['blend']
    work = os.path.join(outdir, model + '_work.blend')
    glb = os.path.join(outdir, job['glb_name'])
    report = {'model': model, 'src': src, 'src_size': os.path.getsize(src),
              'work_blend': work, 'glb': glb, 'resolved': {}, 'missing': [],
              'masks': [], 'shape_keys': [], 'exported': None}
    print('EXPORT_OPEN', model, src, flush=True)
    shutil.copyfile(src, work)
    bpy.ops.wm.open_mainfile(filepath=work)
    # render-safe scene settings (export copy only): DAZ originals store
    # Cycles device=GPU, denoiser=2 (invalid in 5.2) and use_compositing=
    # True; the compositor inits the GPU/EGL backend at render start and
    # aborts with "Couldn't open libEGL.so.1" on this GPU-less box
    # (bisected 2026-11-06). The compositor tree is empty, so disabling
    # it changes nothing visually. Stored here so the work blend renders.
    try:
        bpy.context.scene.cycles.device = 'CPU'
        bpy.context.scene.cycles.denoiser = 'OPENIMAGEDENOISE'
    except Exception:
        pass
    bpy.context.scene.render.use_compositing = False
    bpy.context.scene.render.use_sequencer = False
    # resolve character meshes + armatures
    char_obs, arm_obs = [], []
    for n in job['char_meshes']:
        o, how = resolve(n)
        if o is None:
            report['missing'].append(('mesh', n))
            print('EXPORT_MISSING mesh', n, flush=True)
        else:
            report['resolved'][n] = (o.name, how)
            char_obs.append(o)
    for n in job['armatures']:
        o = bpy.data.objects.get(n)
        if o is None:
            report['missing'].append(('armature', n))
            print('EXPORT_MISSING armature', n, flush=True)
        else:
            report['resolved'][n] = (o.name, 'exact')
            arm_obs.append(o)
    if not char_obs or not arm_obs:
        report['exported'] = 'FAILED: no character meshes or no armatures resolved'
        with open(os.path.join(outdir, model + '_export.json'), 'w') as f:
            json.dump(report, f, indent=1)
        print('EXPORT_FAILED', model, report['exported'], flush=True)
        continue
    # hide everything not character/armature
    keep = set(char_obs) | set(arm_obs)
    for o in bpy.data.objects:
        if o not in keep:
            o.hide_render = True
    # FORCE the keep set render-visible: originals can hide their own deform
    # rig from render (Kiriko 'Kiriko' Genesis armature had hide_render=True)
    # and the glTF exporter then drops its skin entirely (2026-11-06).
    # ALSO clear the view-layer-local hide: the Daz importer called
    # hide_set(True) on Genesis, which leaves hide_viewport=False but
    # hide_get()=True / visible_get()=False — and the exporter skips
    # invisible objects entirely (no node, no skin) even when selected
    # (proven 2026-11-06 02:02 UTC: min export of mesh+Genesis yielded
    # mesh only, 0 skins, while Rigify visible_get()=True exported fine).
    for o in keep:
        o.hide_render = False
        try:
            o.hide_set(False)
        except Exception:
            pass
    # convert DAZ-group materials to Principled (Kiriko: 31 bare materials,
    # 0 images in the GLB before this step — see convert_daz_material)
    report['materials_converted'] = []
    seen_mats = set()
    for o in char_obs:
        if o.type != 'MESH':
            continue
        for slot in o.material_slots:
            m = slot.material
            if m is not None and m.name not in seen_mats:
                seen_mats.add(m.name)
                convert_daz_material(m, report['materials_converted'])
    # masks + shape keys on character meshes
    for o in char_obs:
        if o.type != 'MESH':
            continue
        report['masks'].extend(delete_masked_verts(o, []))
        prune_shape_keys(o, report['shape_keys'])
    # relink missing (non-packed) images to tex dirs
    relinked, still_missing = [], []
    for im in bpy.data.images:
        if im.has_data or not im.filepath:
            continue
        base = os.path.basename(im.filepath)
        hit = False
        for d in job.get('tex_dirs', []):
            cand = os.path.join(d, base)
            if os.path.isfile(cand):
                im.filepath = cand
                relinked.append(base)
                hit = True
                break
        if not hit:
            still_missing.append(base)
    report['textures_relinked'] = relinked
    report['textures_still_missing'] = still_missing
    # select + export (first make sure every char/arm object is actually
    # in this view layer: originals can keep hair/clothing in EXCLUDED
    # collections, and select_set raises RuntimeError for those —
    # Adri 'Hair 1' crashed the export here, 2026-11-06 01:33 UTC)
    vl_objects = bpy.context.view_layer.objects
    for o in char_obs + arm_obs:
        if o.name not in vl_objects:
            bpy.context.scene.collection.objects.link(o)
    bpy.ops.object.select_all(action='DESELECT')
    for o in char_obs + arm_obs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = arm_obs[0]
    bpy.context.scene.frame_set(1)
    bpy.ops.export_scene.gltf(
        filepath=glb, export_format='GLB',
        export_materials='EXPORT', export_image_format='AUTO',
        export_texcoords=True, export_normals=True, export_tangents=False,
        export_animations=True, export_frame_range=True, export_force_sampling=True,
        export_skins=True, export_morph=True, export_morph_normal=True,
        export_morph_tangent=False, use_selection=True, export_yup=True)
    bpy.ops.wm.save_mainfile(filepath=work)
    report['exported'] = {'glb_size': os.path.getsize(glb)}
    with open(os.path.join(outdir, model + '_export.json'), 'w') as f:
        json.dump(report, f, indent=1)
    print('EXPORT_DONE', model, 'glb_bytes:', os.path.getsize(glb),
          'masks:', report['masks'],
          'shape_keys:', [(s[0], len(s[2]), len(s[3])) for s in report['shape_keys']],
          'tex_missing:', still_missing, flush=True)
print('EXPORT_ALL_DONE', flush=True)
