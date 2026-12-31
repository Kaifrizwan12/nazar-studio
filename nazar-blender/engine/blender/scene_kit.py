"""scene_kit.py: small helpers for product scenes, used INSIDE Blender (4.2 to 5.x). Data calls only, no bpy.ops except the render itself.

    import sys; sys.path.insert(0, ".../nazar-blender/engine/blender"); import scene_kit as k
    s = k.clean(unit_mm=1000)                       # empty scene; 1 unit = unit_mm millimetres
    k.card(s, "key", (0, -2, 2), (0, 0, 0), size=(1, 1), watts=50)      # area lamp aimed at a point, in its own light group
    k.camera(s, (0, -4, 1), (0, 0, 0), focal=100, f=11, focus=(0, 0, 0))
    k.check(s)                                      # raises on a lamp without a group, an empty link collection, unlinked inputs
    k.render(s, "out.exr", 600, 400, samples=64)    # multilayer EXR: beauty and one layer per light group"""
import math, os
import bpy
from mathutils import Matrix, Vector

UNIT = "nazar_unit_mm"

def clean(unit_mm=1000.0):
    bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; s.render.engine = "CYCLES"; s.cycles.device = "CPU"
    s.unit_settings.system = "METRIC"; s.unit_settings.scale_length = unit_mm / 1000.0; s[UNIT] = float(unit_mm)
    s.world = bpy.data.worlds.new("World"); world(s, (0, 0, 0)); return s

def world(s, colour, strength=1.0, group="world"):
    w = s.world; w.use_nodes = True; b = next(n for n in w.node_tree.nodes if n.type == "BACKGROUND"); b.inputs[0].default_value = (*colour, 1); b.inputs[1].default_value = strength; to_group(s, w, group)

def to_group(s, thing, name):
    v = s.view_layers[0]
    if name not in [g.name for g in v.lightgroups]: v.lightgroups.add(name=name)
    thing.lightgroup = name

def aim(o, at):
    """look at a point with the picture upright: world Z is up, and world Y when looking straight down or up (Blender's own tracking turns that case by 180 degrees)"""
    d = (Vector(at) - o.location).normalized(); side = d.cross(Vector((0, 0, 1)) if abs(d.z) < .9999 else Vector((0, 1, 0))).normalized(); up = side.cross(d)
    o.rotation_euler = Matrix((side, up, -d)).transposed().to_euler()

def card(s, name, loc, at, size=(1, 1), watts=10.0, colour=(1, 1, 1), group=None):
    d = bpy.data.lights.new(name, "AREA"); d.shape = "RECTANGLE"; d.size, d.size_y = size; d.energy = watts; d.color = colour
    o = bpy.data.objects.new(name, d); o.location = loc; aim(o, at); s.collection.objects.link(o); to_group(s, o, group or name); return o

def only(lamp, objects):
    """the lamp lights these objects only; refuses an empty list, because an empty collection means 'everything' or 'nothing' by version"""
    objects = list(objects)
    if not objects: raise ValueError("%s would be linked to nothing" % lamp.name)
    c = bpy.data.collections.new("only_" + lamp.name)
    for o in objects: c.objects.link(o)
    lamp.light_linking.receiver_collection = c; return len(objects)

def camera(s, loc, at, focal=85.0, f=11.0, focus=None, sensor=36.0, shift=(0, 0)):
    d = bpy.data.cameras.new("camera"); o = bpy.data.objects.new("camera", d); o.location = loc; aim(o, at); s.collection.objects.link(o); s.camera = o
    d.lens, d.sensor_width, d.sensor_fit, (d.shift_x, d.shift_y) = focal, sensor, "HORIZONTAL", shift
    d.clip_start, d.clip_end = 1.0 / s[UNIT], 1e6 / s[UNIT]
    if f:
        d.dof.use_dof = True; q = Vector(focus if focus is not None else at); d.dof.focus_distance = (o.matrix_basis.inverted() @ q).z * -1
        d.dof.aperture_fstop = f * s[UNIT] / 1000.0        # Cycles sizes the opening as if 1 unit were 1 m
    return o

def mesh(s, name, V, F, material=None, smooth=False):
    m = bpy.data.meshes.new(name); m.from_pydata([tuple(v) for v in V], [], [tuple(f) for f in F]); m.validate(); m.update()
    m.polygons.foreach_set("use_smooth", [smooth] * len(m.polygons)); o = bpy.data.objects.new(name, m); s.collection.objects.link(o)
    if material: m.materials.append(material)
    return o

def principled(name, colour=(.8, .8, .8), **inputs):
    """inputs by their name in the node, spaces as underscores: principled('steel', (.6, .6, .6), Metallic=1, Roughness=.2)"""
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*colour, 1)
    for k, v in inputs.items(): b.inputs[k.replace("_", " ")].default_value = v          # an unknown name raises, on purpose
    return m

def emission(name, colour=(1, 1, 1), strength=1.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); e = t.nodes.new("ShaderNodeEmission"); o = t.nodes.new("ShaderNodeOutputMaterial")
    e.inputs[0].default_value = (*colour, 1); e.inputs[1].default_value = strength; t.links.new(e.outputs[0], o.inputs[0]); return m

def glass(name, ior=1.5, roughness=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); g = t.nodes.new("ShaderNodeBsdfGlass"); o = t.nodes.new("ShaderNodeOutputMaterial")
    g.inputs["IOR"].default_value = ior; g.inputs["Roughness"].default_value = roughness; t.links.new(g.outputs[0], o.inputs[0]); return m

def as_lists(o):
    """evaluated object -> (V, F) in world space, for mesh_check.py"""
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); r = [tuple(e.matrix_world @ v.co) for v in m.vertices], [tuple(p.vertices) for p in m.polygons]; e.to_mesh_clear(); return r

def check(s):
    bad = []; known = {g.name for g in s.view_layers[0].lightgroups}
    if s.camera is None: bad.append("no camera")
    for o in s.objects:
        if o.hide_render: continue
        if o.type == "LIGHT" and o.lightgroup not in known: bad.append("lamp %s is in no light group" % o.name)
        c = o.light_linking.receiver_collection
        if c is not None and not c.all_objects: bad.append("%s is linked to an empty collection" % o.name)
        if o.type == "MESH" and not o.data.polygons and not o.modifiers: bad.append("%s has no faces" % o.name)
    if bad: raise RuntimeError("; ".join(bad))
    return True

def render(s, path, w, h, samples=64, seed=0, denoise=False, bounces=12):
    r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_file_extension = False; r.filepath = os.path.abspath(path); c = s.cycles
    if hasattr(r.image_settings, "media_type"): r.image_settings.media_type = "MULTI_LAYER_IMAGE"        # 5.x asks for this first
    r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "32"
    c.samples, c.seed, c.use_denoising, c.use_adaptive_sampling, c.max_bounces = samples, seed, denoise, False, bounces; c.transmission_bounces = c.glossy_bounces = bounces
    if os.path.exists(r.filepath): os.replace(r.filepath, r.filepath + ".old")
    bpy.ops.render.render(write_still=True)
    if not os.path.exists(r.filepath): raise RuntimeError("no picture was written: " + r.filepath)
    return r.filepath
