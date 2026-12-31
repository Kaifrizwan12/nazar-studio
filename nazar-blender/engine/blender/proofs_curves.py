"""proofs_curves.py: text, SVG, curve bevels, fields, scatter, instances, fog, files in and out. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_curves.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mesh_check import box, report, volume
from mathutils.bvhtree import BVHTree
from mathutils import Euler, Vector
FONT = os.path.normpath(os.path.join(HERE, "..", "..", "..", "nazar-core", "engine", "fonts", "SpaceGrotesk-Regular.ttf"))

def outline(s, kind, pts, cyclic=True, name="c", dim="2D"):
    d = bpy.data.curves.new(name, "CURVE"); d.dimensions = dim
    for P in (pts if isinstance(pts[0][0], (tuple, list)) else [pts]):
        q = d.splines.new("POLY"); q.points.add(len(P) - 1); [setattr(a, "co", (*b[:2], b[2] if len(b) > 2 else 0, 1)) for a, b in zip(q.points, P)]; q.use_cyclic_u = cyclic
    o = bpy.data.objects.new(name, d); s.collection.objects.link(o); return o
def square(a, x=0, y=0): a /= 2; return [(x - a, y - a), (x + a, y - a), (x + a, y + a), (x - a, y + a)]
def pts(o): return np.array(k.as_lists(o)[0])

def kerning():
    """does Blender's text use the font's own pair values? A-V in Space Grotesk: A is 630 wide, the pair is -52 (of 1000), read with fontTools. And does kerning = 40 x pair / width put it right?"""
    if not os.path.exists(FONT): return dict(error="font missing: " + FONT, holds=None)
    def left(word, kern=0):
        s = k.clean(); d = bpy.data.curves.new("t", "FONT"); d.font = bpy.data.fonts.load(FONT); d.body = word; d.size = 1; d.body_format[0].kerning = kern; o = bpy.data.objects.new("t", d); s.collection.objects.link(o); P = pts(o)
        return P
    right = lambda w, kern=0: float(left(w, kern)[:, 0].max()); ink = float(np.ptp(left("A")[:, 0])); step = lambda kern: right("AV", kern) - right("V"); unit = ink / 580
    r = dict(step_with_kerning_0=step(0) / unit, step_with_formula=step(40 * -52 / 630) / unit, width_of_A=630, width_plus_pair=630 - 52); r["holds"] = abs(r["step_with_kerning_0"] - 630) < 3 and abs(r["step_with_formula"] - 578) < 3; return r

def svg_size():
    """a 10 mm square written in five ways: how big does it arrive?"""
    r = {}
    for n, head, side in (("mm + viewBox", 'width="10mm" height="10mm" viewBox="0 0 10 10"', 10), ("px only", 'width="37.795" height="37.795"', 37.795), ("pt numbers, no unit", 'width="28.346" height="28.346"', 28.346), ("cm + viewBox", 'width="1cm" height="1cm" viewBox="0 0 10 10"', 10), ("in + viewBox", 'width="0.3937in" height="0.3937in" viewBox="0 0 10 10"', 10), ("viewBox only", 'viewBox="0 0 10 10"', 10)):
        s = k.clean(); f = path("sq.svg"); open(f, "w").write('<svg xmlns="http://www.w3.org/2000/svg" %s><path d="M0 0H%gV%gH0Z" fill="#000"/></svg>' % (head, side, side)); bpy.ops.import_curve.svg(filepath=f); o = [x for x in s.objects if x.type == "CURVE"]; r[n] = float(max(max(x.dimensions[:2]) for x in o)) * 1000 if o else None
    r["holds"] = abs(r["mm + viewBox"] - 10) < .01 and abs(r["px only"] - 10.667) < .01 and abs(r["pt numbers, no unit"] - 8) < .01; return r

def curve_bevel():
    """20 mm square curve with a 1 mm round bevel: how wide and thick is it, with offset 0 and -1? and how many sides has a round tube: 4 (b + 1) or 2 b + 4 at bevel resolution b?"""
    r = {}
    for off in (0, -1):
        s = k.clean(1); o = outline(s, 0, square(20)); d = o.data; d.fill_mode = "BOTH"; d.extrude, d.bevel_depth, d.bevel_resolution, d.offset = 2, 1, 3, off; P = pts(o); r["offset %d" % off] = dict(width=float(np.ptp(P[:, 0])), thickness=float(np.ptp(P[:, 2])))
    for b in (0, 3, 11): s = k.clean(); o = outline(s, 0, [(0, 0, 0), (5, 0, 0)], False, dim="3D"); o.data.fill_mode = "FULL"; o.data.bevel_depth, o.data.bevel_resolution = .1, b; r["sides at resolution %d" % b] = len(pts(o)) // 2
    r["holds"] = abs(r["offset 0"]["width"] - 22) < .01 and abs(r["offset -1"]["width"] - 20) < .01 and abs(r["offset 0"]["thickness"] - 6) < .01 and [r["sides at resolution %d" % b] for b in (0, 3, 11)] == [4, 10, 26]
    s = k.clean(); o = outline(s, 0, [(0, 0, 0), (5, 0, 0)], False, dim="3D"); o.data.fill_mode = "FULL"; o.data.extrude, o.data.bevel_depth, o.data.bevel_resolution = .2, .1, 3; r["points round the section with extrude, resolution 3"] = len(pts(o)) // 2; return r

def crossing_outlines():
    """two squares that overlap, in one filled 2D curve: is the overlap filled, and is the extruded body closed?"""
    r = {}
    for n, P in (("side by side", [square(1), square(1, 3)]), ("overlapping", [square(1), square(1, .5, .5)]), ("one inside", [square(2), square(1)])):
        s = k.clean(); o = outline(s, 0, P); o.data.fill_mode = "BOTH"; V, F = k.as_lists(o); a = sum(abs(volume([(*V[i][:2], 1) for i in f] + [(0, 0, 0)], [tuple(range(len(f)))])) * 3 for f in F); r[n] = float(a); o.data.extrude = .1
        V, F = k.as_lists(o); W = {}; ids = [W.setdefault(tuple(round(c, 5) for c in v), len(W)) for v in V]; q = report(list(W), [tuple(dict.fromkeys(ids[i] for i in f)) for f in F]); r[n + ", extruded"] = dict(open=q["open_edges"], many=q["many_faced_edges"], volume=q["volume"])
    r["union_would_be"] = 1.75; r["holds"] = abs(r["side by side"] - 2) < 1e-3 and abs(r["one inside"] - 3) < 1e-3 and abs(r["overlapping"] - 1.75) > .05; return r

def tree():
    g = bpy.data.node_groups.new("g", "GeometryNodeTree"); I = g.interface.new_socket; I("Geometry", in_out="INPUT", socket_type="NodeSocketGeometry"); I("Geometry", in_out="OUTPUT", socket_type="NodeSocketGeometry"); N = g.nodes.new; return g, N("NodeGroupInput"), N("NodeGroupOutput"), N, g.links.new

def capture_first():
    """offset x by x, then offset z by x: does the second step see the moved x unless it is captured first?"""
    r = {}
    for cap in (False, True):
        s = k.clean(); o = k.mesh(s, "m", [(0, 0, 0), (1, 0, 0), (1, 1, 0), (0, 1, 0)], [(0, 1, 2, 3)]); g, i, out, N, L = tree(); p = N("GeometryNodeInputPosition"); x = N("ShaderNodeSeparateXYZ"); L(p.outputs[0], x.inputs[0]); a, b = N("GeometryNodeSetPosition"), N("GeometryNodeSetPosition"); c1, c2 = N("ShaderNodeCombineXYZ"), N("ShaderNodeCombineXYZ"); geo, val = i.outputs[0], x.outputs[0]
        if cap: q = N("GeometryNodeCaptureAttribute"); q.capture_items.new("FLOAT", "v"); L(geo, q.inputs[0]); L(val, q.inputs[1]); geo, val = q.outputs[0], q.outputs[1]
        L(x.outputs[0], c1.inputs["X"]); L(val, c2.inputs["Z"]); L(geo, a.inputs["Geometry"]); L(c1.outputs[0], a.inputs["Offset"]); L(a.outputs[0], b.inputs["Geometry"]); L(c2.outputs[0], b.inputs["Offset"]); L(b.outputs[0], out.inputs[0]); m = o.modifiers.new("g", "NODES"); m.node_group = g; r["captured" if cap else "not captured"] = float(pts(o)[:, 2].max())
    r["holds"] = abs(r["not captured"] - 2) < 1e-6 and abs(r["captured"] - 1) < 1e-6; return r

def even_spacing():
    """points on an uneven curve: gaps when taken at equal steps of the control points, against Curve to Points"""
    s = k.clean(); P = [(0, 0, 0), (.1, 0, 0), (.3, .2, 0), (2, .3, 0), (2.1, 1.5, 0), (4, 2, 0)]; o = outline(s, 0, P, False, dim="3D"); g, i, out, N, L = tree(); c = N("GeometryNodeCurveToPoints"); c.mode = "COUNT"; c.inputs["Count"].default_value = 21; v = N("GeometryNodePointsToVertices"); L(i.outputs[0], c.inputs[0]); L(c.outputs[0], v.inputs[0]); L(v.outputs[0], out.inputs[0]); m = o.modifiers.new("g", "NODES"); m.node_group = g
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); g_ = e.evaluated_geometry(); Q = np.array([x.co for x in g_.mesh.vertices]); Pn = np.array(P); t = np.linspace(0, len(P) - 1, 21); raw = np.stack([np.interp(t, range(len(P)), Pn[:, a]) for a in range(3)], -1); gap = lambda A: np.linalg.norm(np.diff(A, axis=0), axis=1)
    a, b = gap(Q), gap(raw); return dict(curve_to_points=[float(a.min()), float(a.max())], equal_steps_of_the_points=[float(b.min()), float(b.max())], holds=float(np.median(a) and a.max() / np.median(a)) < 1.05 and b.max() / b.min() > 5)

def scatter(d, dens, item=None, tilt=False, seed=0):
    s = k.clean(); o = plate(s, "p", 1, 0, None); g, i, out, N, L = tree(); p = N("GeometryNodeDistributePointsOnFaces"); p.distribute_method = "POISSON"; p.inputs["Distance Min"].default_value = d; p.inputs["Density Max"].default_value = dens; p.inputs["Seed"].default_value = seed; v = N("GeometryNodePointsToVertices"); L(i.outputs[0], p.inputs["Mesh"]); L(p.outputs["Points"], v.inputs[0]); L(v.outputs[0], out.inputs[0]); m = o.modifiers.new("g", "NODES"); m.node_group = g; return pts(o)

def poisson():
    """how many points does the Poisson scatter keep on 1 x 1 at distance 0.02, by Density Max? and do boxes 0.02 wide and 0.06 long, tilted at random, still cross?"""
    d = .02; r = {}
    for c in (.35, 1.15, 3, 10, 30): P = scatter(d, c / d ** 2); r["density %g / d2" % c] = dict(points=len(P), kept_x_d2=len(P) * d * d)
    P = scatter(d, 10 / d ** 2); T = BVHTree; rng = np.random.default_rng(1); near = np.linalg.norm(P[:, None] - P[None], axis=2) + 9 * np.eye(len(P)); r["smallest_gap"] = float(near.min()); n = 0; Q = P[(abs(P[:, 0]) < .25) & (abs(P[:, 1]) < .25)]
    V, F = box((-.0099, -.0099, -.03), (.0099, .0099, .03)); B = []
    for p in Q: m = Euler(tuple(rng.uniform(0, 6.28, 3))).to_matrix(); B.append(T.FromPolygons([m @ Vector(v) + Vector(p) for v in V], F))
    hit = {a for a in range(len(B)) for b in range(len(B)) if a != b and np.linalg.norm(Q[a] - Q[b]) < .07 and B[a].overlap(B[b])}; r["tilted_boxes_that_cross_a_neighbour"] = len(hit) / len(B)
    r["holds"] = abs(r["density 10 / d2"]["kept_x_d2"] - .6) < .04 and abs(r["density 1.15 / d2"]["kept_x_d2"] - .41) < .04 and r["smallest_gap"] >= d * .999 and r["tilted_boxes_that_cross_a_neighbour"] > .3; return r

def instances():
    """2,000 copies of a 20,000 face ring on a plate, by nodes: instances, realized, and instances inside instances. Memory and seconds"""
    r = {}
    for kind, n in (("instances", 2000), ("nested one level", 2000), ("realized", 200)):
        s = k.clean(); m0 = peak_mb(); t = time.time(); ring = ball(s, "ring", .004, n=100); ring.hide_render = True; o = plate(s, "p", 1, 0, k.principled("m")); g, i, out, N, L = tree(); D = N("GeometryNodeDistributePointsOnFaces"); D.inputs["Density"].default_value = n if kind != "nested one level" else n / 20; q = N("GeometryNodeInstanceOnPoints"); O = N("GeometryNodeObjectInfo"); O.inputs["Object"].default_value = ring; O.inputs["As Instance"].default_value = True
        src = O.outputs["Geometry"]
        if kind == "nested one level": l = N("GeometryNodeMeshLine"); l.inputs["Count"].default_value = 20; l.inputs["Offset"].default_value = (.01, 0, 0); q2 = N("GeometryNodeInstanceOnPoints"); L(l.outputs[0], q2.inputs["Points"]); L(src, q2.inputs["Instance"]); src = q2.outputs[0]
        L(i.outputs[0], D.inputs["Mesh"]); L(D.outputs["Points"], q.inputs["Points"]); L(src, q.inputs["Instance"]); last = q.outputs[0]
        if kind == "realized": R = N("GeometryNodeRealizeInstances"); L(last, R.inputs[0]); last = R.outputs[0]
        L(last, out.inputs[0]); m = o.modifiers.new("g", "NODES"); m.node_group = g; k.card(s, "key", (0, -2, 3), (0, 0, 0), (1, 1), 80); k.camera(s, (0, 0, 2), (0, 0, 0), 60, None); grey(s, "inst", 150, 150, 4); r["%s, %d copies" % (kind, n)] = dict(peak_mb_above_before=peak_mb() - m0, seconds=time.time() - t)
    a, b, c = r.values(); r["holds"] = c["peak_mb_above_before"] / 200 > 10 * max(a["peak_mb_above_before"], 1) / 2000; return r

def instance_colour():
    """a random colour stored on the instances: does the shader get one value per copy, with the Attribute node set to Instancer?"""
    r = {}
    for kind in ("INSTANCER", "GEOMETRY"):
        s = k.clean(); m = k.emission("e"); t = m.node_tree; a = t.nodes.new("ShaderNodeAttribute"); a.attribute_type, a.attribute_name = kind, "tint"; t.links.new(a.outputs["Fac"], node(m, "EMISSION").inputs[1]); b = plate(s, "b", .3, 0, m); b.hide_render = True; o = plate(s, "p", 4, 0, None, n=3); g, i, out, N, L = tree(); q = N("GeometryNodeInstanceOnPoints"); O = N("GeometryNodeObjectInfo"); O.inputs["Object"].default_value = b; O.inputs["As Instance"].default_value = True; S = N("GeometryNodeStoreNamedAttribute"); S.data_type, S.domain = "FLOAT", "INSTANCE"; S.inputs["Name"].default_value = "tint"; R = N("FunctionNodeRandomValue"); R.data_type = "FLOAT"
        L(i.outputs[0], q.inputs["Points"]); L(O.outputs["Geometry"], q.inputs["Instance"]); L(q.outputs[0], S.inputs["Geometry"]); L(next(x for x in R.outputs if x.enabled), next(x for x in S.inputs if x.name == "Value" and x.enabled)); L(S.outputs[0], out.inputs[0]); mo = o.modifiers.new("g", "NODES"); mo.node_group = g; c = k.camera(s, (0, 0, 9), (0, 0, 0), 60, None); c.data.type = "ORTHO"; c.data.ortho_scale = 4.4; g_ = grey(s, "tint", 176, 176, 4); at = [int(88 + 40 * (x - 1.5) * 4 / 3) for x in range(4)]; r[kind] = sorted({round(float(g_[y, x]), 3) for y in at for x in at})
    r["holds"] = len(r["INSTANCER"]) >= 14; return r

def fog():
    """a 1 m box of absorbing fog in front of a white plate: light left at density 0.105, 0.693 and 3 per metre. Then a scaled box, and fog in the World with a sun and a grey sky"""
    r = {}
    def vol_mat(d): m = bpy.data.materials.new("fog"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); v = new(t, "ShaderNodeVolumePrincipled", Density=d); v.inputs["Color"].default_value = (0, 0, 0, 1); o = t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(v.outputs[0], o.inputs["Volume"]); return m
    for d, scale in ((.105, 1), (.693, 1), (3, 1), (.693, 3)):
        s = k.clean(); plate(s, "p", 6, -4, k.emission("e")); b = k.mesh(s, "box", *box((-1, -1, -.5), (1, 1, .5)), vol_mat(d)); b.scale.z = scale; k.camera(s, (0, 0, 6), (0, 0, 0), 100, None); r["density %g, box %d m deep%s" % (d, scale, " by object scale" if scale > 1 else "")] = float(grey(s, "fog", 32, 32, 512)[12:20, 12:20].mean())
    for w in (0, 1):
        s = k.clean(); plate(s, "p", 4, 0, k.principled("p", (.5,) * 3)); k.world(s, (.2,) * 3); d = bpy.data.lights.new("sun", "SUN"); d.energy = 3; o = bpy.data.objects.new("sun", d); s.collection.objects.link(o); k.to_group(s, o, "sun"); k.camera(s, (0, 0, 3), (0, 0, 0), 60, None)
        if w: t = s.world.node_tree; v = new(t, "ShaderNodeVolumePrincipled", Density=.01); t.links.new(v.outputs[0], node(s.world, "OUTPUT_WORLD").inputs["Volume"])
        c = shoot(s, "wfog", 32, 32, 64); r["world fog" if w else "no world fog"] = dict(all=float(rgb(c).mean()), sun=float(rgb(c, "Combined_sun").mean()), sky=float(rgb(c, "Combined_world").mean()))
    v = list(r.values()); r["expected"] = [.9, .5, .05, "0.125 if density counts per metre of the real path, 0.5 if it follows the object"]; r["holds"] = abs(v[0] - .9) < .02 and abs(v[1] - .5) < .02 and abs(v[2] - .05) < .01 and r["world fog"]["all"] < .02 * r["no world fog"]["all"]; return r

def files_in_out():
    """a 10 mm cube in a metre scene and in a millimetre scene, sent out and back as STL (plain, with Scene Unit), OBJ, PLY and glTF: size after import. And what is left of a noise material in glTF?"""
    r = {}
    def back(unit, fmt, **o):
        s = k.clean(unit); a = 10 / unit; k.mesh(s, "c", *box((0, 0, 0), (a, a, a)), k.principled("m")); f = path("cube." + fmt)
        if fmt == "glb": bpy.ops.export_scene.gltf(filepath=f)
        else: getattr(bpy.ops.wm, fmt + "_export")(filepath=f, **o)
        k.clean(unit); 
        if fmt == "glb": bpy.ops.import_scene.gltf(filepath=f)
        else: getattr(bpy.ops.wm, fmt + "_import")(filepath=f)
        return float(next(x for x in bpy.context.scene.objects if x.type == "MESH").dimensions.x)
    for u in (1000, 1):
        for f in ("stl", "obj", "ply", "glb"): r["1 unit = %g mm, %s" % (u, f)] = back(u, f)
        r["1 unit = %g mm, stl exported with Scene Unit" % u] = back(u, "stl", use_scene_unit=True)
    s = k.clean(); m = k.principled("n", (.2, .4, .6)); t = m.node_tree; n = t.nodes.new("ShaderNodeTexNoise"); t.links.new(n.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Roughness"]); t.links.new(n.outputs[1], node(m, "BSDF_PRINCIPLED").inputs["Base Color"]); k.mesh(s, "c", *box((0, 0, 0), (1, 1, 1)), m); f = path("noise.glb"); bpy.ops.export_scene.gltf(filepath=f); import struct; b = open(f, "rb").read(); j = json.loads(b[20:20 + struct.unpack("<I", b[12:16])[0]]); r["noise material in glTF"] = j["materials"][0].get("pbrMetallicRoughness"); r["images in glTF"] = len(j.get("images", []))
    r["holds"] = r["images in glTF"] == 0 and abs(r["1 unit = 1000 mm, glb"] - .01) < 1e-6; return r

ALL = [instances, kerning, svg_size, curve_bevel, crossing_outlines, capture_first, even_spacing, poisson, instance_colour, fog, files_in_out]
if __name__ == "__main__": main("curves", ALL)
