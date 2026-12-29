import bpy, sys, json, os, math, urllib.request, numpy as np
from mathutils import Vector
os.makedirs('out', exist_ok=True); os.makedirs('m', exist_ok=True)
for it in json.load(open('parts.json')):
    try:
        f = 'm/' + it['n'] + '.glb'; urllib.request.urlretrieve('https://huggingface.co/datasets/allenai/objaverse/resolve/main/' + it['p'], f)
        bpy.ops.wm.read_factory_settings(use_empty=True); S = bpy.context.scene; bpy.ops.import_scene.gltf(filepath=f); bpy.context.view_layer.update(); lo, hi = np.full(3, 1e9), np.full(3, -1e9); ME = [o for o in S.objects if o.type == 'MESH']
        for o in ME:
            q = np.empty(len(o.data.vertices) * 3, np.float32); o.data.vertices.foreach_get('co', q); M = np.array(o.matrix_world); q = q.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; a, b = q.min(0), q.max(0); lo, hi = np.minimum(lo, a), np.maximum(hi, b)
            if len(ME) < 40: print('  ', o.name, len(o.data.polygons), [m.name if m else None for m in o.data.materials], a.round(2), b.round(2))
        c = Vector(((lo + hi) / 2).tolist()); z = float((hi - lo).max()); print(it['n'], len(ME), 'size', (hi - lo).round(3))
        S.render.engine = 'CYCLES'; S.cycles.samples = 24; S.cycles.use_denoising = True; S.render.resolution_x = S.render.resolution_y = 300; S.view_settings.view_transform = 'Khronos PBR Neutral'
        w = bpy.data.worlds.new('w'); S.world = w; w.use_nodes = True; bg = next((n for n in w.node_tree.nodes if n.type == 'BACKGROUND'), None) or w.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (.5, .5, .55, 1); bg.inputs[1].default_value = .8
        sun = bpy.data.lights.new('s', 'SUN'); sun.energy = 4; so = bpy.data.objects.new('s', sun); S.collection.objects.link(so)
        cd = bpy.data.cameras.new('c'); cd.type = 'ORTHO'; cd.ortho_scale = z * 1.08; cd.clip_end = z * 100; cd.clip_start = z * .01; co = bpy.data.objects.new('c', cd); S.collection.objects.link(co); S.camera = co
        for i, (yaw, el) in enumerate(((0, 0), (90, 0), (180, 0), (0, 90))):
            a, e = math.radians(yaw), math.radians(el); d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))); co.location = c + d * z * 5; co.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler(); so.rotation_euler = (-(d + Vector((-.4, .1, .7)))).to_track_quat('-Z', 'Y').to_euler(); S.render.filepath = os.path.abspath(f"out/{it['n']}_{i}.png"); bpy.ops.render.render(write_still=True)
    except Exception as ex: print(it['n'], 'ERR', ex)
