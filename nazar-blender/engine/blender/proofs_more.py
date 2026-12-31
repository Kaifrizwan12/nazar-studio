"""proofs_more.py: short tests of rules that rested on reading alone. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_more.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view as w2c
from mesh_check import box

def bezier_circle():
    """how far is a four-point Bezier circle from a true circle, and a NURBS one?"""
    r = {}
    for kind in ("BEZIER", "NURBS"):
        s = k.clean(); (bpy.ops.curve.primitive_bezier_circle_add if kind == "BEZIER" else bpy.ops.curve.primitive_nurbs_circle_add)(radius=1); o = bpy.context.object; o.data.resolution_u = 64; bpy.context.view_layer.update(); V, _ = k.as_lists(o); d = [math.hypot(x, y) for x, y, z in V]; r[kind] = dict(largest=max(d), smallest=min(d), points=len(d))
    r["holds"] = 1e-5 < max(r["BEZIER"]["largest"] - 1, 1 - r["BEZIER"]["smallest"]) < 3e-4 and abs(r["NURBS"]["largest"] - 1) < 1e-5; return r

def same_spot_other_lens():
    """a box seen from one spot with 35 and 85 mm, and from twice as far with 85 mm: is the picture the same but for its size?"""
    s = k.clean(); P = [Vector(p) for p in box((-.3, -.5, 0), (.4, .5, .6))[0]]; s.render.resolution_x = s.render.resolution_y = 1000; q = {}
    for n, d, f in (("near 35", 2, 35), ("near 85", 2, 85), ("far 85", 4, 85)): c = k.camera(s, Vector((1, -1.4, 1)).normalized() * d, (0, 0, .2), f, None); bpy.context.view_layer.update(); a = np.array([w2c(s, c, p)[:2] for p in P]) - .5; q[n] = a / np.linalg.norm(a)
    r = dict(lens_changed=float(abs(q["near 35"] - q["near 85"]).max()), distance_changed=float(abs(q["near 85"] - q["far 85"]).max())); r["holds"] = r["lens_changed"] < 1e-5 and r["distance_changed"] > .01; return r

def circle_two_tilts():
    """a circle tilted by +35 and by -35 degrees, far lens: how different are the two outlines (share of the radius), and does a mark off the centre tell them apart?"""
    def out(sign, d): T = np.linspace(0, 2 * math.pi, 361)[:-1]; a = math.radians(35) * sign; p = np.stack([np.cos(T), np.sin(T) * math.cos(a), np.sin(T) * math.sin(a)], 1); m = np.array([[0, 0, .3]]) @ np.array([[1, 0, 0], [0, math.cos(a), math.sin(a)], [0, -math.sin(a), math.cos(a)]]); f = lambda v: v[:, :2] / (d - v[:, 2:]) * d; return f(p), f(m)
    r = {}
    for d in (6, 20, 100):
        (a, ma), (b, mb) = out(1, d), out(-1, d); near = lambda u, v: max(np.sqrt(((v - x) ** 2).sum(1)).min() for x in u); fit = lambda e: ((e - e.mean(0)) / 1); r["seen from %d radii" % d] = dict(outlines_differ_by=float(near(fit(a), fit(b))), raised_mark_moves_by=float(np.linalg.norm(ma - mb)))
    r["holds"] = r["seen from 20 radii"]["outlines_differ_by"] < .03 and r["seen from 20 radii"]["raised_mark_moves_by"] > .2; return r

def adaptive_needs_experimental():
    """4.5: the same adaptive plate with the feature set Supported and Experimental: does the relief arrive?"""
    r = {}
    for fs in ("SUPPORTED", "EXPERIMENTAL"):
        s = k.clean(); s.cycles.feature_set = fs; m = k.principled("m"); q = m.node_tree; m.displacement_method = "DISPLACEMENT"; o = plate(s, "p", 1, 0, m, uv=True); b = o.modifiers.new("s", "SUBSURF"); b.subdivision_type = "SIMPLE"; b.levels = b.render_levels = 1; o.cycles.use_adaptive_subdivision = True; c, n, d = q.nodes.new("ShaderNodeTexCoord"), new(q, "ShaderNodeTexNoise", Scale=12), new(q, "ShaderNodeDisplacement", Scale=.05); q.links.new(c.outputs["UV"], n.inputs["Vector"]); q.links.new(n.outputs[0], d.inputs["Height"]); q.links.new(d.outputs[0], node(m, "OUTPUT_MATERIAL").inputs["Displacement"]); k.card(s, "key", (1, 0, .5), (0, 0, 0), (.1, .1), 20); k.camera(s, (0, 0, 2), (0, 0, 0), 90, None); g = grey(s, "ad", 200, 200, 64); r[fs] = float((g[1:] - g[:-1]).std() / g.mean())
    r["holds"] = r["EXPERIMENTAL"] > 3 * r["SUPPORTED"]; return r

def time_from_two_counts():
    """render time for 1, 32 and 512 samples: how far off is 1 sample x 512, and the line through 1 and 32?"""
    s = k.clean(); V = plate(s, "f", 2, 0, k.principled("f"), n=500, height=lambda x, y: .01 * np.sin(60 * x)); ball(s, "b", .3, (0, 0, .3), k.glass("g")); k.card(s, "key", (1, -1, 2), (0, 0, 0), (.3, .3), 60); k.camera(s, (0, -2, 1.5), (0, 0, .1), 50, None); t = {}
    k.render(s, path("t.exr"), 240, 160, 1)
    for n in (1, 32, 512): a = time.time(); k.render(s, path("t.exr"), 240, 160, n); t[n] = time.time() - a
    b = (t[32] - t[1]) / 31; r = dict(render_seconds=t, one_sample_times_n_off_by=t[1] * 512 / t[512], line_off_by=(t[1] + b * 511) / t[512]); r["holds"] = r["one_sample_times_n_off_by"] > 2 and .7 < r["line_off_by"] < 1.4; return r

def single_face_or_slab():
    """a pane as one face of glass, as a closed slab, and as one face mixed from see-through and mirror: does what lies behind keep its place and brightness? (view at 30 deg)"""
    def one(kind):
        s = k.clean(1); plate(s, "back", 400, 0, k.emission("w", (.5, .5, .5))); plate(s, "dot", 6, .1, k.emission("k", (0, 0, 0))); m = k.glass("g", 1.5)
        if kind == "one face": plate(s, "pane", 200, 20, m)
        if kind == "slab": k.mesh(s, "pane", *box((-100, -100, 20), (100, 100, 21)), m)
        if kind == "mixed face": m = k.principled("x"); t = m.node_tree; t.nodes.clear(); a, b, c, o = (t.nodes.new("ShaderNode" + n) for n in ("BsdfTransparent", "BsdfGlossy", "MixShader", "OutputMaterial")); b.inputs["Roughness"].default_value = 0; c.inputs[0].default_value = .08; t.links.new(a.outputs[0], c.inputs[1]); t.links.new(b.outputs[0], c.inputs[2]); t.links.new(c.outputs[0], o.inputs[0]); plate(s, "pane", 200, 20, m)
        z = math.radians(30); k.camera(s, (0, -400 * math.sin(z), 400 * math.cos(z)), (0, 0, 0), 300, None); g = grey(s, "pane", 200, 200, 128); w = np.median(g); y, x = np.nonzero(g < .5 * w); return (float(y.mean()), float(x.mean()), float(w)) if len(y) else (None, None, float(w))
    ref = one("none"); px = 36 / 300 * 400 / 200; r = {}
    for n in ("one face", "slab", "mixed face"): y, x, w = one(n); r[n] = dict(moved_mm=None if y is None else float(math.hypot(y - ref[0], x - ref[1]) * px), brightness=w / ref[2])
    r["holds"] = (r["one face"]["moved_mm"] is None or r["one face"]["moved_mm"] > 3) and r["slab"]["moved_mm"] < .6 and r["mixed face"]["moved_mm"] < .2; return r

def edge_tint():
    """polished chrome and gold balls in an even white room with the measured edge colour and with white: how much does the outer 6 % of the ball change, and the middle?"""
    r = {}
    for n, base, edge in (("chrome", (.654, .685, .701), (.688, .728, .798)), ("gold", (1, .773, .307), (.971, 1, .994))):
        g = []
        for e in (edge, (1, 1, 1)): s = k.clean(); k.world(s, (1, 1, 1)); m = k.principled("m", base, Metallic=1, Roughness=.1); node(m, "BSDF_PRINCIPLED").inputs["Specular Tint"].default_value = (*e, 1); ball(s, "b", 1, mat=m, n=96); k.camera(s, (0, 0, 20), (0, 0, 0), 300, None); g.append(grey(s, "et", 200, 200, 128))
        y, x = np.mgrid[0:200, 0:200] - 99.5; q = np.hypot(x, y) / (200 * 300 / 36 / 20); r[n] = dict(rim=float((g[0] / g[1])[(q > .94) & (q < .99)].mean()), middle=float((g[0] / g[1])[q < .5].mean()))
    r["holds"] = r["chrome"]["rim"] < .97 and abs(r["chrome"]["middle"] - 1) < .005 and abs(r["gold"]["rim"] - 1) < .02; return r

def direct_clamp():
    """a small lamp seen in a mirror ball: brightest point with the direct clamp at 0 and at 10, and with the indirect clamp at 10"""
    r = {}
    for n, d, i in (("both off", 0, 0), ("indirect 10", 0, 10), ("direct 10", 10, 0)): s = k.clean(); ball(s, "b", .3, mat=k.principled("m", (.9, .9, .9), Metallic=1, Roughness=.05)); k.card(s, "key", (1, -1, 1), (0, 0, 0), (.1, .1), 20); k.camera(s, (0, -3, 0), (0, 0, 0), 120, None); s.cycles.sample_clamp_direct, s.cycles.sample_clamp_indirect = d, i; r[n] = float(grey(s, "dc", 120, 120, 256).max())
    r["holds"] = abs(r["indirect 10"] / r["both off"] - 1) < .02 and r["direct 10"] < .5 * r["both off"]; return r

def shadow_link_cost():
    """an object of 200,000 faces and 12 lamps: seconds with plain lamps, with light linking, and with shadow linking"""
    r = {}
    for n in ("plain", "light linking", "shadow linking"):
        s = k.clean(); f = plate(s, "f", 3, 0, k.principled("f", (.6, .6, .6)), n=450, height=lambda x, y: .03 * np.sin(20 * x) * np.sin(17 * y)); b = ball(s, "b", .3, (0, 0, .4), k.principled("b")); L = [k.card(s, "l%d" % i, (math.cos(i), math.sin(i), 1 + .05 * i), (0, 0, 0), (.1, .1), 5, group="all") for i in range(12)]; c = bpy.data.collections.new("c"); c.objects.link(b)
        for o in L:
            if n == "light linking": o.light_linking.receiver_collection = c
            if n == "shadow linking": o.light_linking.blocker_collection = c
        k.camera(s, (0, -2.5, 2), (0, 0, .2), 45, None); k.render(s, path("sl.exr"), 240, 160, 1); t = time.time(); k.render(s, path("sl.exr"), 240, 160, 128); r[n + " s"] = time.time() - t
    r["shadow linking takes"] = r["shadow linking s"] / r["plain s"]; r["light linking takes"] = r["light linking s"] / r["plain s"]; r["holds"] = r["shadow linking takes"] > 1.05 and r["light linking takes"] < 1.1; return r

def twist():
    """a flat strip along an upright S and along a closed loop: largest turn between two neighbour sections with Z-Up and Minimum, and the leftover angle where the loop closes"""
    def frames(points, mode, closed): 
        s = k.clean(); c = bpy.data.curves.new("c", "CURVE"); c.dimensions = "3D"; c.twist_mode = mode; c.bevel_mode = "OBJECT"; q = bpy.data.curves.new("q", "CURVE"); q.dimensions = "2D"; w = q.splines.new("POLY"); w.points.add(1); w.points[0].co, w.points[1].co = (-.05, 0, 0, 1), (.05, 0, 0, 1); qo = bpy.data.objects.new("q", q); s.collection.objects.link(qo); c.bevel_object = qo; p = c.splines.new("POLY"); p.points.add(len(points) - 1); [setattr(a, "co", (*b, 1)) for a, b in zip(p.points, points)]; p.use_cyclic_u = closed; o = bpy.data.objects.new("o", c); s.collection.objects.link(o); bpy.context.view_layer.update(); V = np.array(k.as_lists(o)[0]).reshape(-1, 2, 3); d = V[:, 1] - V[:, 0]; d /= np.linalg.norm(d, axis=1)[:, None]; return d
    t = np.linspace(0, 1, 121); S = [(math.sin(4 * a) * .4, .15 * math.sin(9 * a), 2 * a) for a in t]; u = np.linspace(0, 2 * math.pi, 121)[:-1]; C = [(math.cos(a), math.sin(a), .5 * math.sin(2 * a)) for a in u]; r = {}
    ang = lambda a, b: math.degrees(math.acos(max(-1, min(1, float(a @ b)))))
    for m in ("Z_UP", "MINIMUM"): d = frames(S, m, False); r["upright S, " + m] = max(ang(a, b) for a, b in zip(d, d[1:])); d = frames(C, m, True); r["closed loop, " + m] = dict(largest_step=max(ang(a, b) for a, b in zip(d, d[1:])), at_the_join=ang(d[-1], d[0]))
    r["holds"] = r["upright S, Z_UP"] > 2 * r["upright S, MINIMUM"]; return r

def gears():
    """two involute gears of 20 and 40 teeth (module 1, 20 deg) from the formulas: overlap of the outlines while turning by the ratio, and with the centres 0.3 mm too near"""
    def gear(z, m=1, a=math.radians(20)):
        rb, ra, rf = z * m * math.cos(a) / 2, m * (z + 2) / 2, m * (z - 2.5) / 2; inv = lambda x: math.tan(x) - x; half = math.pi / (2 * z) + inv(a); P = []
        for i in range(z):
            c = 2 * math.pi * i / z; R = np.linspace(max(rb, rf), ra, 12); th = [half - inv(math.acos(min(1, rb / q))) for q in R]; P += [(rf * math.cos(c - math.pi / z), rf * math.sin(c - math.pi / z)), (rf * math.cos(c - th[0] - 1e-4), rf * math.sin(c - th[0] - 1e-4))] + [(q * math.cos(c - t), q * math.sin(c - t)) for q, t in zip(R, th)] + [(q * math.cos(c + t), q * math.sin(c + t)) for q, t in list(zip(R, th))[::-1]] + [(rf * math.cos(c + th[0] + 1e-4), rf * math.sin(c + th[0] + 1e-4))]
        return np.array(P)
    def inside(P, x, y):
        c = np.zeros(x.shape, bool); a = P; b = np.roll(P, -1, 0)
        for (x0, y0), (x1, y1) in zip(a, b): c ^= ((y0 > y) != (y1 > y)) & (x < (x1 - x0) * (y - y0) / ((y1 - y0) if y1 != y0 else 1e-30) + x0)
        return c
    turn = lambda P, a: P @ np.array([[math.cos(a), math.sin(a)], [-math.sin(a), math.cos(a)]]); z1, z2 = 20, 40; A, B = gear(z1), gear(z2); y, x = np.mgrid[-4:4:800j, 8:12:400j]; cell = .01 ** 2; r = {}
    for n, d in (("right distance", (z1 + z2) / 2), ("0.3 mm too near", (z1 + z2) / 2 - .3)):
        o = []
        for q in np.linspace(0, 2 * math.pi / z1, 7): o.append(float((inside(turn(A, q), x, y) & inside(turn(B, math.pi - math.pi / z2 - q * z1 / z2) + [d, 0], x, y)).sum() * cell))
        r["overlap in mm2, " + n] = [max(o), min(o)]
    r["holds"] = r["overlap in mm2, right distance"][0] < .02 < r["overlap in mm2, 0.3 mm too near"][1]; return r

def nested_corner():
    """an outline with corner radius 6 offset inwards by 4: is the inner radius 2, and what happens to the wall when the same radius or a scaled copy is used?"""
    def rr(w, h, r): return np.array([(sx * (w - r) + r * math.cos(a), sy * (h - r) + r * math.sin(a)) for sx, sy, a0 in ((1, 1, 0), (-1, 1, 90), (-1, -1, 180), (1, -1, 270)) for a in np.radians(np.linspace(a0, a0 + 90, 200))])
    O = rr(40, 25, 6); wall = lambda I: [float(q) for q in (lambda d: (d.min(), d.max()))(np.array([np.sqrt(((O - p) ** 2).sum(1)).min() if False else min(np.linalg.norm(p - (a + np.clip(((p - a) @ (b - a)) / max((b - a) @ (b - a), 1e-12), 0, 1) * (b - a))) for a, b in zip(O[::4], np.roll(O[::4], -1, 0))) for p in I[::9]]))]
    r = {"radius minus offset": wall(rr(36, 21, 2)), "same radius": wall(rr(36, 21, 6)), "scaled copy": wall(O * [36 / 40, 36 / 40])}; r["holds"] = r["radius minus offset"][1] - r["radius minus offset"][0] < .05 and r["same radius"][1] - r["same radius"][0] > 1; return r

def dispersion_input():
    """does the Principled material of this version have a dispersion input?"""
    n = [i.name for i in node(k.principled("m"), "BSDF_PRINCIPLED").inputs]; h = any("ispersion" in x for x in n); return dict(version=bpy.app.version_string, has=h, holds=h == (bpy.app.version >= (5, 3)))

def normal_map_twin():
    """relief baked as a normal map onto a coarse warped sheet, then lit: with the same triangles and UV map, with the quads cut along the other diagonal after the bake, and with the Normal Map node reading a turned second UV map: difference from the unchanged one"""
    s = k.clean(); N = 6; hi = lambda x, y: .35 * np.sin(2.6 * x + .5) * np.cos(2.2 * y); H = plate(s, "high", 2, 0, k.principled("h"), n=384, height=lambda x, y: hi(x, y) + .012 * np.sin(24 * x) * np.sin(24 * y)); L = plate(s, "low", 2, 0, None, n=N, height=hi, uv=True); L.data.polygons.foreach_set("use_smooth", [True] * len(L.data.polygons))
    u = L.data.uv_layers["uv"].data; w = L.data.uv_layers.new(name="turned"); [setattr(b, "uv", (1 - a.uv[1], a.uv[0])) for a, b in zip(u, w.data)]; L.data.uv_layers.active = L.data.uv_layers["uv"]; L.data.uv_layers["uv"].active_render = True
    m = k.principled("l", Roughness=.5); q = m.node_tree; im = bpy.data.images.new("n", 1024, 1024, float_buffer=True); im.colorspace_settings.name = "Non-Color"; x = q.nodes.new("ShaderNodeTexImage"); x.image = im; c = q.nodes.new("ShaderNodeUVMap"); c.uv_map = "uv"; q.links.new(c.outputs[0], x.inputs[0]); q.nodes.active = x; L.data.materials.append(m)
    M = L.modifiers.new("t", "TRIANGULATE"); M.quad_method = "FIXED"; L.select_set(True); H.select_set(True); bpy.context.view_layer.objects.active = L; s.cycles.samples = 4; bpy.ops.object.bake(type="NORMAL", use_selected_to_active=True, cage_extrusion=.1, margin=8)
    n = q.nodes.new("ShaderNodeNormalMap"); n.uv_map = "uv"; q.links.new(x.outputs[0], n.inputs["Color"]); q.links.new(n.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Normal"]); k.card(s, "c", (2, 1, 2), (0, 0, 0), (.4, .4), 100); k.camera(s, (0, 0, 6), (0, 0, 0), 100, None); I = {}
    H.hide_render = False; L.hide_render = True; I["high"] = grey(s, "nm", 160, 160, 128); H.hide_render, L.hide_render = True, False; I["same"] = grey(s, "nm", 160, 160, 128); M.quad_method = "FIXED_ALTERNATE"; I["other_diagonal"] = grey(s, "nm", 160, 160, 128); M.quad_method = "FIXED"; n.uv_map = "turned"; I["other_uv"] = grey(s, "nm", 160, 160, 128); d = lambda a: float(abs(I[a] - I["high"])[20:-20, 20:-20].mean() / I["high"].mean()); r = {a: d(a) for a in ("same", "other_diagonal", "other_uv")}
    r["holds"] = r["other_uv"] > 2 * r["same"] and r["other_diagonal"] > 1.1 * r["same"]; return r

def edge_line_in_pixels():
    """a dark polished block with a rounded front edge that mirrors a lamp: brightness of the line on the edge for a radius of 0.25 to 10 pixels, real bevel and Bevel node, as a share of the real one at 10 pixels (lamp 17 deg deep)"""
    from mesh_check import box
    r = {}
    for px in (0, .25, .5, 1, 2, 4, 10):
        for kind in ("real", "node") if px else ("real",):
            s = k.clean(); R = px * .001; m = k.principled("m", (.3,) * 3, Metallic=1, Roughness=.12); o = k.mesh(s, "b", *box((-.2, 0, -.2), (.2, .2, 0)), m, kind == "real")
            if R and kind == "real": b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.harden_normals = R, 5, True; o.data.polygons.foreach_set("use_smooth", [True] * 6)
            elif R: b = new(m.node_tree, "ShaderNodeBevel", Radius=R); m.node_tree.links.new(b.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Normal"])
            else: o.data.polygons.foreach_set("use_smooth", [False] * 6)
            k.card(s, "c", (0, -1.2, 1.2), (0, 0, 0), (1.2, .5), 20); c = k.camera(s, (0, -3, 1.5), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = .12; g = grey(s, "el", 120, 120, 256)[45:75, 30:90].mean(1); r["%g px, %s" % (px, kind)] = float(g.max())
    f = r["10 px, real"]; r = {a: b / f for a, b in r.items()}; w = .5 / math.hypot(1.2, 1.2) / 2; r["line width in pixels = radius x half the lamp's angle"] = {"%g px" % p: p * w for p in (1, 2, 4)}
    r["holds"] = all(abs(r["%g px, real" % p] / (p * w) - 1) < .25 for p in (1, 2, 4)) and all(r["%g px, node" % p] < .6 * r["%g px, real" % p] for p in (1, 2, 4, 10)); return r

def printed_edge_tint():
    """titanium ball in a white room, edge tint red .695 (as printed in the manual) and .774 (from n and k): how much darker is the rim?"""
    g = []
    for e in (.695, .774): s = k.clean(); k.world(s, (1,) * 3); m = k.principled("m", (.442,) * 3, Metallic=1, Roughness=.1); node(m, "BSDF_PRINCIPLED").inputs["Specular Tint"].default_value = (e, e, e, 1); ball(s, "b", 1, mat=m, n=96); k.camera(s, (0, 0, 20), (0, 0, 0), 300, None); g.append(grey(s, "et", 200, 200, 128))
    y, x = np.mgrid[0:200, 0:200] - 99.5; q = np.hypot(x, y) / (200 * 300 / 36 / 20); r = dict(rim=float((g[0] / g[1])[(q > .94) & (q < .99)].mean()), middle=float((g[0] / g[1])[q < .5].mean())); r["holds"] = .85 < r["rim"] < .98 and abs(r["middle"] - 1) < .01; return r

def film_denoise():
    """Blender's own denoising of a rendered sequence (cycles.denoise_animation) on the processor: does it run, and does a frame's result depend on the frame before it (that would be denoising over time)? Same middle frame, once with a much brighter first frame"""
    import shutil
    s = k.clean(); s.frame_start, s.frame_end = 1, 3; v = s.view_layers[0]; v.cycles.denoising_store_passes = v.use_pass_vector = True; plate(s, "f", 1, 0, k.principled("f")); L = k.card(s, "c", (1, 0, 1), (0, 0, 0)); k.camera(s, (0, 0, 2), (0, 0, 0)); f = s.render; f.image_settings.file_format = "OPEN_EXR_MULTILAYER"; f.resolution_x = f.resolution_y = 64; f.resolution_percentage = 100; s.cycles.samples = 4; s.cycles.use_denoising = False; s.cycles.use_animated_seed = True; D = {n: path("seq_" + n) for n in "abc"}; [os.makedirs(d, exist_ok=True) for d in D.values()]
    f.filepath = os.path.join(D["a"], "f_####"); bpy.ops.render.render(animation=True); L.data.energy *= 20; f.filepath = os.path.join(D["c"], "f_####"); bpy.ops.render.render(animation=True)
    for n in ("f_0002.exr", "f_0003.exr"): shutil.copyfile(os.path.join(D["a"], n), os.path.join(D["b"], n))
    shutil.copyfile(os.path.join(D["c"], "f_0001.exr"), os.path.join(D["b"], "f_0001.exr")); raw = rgb(channels(os.path.join(D["a"], "f_0002.exr"))); o = {}
    for n in "ab": f.filepath = os.path.join(D[n], "f_####"); q = str(bpy.ops.cycles.denoise_animation()); o[n] = rgb(channels(os.path.join(D[n], "f_0002.exr")))
    r = dict(answer=q, denoised_changes_frame=float(abs(o["a"] - raw).mean() / raw.mean()), depends_on_frame_before=float(abs(o["a"] - o["b"]).max() / raw.mean())); r["holds"] = r["denoised_changes_frame"] > .001 and r["depends_on_frame_before"] < 1e-6; return r

ALL = [bezier_circle, same_spot_other_lens, circle_two_tilts, adaptive_needs_experimental, time_from_two_counts, single_face_or_slab, edge_tint, direct_clamp, shadow_link_cost, twist, gears, nested_corner, dispersion_input, normal_map_twin, edge_line_in_pixels, printed_edge_tint, film_denoise]
if __name__ == "__main__": main("more", ALL)
