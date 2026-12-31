"""proofs_mesh.py: smoothing, bevels, booleans, facets, remesh, copies. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_mesh.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
import bmesh, random
from mesh_check import box, report, volume

def ev(o): return k.as_lists(o)
def vol(o): return volume(*ev(o))
def tube(N, r=1, h=2, caps=True):
    V = [(r * math.cos(2 * math.pi * i / N), r * math.sin(2 * math.pi * i / N), z) for z in (0, h) for i in range(N)]
    return V, [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)] + ([tuple(range(N))[::-1], tuple(range(N, 2 * N))] if caps else [])

def smooth_angle():
    """a round body of N sides, or a round edge of n segments: is it shaded smooth with the default 30 degrees only when 360/N (90/n) is under 30?"""
    r = {}
    for N in (8, 11, 12, 13, 24):
        s = k.clean(); o = k.mesh(s, "t", *tube(N)); m = o.data; m.shade_smooth(); m.set_sharp_from_angle(angle=math.radians(30)); e = [x for x in m.edges if abs(m.vertices[x.vertices[0]].co.z - m.vertices[x.vertices[1]].co.z) > 1]; r["N %d" % N] = float(np.mean([not x.use_edge_sharp for x in e]))
    for n in (1, 2, 3, 4, 5):
        s = k.clean(); o = k.mesh(s, "b", *box((0, 0, 0), (1, 1, 1))); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = .2, n; g = bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); g.shade_smooth(); g.set_sharp_from_angle(angle=math.radians(30)); r["edge of %d segments" % n] = 1 - float(np.mean([x.use_edge_sharp for x in g.edges]))
    r["holds"] = r["N 11"] == 0 and r["N 13"] == 1 and r["N 24"] == 1 and r["edge of 2 segments"] < 1 and r["edge of 4 segments"] == 1; return r

def edge_radius():
    """a bevel wider than half the thickness of a 1 mm plate: what does Blender really build, with Clamp Overlap on and off?"""
    r = {}
    for clamp in (True, False):
        for w in (.3, .5, .7):
            s = k.clean(1); o = k.mesh(s, "p", *box((0, 0, 0), (20, 20, 1))); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.use_clamp_overlap = w, 4, clamp; V, F = ev(o); z = np.array(V)[:, 2]
            side = [f for f in F if np.ptp([V[i][0] for i in f]) < 1e-6 and V[f[0]][0] < 1e-6]; flat = max([np.ptp([V[i][2] for i in f]) for f in side], default=0); q = report(V, F, 60); r["width %g, clamp %s" % (w, clamp)] = dict(flat_left=float(flat), radius_built=float((1 - flat) / 2), volume=q["volume"], folds=len(q["folds"]))
    r["holds"] = abs(r["width 0.7, clamp True"]["radius_built"] - .5) < .01 and r["width 0.7, clamp False"]["volume"] != r["width 0.5, clamp False"]["volume"] and abs(r["width 0.3, clamp True"]["flat_left"] - .4) < 1e-4; return r

def scale_first():
    """object scale (1, 1, 3) left in place: what do Solidify, Bevel, Array and a boolean cutter do?"""
    r = {}
    for done in (False, True):
        s = k.clean(); q = 3 if done else 1; o = k.mesh(s, "b", *box((0, 0, 0), (1, 1, q))); o.scale = (1, 1, 1 if done else 3); m = o.modifiers.new("s", "SOLIDIFY"); m.thickness, m.offset = .1, -1; bpy.context.view_layer.update(); V = np.array(ev(o)[0]); x = sorted({round(float(v), 4) for v in V[:, 0]}); z = sorted({round(float(v), 4) for v in V[:, 2]}); w = (x[1] - x[0], z[1] - z[0])
        s = k.clean(); o = k.mesh(s, "b", *box((0, 0, 0), (1, 1, q))); o.scale = (1, 1, 1 if done else 3); m = o.modifiers.new("b", "BEVEL"); m.width, m.segments = .1, 1; bpy.context.view_layer.update(); V = np.array(ev(o)[0]); x = sorted({round(float(v), 4) for v in V[:, 0]}); z = sorted({round(float(v), 4) for v in V[:, 2]})
        r["applied" if done else "left at 1,1,3"] = dict(wall_side=w[0], wall_bottom=w[1], bevel_side=x[1] - x[0], bevel_bottom=z[1] - z[0])
    a, b = r["applied"], r["left at 1,1,3"]; r["holds"] = abs(a["wall_side"] - a["wall_bottom"]) < 1e-3 and abs(b["wall_bottom"] / b["wall_side"] - 3) < .01 and abs(b["bevel_bottom"] / b["bevel_side"] - 3) < .01; return r

def _cut(A, B, solver, **o):
    s = k.clean(); a = A(s); b = B(s); m = a.modifiers.new("cut", "BOOLEAN"); m.operation, m.object, m.solver = "DIFFERENCE", b, solver
    for n, v in o.items(): setattr(m, n, v)
    va, vb = vol(b), None; V, F = ev(a); q = report(V, F); C = np.array(V); inside = 0
    e = a.evaluated_get(bpy.context.evaluated_depsgraph_get()); err = [x.name for x in a.modifiers if getattr(x, "is_active", True) is None]
    return dict(closed=q["open_edges"] == 0 and q["many_faced_edges"] == 0, volume=q["volume"], faces=len(F))

def cuts():
    """ball minus box with every solver: closed? and does the volume agree with the ball less the overlap? then the same with a ball of two open halves, a cutter with a face missing, and two parts that end on one plane"""
    whole = lambda s: ball(s, "ball", 1, n=24); bx = box((-.3, -.3, -2), (.3, .3, 2))
    def halves(s):                                                               # two open half balls as ONE object, not joined
        o = ball(s, "ball", 1, n=24); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.split_edges(b, edges=[e for e in b.edges if all(abs(v.co.z) < 1e-6 for v in e.verts)]); b.to_mesh(o.data); b.free(); return o
    def half(s):
        o = ball(s, "ball", 1, n=24); b = bmesh.new(); b.from_mesh(o.data); bmesh.ops.delete(b, geom=[f for f in b.faces if f.calc_center_median().z < 0], context="FACES"); b.to_mesh(o.data); b.free(); return o
    good = lambda s: k.mesh(s, "box", *bx); hole = lambda s: k.mesh(s, "box", bx[0], bx[1][1:]); s = k.clean(); V0 = vol(whole(s)); r = dict(ball=V0)
    s = k.clean(); a = whole(s); b = good(s); m = a.modifiers.new("i", "BOOLEAN"); m.operation, m.object, m.solver = "INTERSECT", b, "MANIFOLD"; both = vol(a); r["want"] = want = V0 - both; r["overlap"] = both
    solvers = [e.identifier for e in bpy.types.BooleanModifier.bl_rna.properties["solver"].enum_items]; r["solvers"] = solvers
    for n, A, B in (("closed ball, closed box", whole, good), ("ball of two open halves", halves, good), ("one open half ball", half, good), ("box with a face missing", whole, hole)):
        for v in solvers:
            q = _cut(A, B, v); w = want if n != "one open half ball" else want / 2; r["%s, %s" % (n, v)] = dict(closed=q["closed"], volume_error=(q["volume"] - w) / V0, untouched=q["faces"] == len(ev(A(k.clean()))[1]))
        q = _cut(A, B, "EXACT", use_hole_tolerant=True); r["%s, EXACT hole tolerant" % n] = dict(closed=q["closed"], volume_error=(q["volume"] - w) / V0)
    flush = lambda s: k.mesh(s, "box", *box((-.3, -.3, 0), (.3, .3, 1)))
    for v in solvers: q = _cut(lambda s: k.mesh(s, "b", *box((-1, -1, 0), (1, 1, 1))), flush, v); r["cutter flush with the part, %s" % v] = dict(closed=q["closed"], volume_error=(q["volume"] - 3.64) / 4)
    ok = lambda n: r[n]["closed"] and abs(r[n]["volume_error"]) < 1e-4; r["holds"] = ok("closed ball, closed box, MANIFOLD") and ok("closed ball, closed box, EXACT") and r["ball of two open halves, MANIFOLD"]["untouched"] and r["box with a face missing, MANIFOLD"]["untouched"]; return r

def facet_outline():
    """dark disc of radius 150 px against one of 4096 sides: how far off is a disc of N = pi / acos(1 - t/r) sides, and what does the error look like in 8 bit?"""
    R = 150; r = {}
    def disc(N):
        s = k.clean(); plate(s, "g", 4, -1, k.emission("w")); V = [(math.cos(2 * math.pi * (i + .37) / N), math.sin(2 * math.pi * (i + .37) / N), 0) for i in range(N)]; k.mesh(s, "d", V, [tuple(range(N))], k.emission("k", (0, 0, 0))); c = k.camera(s, (0, 0, 5), (0, 0, 0), 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = 320 / R; return grey(s, "disc", 320, 320, 64)
    ref = disc(4096)
    for t in (.1, .25, .5, 1): N = math.ceil(math.pi / math.acos(1 - t / R)); d = abs(disc(N) - ref); r["t %g px, N %d" % (t, N)] = dict(largest_pixel_error=float(d.max()), area_missing_px=float((disc(N) - ref).sum() / (2 * math.pi * R)))
    v = list(r.values()); r["holds"] = v[0]["largest_pixel_error"] < .2 and all(abs(a["area_missing_px"] / (t * 2 / 3) - 1) < .15 for a, t in zip(v, (.1, .25, .5, 1))); return r

def bevel_node():
    """a polished tooth 0.5 mm thick seen face on, normals read from what it mirrors: how much of it stays flat (under 1 degree) with a Bevel node of radius r, which real bevel looks nearest, and what does the node cost?"""
    r = {}; th = .5; P = 160; x = (np.arange(int(1.2 * th * P)) + .5) / P - .6 * th; on = abs(x) < th / 2 - 1.5 / P
    def tooth(kind, rad, spp=64):
        s = k.clean(1); m = k.principled("m", (.8,) * 3, Metallic=1, Roughness=0); t = m.node_tree; o = k.mesh(s, "t", *box((-th / 2, -3, -2), (th / 2, 3, 0)), m)
        if kind == "real": b = o.modifiers.new("b", "BEVEL"); b.width, b.segments = rad, 24; o.data.shade_smooth(); b.harden_normals = True
        if kind == "node": b = t.nodes.new("ShaderNodeBevel"); b.samples = 16; b.inputs["Radius"].default_value = rad; t.links.new(b.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Normal"])
        w = s.world.node_tree; w.nodes.clear(); o = w.nodes.new("ShaderNodeOutputWorld"); e = w.nodes.new("ShaderNodeBackground"); c = w.nodes.new("ShaderNodeTexCoord"); w.links.new(c.outputs["Generated"], e.inputs[0]); w.links.new(e.outputs[0], o.inputs[0])     # the mirrored direction as colour; negative x reads 0
        c = k.camera(s, (0, 0, 50), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = 1.2 * th; s.cycles.pixel_filter_type = "BOX"; t0 = time.time(); q = pic(s, "tooth", len(x), 8, spp).mean(0); return np.degrees(np.arctan2(q[:, 0], np.maximum(q[:, 2], 1e-6))) / 2, time.time() - t0
    half = on & (x > 0); real = {a: tooth("real", a * th)[0] for a in (.03, .06, .09, .125, .16, .2, .25, .3, .35, .4, .45, .5)}
    for a in (.125, .25, .5, 1.0):
        q = tooth("node", a * th)[0]; near = min(real, key=lambda b: float(((real[b] - q)[half] ** 2).mean())); r["node radius %g of the thickness" % a] = dict(flat_share=float((q[half] < 1).mean()), nearest_real_radius=near, ratio=near / a, tilt_at_the_edge=float(q[half][-1]))
    for a in (.125, .25, .5): r["real radius %g of the thickness" % a] = dict(flat_share=float((real[a][half] < 1).mean()), tilt_at_the_edge=float(real[a][half][-1]))
    r["holds"] = r["node radius 0.5 of the thickness"]["flat_share"] < .6 and r["node radius 1 of the thickness"]["flat_share"] < .2 and r["node radius 0.25 of the thickness"]["flat_share"] > .5; return r

def bevel_node_outline():
    """does the Bevel node change the outline or the shadow?"""
    p = []
    for on in (0, 1):
        s = k.clean(); m = k.principled("m", (.5,) * 3); t = m.node_tree
        if on: b = t.nodes.new("ShaderNodeBevel"); b.inputs["Radius"].default_value = .3; t.links.new(b.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Normal"])
        k.mesh(s, "b", *box((-.5, -.5, 0), (.5, .5, 1)), m); plate(s, "f", 8, 0, k.principled("f")); k.card(s, "key", (3, -2, 4), (0, 0, 0), (.2, .2), 200); k.camera(s, (0, -6, 3), (0, 0, .4), 60, None); s.view_layers[0].use_pass_object_index = True; s.objects["b"].pass_index = 1; c = shoot(s, "out", 160, 120, 64, bounces=0); i = next(v for n, v in c.items() if n.endswith("IndexOB.X")) > .5; p.append((i, rgb(c).mean(2)))
    m = p[0][0] | p[1][0]; d = abs(p[0][1] - p[1][1])
    for a in (0, 1): m = m | np.roll(m, 1, a) | np.roll(m, -1, a) | np.roll(m, 2, a) | np.roll(m, -2, a)
    return dict(outline_pixels_changed=int((p[0][0] != p[1][0]).sum()), floor_and_shadow_change=float(d[~m].max()), shading_change_on_the_part=float(d[m].max()), holds=int((p[0][0] != p[1][0]).sum()) == 0 and float(d[~m].max()) < 1e-3 < float(d[m].max()))

def copies():
    """200 rings of 20,000 faces: linked copies against copies of their own. Memory of this process and seconds"""
    r = {}; n = 200
    for kind in ("linked", "own mesh"):
        s = k.clean(); t = time.time(); m0 = peak_mb(); o = ball(s, "r", .04, n=100, mat=k.principled("m"))
        for i in range(n): q = bpy.data.objects.new("c%d" % i, o.data if kind == "linked" else o.data.copy()); q.location = ((i % 20) * .1 - 1, (i // 20) * .1 - .5, 0); s.collection.objects.link(q)
        k.card(s, "key", (0, -2, 3), (0, 0, 0), (1, 1), 80); k.camera(s, (0, 0, 4), (0, 0, 0), 60, None); grey(s, "copy", 120, 80, 4); r[kind] = dict(peak_mb_above_start=peak_mb() - m0, seconds=time.time() - t)
    r["faces_each"] = 20000; r["holds"] = r["own mesh"]["peak_mb_above_start"] > 5 * r["linked"]["peak_mb_above_start"]; return r

def voxel_remesh():
    """plate 2 mm thick with a UV map: does voxel remesh drop the UVs, which voxel size breaks the wall, and what does object scale (2, 1, 1) do?"""
    r = {}
    for scale, vox in (((1, 1, 1), .3), ((1, 1, 1), .66), ((1, 1, 1), 1.0), ((1, 1, 1), 1.5), ((1, 1, 1), 2.5), ((2, 1, 1), .5)):
        s = k.clean(1); o = k.mesh(s, "p", *box((0.13, .13, .13), (20.13 / scale[0], 20.13, 2.13))); l = o.data.uv_layers.new(name="uv"); [setattr(l.data[i], "uv", (o.data.vertices[o.data.loops[i].vertex_index].co.x / 20, o.data.vertices[o.data.loops[i].vertex_index].co.y / 20)) for i in range(len(o.data.loops))]; o.scale = scale; o.data.remesh_voxel_size = vox; o.data.use_remesh_preserve_volume = False; bpy.context.view_layer.objects.active = o; o.select_set(True); v0 = vol(o)
        ok = bpy.ops.object.voxel_remesh(); V, F = ev(o); V = np.array(V); q = report(V.tolist(), F) if F else dict(open_edges=-1, volume=0); e = np.array([[V[f[1]] - V[f[0]], V[f[2]] - V[f[1]]] for f in F]) if F else np.zeros((1, 2, 3)); l = abs(e).reshape(-1, 3); r["voxel %g, scale %s" % (vox, scale)] = dict(uv_maps=len(o.data.uv_layers), uv_wrong=float(max([abs(o.data.uv_layers[0].data[i].uv[0] - o.data.vertices[o.data.loops[i].vertex_index].co.x / 20) for i in range(len(o.data.loops))], default=9)), uv_wrong_middle=float(np.median([abs(o.data.uv_layers[0].data[i].uv[0] - o.data.vertices[o.data.loops[i].vertex_index].co.x / 20) for i in range(len(o.data.loops))] or [9])), open_edges=q["open_edges"], volume_kept=q["volume"] / v0, thickness=float(np.ptp(V[:, 2])) if len(V) else 0, cell_x=float(np.median(l[:, 0][l[:, 0] > .1])) if F else 0, cell_y=float(np.median(l[:, 1][l[:, 1] > .1])) if F else 0)
    r["holds"] = r["voxel 0.66, scale (1, 1, 1)"]["volume_kept"] > .95 and r["voxel 1.5, scale (1, 1, 1)"]["volume_kept"] < .8 and r["voxel 0.5, scale (2, 1, 1)"]["cell_x"] > 1.9 * r["voxel 0.5, scale (2, 1, 1)"]["cell_y"]; return r

def closed_check():
    """does the mesh check tell a good cube from one with a face missing and one with a face turned over?"""
    V, F = box((0, 0, 0), (1, 1, 1)); g = lambda f: report(V, f)["ok"]; a, b, c, d = g(F), g(F[1:]), g([F[0][::-1]] + F[1:]), g([f[::-1] for f in F]); return dict(good=a, open=b, one_turned=c, all_turned=d, holds=a and not (b or c or d))

def harden_normals():
    """apply bevel by weight and Harden Normals: do the wide faces stay flat, against plain smoothing?"""
    r = {}
    for hard in (False, True):
        s = k.clean(); o = k.mesh(s, "b", *box((-1, -1, 0), (1, 1, 1))); o.data.shade_smooth(); a = o.data.attributes.new("bevel_weight_edge", "FLOAT", "EDGE"); a.data.foreach_set("value", np.ones(len(o.data.edges), np.float32)); b = o.modifiers.new("b", "BEVEL"); b.width, b.segments, b.limit_method, b.harden_normals = .1, 4, "WEIGHT", hard
        e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); top = max(m.polygons, key=lambda p: p.area * (p.normal.z > .99)); r["harden" if hard else "plain smooth"] = max(math.degrees(m.corner_normals[l].vector.angle(top.normal)) for l in top.loop_indices); faces = len(m.polygons)
    r["faces"] = faces; r["holds"] = r["harden"] < .1 < r["plain smooth"]; return r


def facet_reflection():
    """a polished turned ring (150 px radius) in a room of stripes, seen from above: how far is the mirrored picture from that of 1,000 sides, for sides by the outline rule and coarser, flat and smooth shaded?"""
    def one(n, smooth):
        s = k.clean(); w = s.world.node_tree; b = next(x for x in w.nodes if x.type == "BACKGROUND"); c = w.nodes.new("ShaderNodeTexCoord"); v = w.nodes.new("ShaderNodeTexWave"); v.inputs["Scale"].default_value = 3; w.links.new(c.outputs["Generated"], v.inputs["Vector"]); w.links.new(v.outputs[0], b.inputs[0]); b.inputs[1].default_value = 1
        t = [(.7 + .3 * math.cos(a) * .98, .3 * math.sin(a)) for a in np.linspace(-math.pi / 2, math.pi / 2, 65)]; turned(s, "ring", [(r, z) for r, z in t], k.principled("m", (.9, .9, .9), Metallic=1, Roughness=.02), n, smooth); k.camera(s, (0, 0, 10), (0, 0, 0), 36 * 10 / 2.2, None); return grey(s, "fr", 330, 330, 128)
    ref = one(1000, True); y, x = np.mgrid[0:330, 0:330] - 164.5; q = np.hypot(x, y) / 330 * 2.2; M = (q > .72) & (q < .93); L = np.clip(ref, 0, 1); r = {"noise": None}
    for n in (16, 32, 39, 55, 87, 200):
        for sm in (True, False): d = abs(np.clip(one(n, sm), 0, 1) - L)[M]; r["%d sides, %s" % (n, "smooth" if sm else "flat")] = dict(mean=float(d.mean()), worst_1_percent=float(np.percentile(d, 99)))
    r["noise"] = float(abs(np.clip(one(1000, True), 0, 1) - L)[M].mean()); r["holds"] = r["87 sides, smooth"]["mean"] < .25 * r["87 sides, flat"]["mean"]; return r

ALL = [copies, smooth_angle, edge_radius, scale_first, cuts, facet_outline, bevel_node, bevel_node_outline, voxel_remesh, closed_check, harden_normals, facet_reflection]
if __name__ == "__main__": main("mesh", ALL)
