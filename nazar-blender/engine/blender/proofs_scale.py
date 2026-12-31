"""proofs_scale.py: units, lens blur, clear covers in the lens path, shadow offsets. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_scale.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mathutils import Vector
from mesh_check import box

def _set(unit, drop=""):
    """one table-top scene, sizes in metres, built in a scene of `unit` mm per unit; `drop` leaves one correction out"""
    q = 1000 / unit; s = k.clean(unit); v = lambda *p: tuple(x * q for x in p); wax = k.principled("wax", (.8, .4, .3), Subsurface_Weight=1, Subsurface_Scale=.01 * (1 if drop == "scatter" else q)); wax.node_tree.nodes["Principled BSDF"].subsurface_method = "RANDOM_WALK"
    plate(s, "floor", .6 * q, 0, k.principled("p", (.5, .5, .5))); ball(s, "wax", .03 * q, v(-.05, 0, .03), wax, 32); m = bpy.data.materials.new("fog"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); o = t.nodes.new("ShaderNodeOutputMaterial")
    a = new(t, "ShaderNodeVolumeAbsorption", Density=20 / (1 if drop == "density" else q)); a.inputs["Color"].default_value = (.2, .5, .9, 1); t.links.new(a.outputs[0], o.inputs["Volume"]); c = t.nodes.new("ShaderNodeBsdfTransparent"); t.links.new(c.outputs[0], o.inputs["Surface"])
    k.mesh(s, "fog", *box(v(.02, -.03, .001), v(.08, .03, .06)), m); k.mesh(s, "far", *box(v(-.02, .15, 0), v(.02, .19, .08)), k.principled("d", (.05, .1, .3)))
    k.card(s, "key", v(.2, -.2, .4), (0, 0, 0), (.15 * q, .15 * q), 8 * (1 if drop == "lamp" else q * q)); c = k.camera(s, v(0, -.4, .15), v(0, 0, .02), 60, 4)
    if drop == "f-stop": c.data.dof.aperture_fstop = 4
    return pic(s, "twin", 160, 120, 512)

def scale_twin():
    """the same scene in metres and in millimetres, with the four corrections (lamp watts x k2, volume density / k, scatter scale x k, f-stop / k): same picture? and is each one needed?"""
    a = _set(1000); d = lambda b: float(abs(b - a).mean() / a.mean()); r = dict(corrected=d(_set(1)))
    r["left_out"] = {n: d(_set(1, n)) for n in ("lamp", "density", "scatter", "f-stop")};
    r["holds"] = r["corrected"] < .02 and all(v > 1.5 * r["corrected"] for v in r["left_out"].values()); return r

def unit_scale_is_display():
    """does Scene > Units > Unit Scale change the picture?"""
    p = []
    for u in (1.0, .001):
        s = k.clean(1000); plate(s, "p", 2, 0, k.principled("p")); k.mesh(s, "b", *box((-.2, -.2, 0), (.2, .2, .4)), k.principled("b", (.2, .3, .6))); k.card(s, "key", (1, -1, 2), (0, 0, 0), (1, 1), 60); k.camera(s, (0, -3, 1), (0, 0, 0), 60, 1.0); s.unit_settings.scale_length = u; p.append(pic(s, "unit", 80, 60, 16))
    d = float(abs(p[0] - p[1]).max()); return dict(largest_difference=d, holds=d == 0)

def lens_formula():
    """perspective: opening radius = lens / 1000 / (2 f) units; orthographic: 1 / (2 f) units with no lens in it? read from the blur of an edge 1 unit behind the sharp plane"""
    r = {}
    for kind, lens in (("PERSP", 100), ("PERSP", 50), ("ORTHO", 100), ("ORTHO", 50)):
        s = k.clean(); f = .2 if kind == "PERSP" else 8.0; plate(s, "half", 8, -1, k.emission("e"), 4); c = k.camera(s, (0, 0, 3), (0, 0, 0), lens, f); c.data.type = kind; c.data.ortho_scale = .4; c.data.sensor_width = 36 * lens / 100
        p = grey(s, "form", 240, 20, 512).mean(0); p = p / p[-15:].mean(); w = float(np.interp(.9, p, np.arange(240)) - np.interp(.1, p, np.arange(240)))
        width = 36 / 100 * 4 if kind == "PERSP" else .4                      # what the frame spans at the plate, in units (both lenses give one view)
        rad = lens / 1000 / (2 * f) if kind == "PERSP" else 1 / (2 * f); disc = 2 * rad * 1 / 3; r["%s %d" % (kind, lens)] = dict(edge_px=w, theory_px=.687 * disc / width * 240)
    r["holds"] = all(abs(v["edge_px"] / v["theory_px"] - 1) < .07 for v in r.values()); return r

def small_gap():
    """a black card floats a small gap above a tilted, finely meshed white plate, lamp straight on: does light leak under it? in metres and in millimetres (gap in mm; leak = share of light found in the middle of the shadow)"""
    from mathutils import Euler
    R = Euler((.7, .43, .29)).to_matrix(); r = {}
    for unit in (1000, 1):
        for gap in (.05, .015, .005, .002, .0005):
            q = 1 / unit; s = k.clean(unit); d = k.principled("d", (.5,) * 3, Specular_IOR_Level=0); plate(s, "floor", 40 * q, 0, d, n=120); plate(s, "card", 20 * q, gap * q, k.principled("k", (.5,) * 3, Specular_IOR_Level=0), n=77)
            for o in s.objects: o.data.transform(R.to_4x4())
            s.objects["card"].visible_camera = False; at = lambda *v: R @ Vector([x * q for x in v]); k.card(s, "key", at(60, 0, 200), at(0, 0, 0), (10 * q, 10 * q), 100 * q * q * 1000); c = k.camera(s, at(0, 0, 100), at(0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = 38 * q
            g = grey(s, "gap", 200, 200, 32); y, x = np.mgrid[:200, :200] - 99.5; e = np.hypot(x, y); lit = np.median(g[(e > 80) & (e < 95)]); r["1 unit = %g mm, gap %g mm" % (unit, gap)] = dict(mean=float(g[e < 40].mean() / lit), worst_pixel=float(g[e < 40].max() / lit))
    m = {n: v for n, v in r.items() if "1000" in n}; return dict(leak=r, metres_are_no_worse_down_to_mm=min([float(n.split("gap ")[1][:-3]) for n, v in m.items() if v["worst_pixel"] < .05], default=None), holds=all(v["worst_pixel"] < .05 for v in r.values()))

def thin_glass_in_metres():
    """a clear sheet 0.15 to 0.002 mm thick over a checker, in metres and in millimetres: does the ray start (a fixed 1/65536 unit near the origin) break it?"""
    r = {}
    for unit in (1000, 1):
        for t in (0, .15, .015, .005, .002):
            q = 1 / unit; s = k.clean(unit); plate(s, "p", 20 * q, -5 * q, k.emission("e"));
            if t: k.mesh(s, "g", *box((-8 * q, -8 * q, .003 * q), (8 * q, 8 * q, (.003 + t) * q)), k.glass("g", 1.5))
            k.camera(s, (0, -40 * q, 100 * q), (0, 0, 0), 300, None); g = grey(s, "thin", 60, 60, 64)[20:40, 20:40]; r["1 unit = %g mm, %g mm" % (unit, t)] = float(g.mean())
    return dict(light_through=r, holds=all(abs(r["1 unit = 1000 mm, %g mm" % t] - r["1 unit = 1 mm, %g mm" % t]) < .03 for t in (.15, .015, .005, .002)))

def shared_plane_small():
    """a 20 mm part in metres: which step between two end planes stops the speckle? proofs.py found 1e-5 of the size at size 1 and 40; is it an absolute 0.015 mm close to the origin?"""
    r = {}
    for step in (0, 1e-6, 1e-5, 1e-4):
        s = k.clean(); q = .02; k.mesh(s, "a", *box((-q, -q, 0), (q * .5, q, q)), k.emission("a", (1, 0, 0))); k.mesh(s, "b", *box((-q * .5, -q * .7, 0), (q, q * .7, q * (1 - step))), k.emission("b", (0, 0, 1)))
        k.camera(s, (q * .9, -q * 2, q * 5), (0, 0, q), 85, None); c = pic(s, "plane", 160, 160, 1)[66:94, 66:94]; r["step %g of the size" % step] = float((c[..., 0] > c[..., 2]).mean())
    r["holds"] = .02 < r["step 0 of the size"] < .98 and r["step 1e-05 of the size"] == 1 and r["step 0.0001 of the size"] == 1; return r

def near_clip():
    """a new camera's near clip is 0.1 unit: does a close-up nearer than that cut the product away?"""
    d = bpy.data.cameras.new("c"); s = k.clean(); near = bpy.data.cameras.new("c").clip_start; plate(s, "p", 1, 0, k.emission("e")); c = k.camera(s, (0, 0, .08), (0, 0, 0), 50, None); a = float(grey(s, "clip", 20, 20, 1).mean()); c.data.clip_start = near; b = float(grey(s, "clip", 20, 20, 1).mean())
    return dict(default_near_clip=near, seen_with_small_clip=a, seen_with_default=b, holds=abs(near - .1) < 1e-6 and a > .9 and b == 0)

def cover_brings_nearer():
    """a clear slab in the lens path brings what lies under it nearer by t (1 - 1/n), a third of the glass: measured by the size it is seen in"""
    v = {}
    for cover in (0, 1):
        s = k.clean(1); plate(s, "dot", 9, 0, k.emission("e")); t = 10.0
        if cover: k.mesh(s, "glass", *box((-60, -60, 1), (60, 60, 1 + t)), k.glass("g", 1.5))
        k.camera(s, (0, 0, 100), (0, 0, 0), 300, None); g = grey(s, "near", 240, 240, 64); g = g / np.median(g[100:140, 100:140]); v[cover] = math.sqrt(float(g.sum()))
    near = 100 - 100 * v[0] / v[1]; return dict(nearer_mm=near, theory=10 * (1 - 1 / 1.5), holds=abs(near - 10 / 3) < .4)

def crop_window():
    """detail picture = same camera, same lens and f-stop, sensor width x (window / full), shift to the window centre: the same picture as the crop? and with a longer lens instead?"""
    def scene():
        s = k.clean(); m = k.principled("m", (.5,) * 3, Roughness=.4); t = m.node_tree; c = new(t, "ShaderNodeTexChecker", Scale=40); q = t.nodes.new("ShaderNodeTexCoord"); t.links.new(q.outputs["Object"], c.inputs["Vector"]); t.links.new(c.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Base Color"])
        plate(s, "p", 2, 0, m); k.mesh(s, "b", *box((-.1, -.1, 0), (.1, .1, .25)), k.principled("b", (.6, .2, .1))); k.card(s, "key", (1, -1, 2), (0, 0, 0), (1, 1), 60); return s, k.camera(s, (0, -1.6, 1.2), (0, 0, 0), 60, .5, (0, 0, .2))
    W, H, w, h, x, y = 480, 360, 120, 90, 300, 60                                      # window: left, top
    s, c = scene(); full = pic(s, "full", W, H, 400)[y:y + h, x:x + w]; f = w / W; sx, sy = ((x + w / 2) - W / 2) / W, (H / 2 - (y + h / 2)) / W; p = {}
    s, c = scene(); c.data.sensor_width *= f; c.data.shift_x, c.data.shift_y = sx / f, sy / f; p["smaller sensor + shift"] = pic(s, "win", w, h, 400)
    s, c = scene(); c.data.lens /= f; c.data.shift_x, c.data.shift_y = sx / f, sy / f; p["longer lens + shift"] = pic(s, "win", w, h, 400)
    s, c = scene(); s.render.use_border = s.render.use_crop_to_border = True; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = x / W, (x + w) / W, 1 - (y + h) / H, 1 - y / H; p["border render"] = pic(s, "win", W, H, 400)
    s, c = scene(); other = pic(s, "full", W, H, 400, seed=7)[y:y + h, x:x + w]; d = lambda a: float(abs(a - full).mean() / full.mean()); r = {n: d(a) for n, a in p.items()}; r["another seed"] = d(other)
    r["holds"] = r["smaller sensor + shift"] < 1.3 * r["another seed"] and r["longer lens + shift"] > 2 * r["another seed"] and r["border render"] < 1.05 * r["another seed"]; return r

def shift_keeps_view():
    """does lens shift only move the frame? the shifted picture must equal a cut from a wider one; turning the camera must not"""
    def scene(sensor, shift=(0, 0), turn=0):
        s = k.clean(); [k.mesh(s, "b%d%d" % (i, j), *box((i - .15, j - .15, 0), (i + .15, j + .15, .8)), k.emission("e%d%d" % (i, j), ((i + 2) / 4, (j + 2) / 4, .5))) for i in range(-2, 3) for j in range(-2, 3)]; c = k.camera(s, (0, -8, 5), (0, 0, 0), 50, None, None, sensor, shift)
        if turn: c.rotation_euler.rotate_axis("Y", turn)
        return pic(s, "shift", 240 if sensor == 48 else 120, 240 if sensor == 48 else 120, 64)
    wide = scene(48)[60:180, 90:210]; a = scene(24, (30 / 120, 0)); b = scene(24, (0, 0), -math.atan(30 / 120 * 24 / 50)); d = lambda q: float(abs(q - wide).mean()); return dict(shifted=d(a), turned=d(b), holds=d(a) < .004 and d(b) > 5 * d(a))

ALL = [scale_twin, unit_scale_is_display, lens_formula, small_gap, thin_glass_in_metres, shared_plane_small, near_clip, cover_brings_nearer, crop_window, shift_keeps_view]
if __name__ == "__main__": main("scale", ALL)
