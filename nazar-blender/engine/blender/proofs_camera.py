"""proofs_camera.py: solving a camera, blur by numbers, joining a render into a photo. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_camera.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mathutils import Matrix, Vector
from bpy_extras.object_utils import world_to_camera_view as w2c

def blur_formula():
    """blur disc in pixels of a point off the focus plane: rendered (100 mm lens, f/8, focus 300 mm and 2000 mm) against the camera form, f x A x |d - s| / (d x (s - f)), and the Cycles form with s in place of s - f"""
    r = {}
    for s0, ds, wide in ((300, (280, 310, 330), 36), (2000, (1500, 2600), 36)):
        for d in ds:
            s = k.clean(1); W = 300; f, A = 100, 100 / 8; one = A * abs(d - s0) / d * f / s0 / wide * W; real = f * A * abs(d - s0) / (d * (s0 - f)) / wide * W; zoom = 40 / one   # a narrower sensor so the disc is about 40 px
            z = max(zoom, 1); k.camera(s, (0, 0, d), (0, 0, 0), f, 8, focus=(0, 0, d - s0), sensor=wide / z); q = 36 / z / f * d; ball(s, "dot", q * .004, mat=k.emission("e", strength=100), n=8); g = grey(s, "bl", W, W, 400); y, x = np.mgrid[0:W, 0:W]; w = g / g.sum(); X, Y = (w * x).sum(), (w * y).sum(); D = math.sqrt(max(8 * (w * ((x - X) ** 2 + (y - Y) ** 2)).sum() - (.008 * W) ** 2, 0)); r["focus %d, point at %d" % (s0, d)] = dict(rendered_px=D / z, cycles_form=one, real_lens_form=real)
    r["holds"] = all(abs(v["rendered_px"] / v["cycles_form"] - 1) < .05 for v in r.values()); return r

def two_vanishing_points():
    """a box seen by a known camera: focal length and orientation from its edges alone (points read to 0, 0.5 and 2 px), and what a photo cropped off-centre does to it"""
    s = k.clean(); W, H = 1200, 900; s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = W, H, 100; c = k.camera(s, (2.2, -3, 1.7), (0, 0, .35), 50, None); bpy.context.view_layer.update()
    P = {(x, y, z): Vector((x * .8 - .4, y * .5 - .25, z * .7)) for x in (0, 1) for y in (0, 1) for z in (0, 1)}; px = lambda p: np.array([(q := w2c(s, c, p)).x * W, (1 - q.y) * H]); F = 50 / 36 * W; g = np.random.default_rng(0); r = {}
    def meet(lines):
        A = []; [A.append(np.cross((*a, 1), (*b, 1)) / np.hypot(*(np.cross((*a, 1), (*b, 1))[:2]))) for a, b in lines]; v = np.linalg.svd(np.array(A) * [1, 1, 1e-3])[2][-1] * [1, 1, 1e-3]; return v[:2] / v[2]
    def focal_and_axes(v1, v2, c):
        a, b = np.subtract(v1, c), np.subtract(v2, c); f2 = -float(a @ b)
        if f2 <= 0: raise ValueError("not perpendicular directions, or wrong centre")
        f = f2 ** .5; r1 = np.append(a, f); r2 = np.append(b, f); r1 /= np.linalg.norm(r1); r2 /= np.linalg.norm(r2); return f, np.stack([r1, r2, np.cross(r1, r2)], 1)
    for n, off, e in (("read exactly", 0, 0), ("read to 0.5 px", 0, .5), ("read to 2 px", 0, 2), ("cropped 100 px on the left, centre taken as the middle", 50, 0)):
        fs, turn = [], []
        for _ in range(1 if not e else 60):
            Q = {i: px(p) + g.normal(0, e, 2) if e else px(p) for i, p in P.items()}; X = meet([(Q[0, y, z], Q[1, y, z]) for y in (0, 1) for z in (0, 1)]); Y = meet([(Q[x, 0, z], Q[x, 1, z]) for x in (0, 1) for z in (0, 1)])
            f, R = focal_and_axes(X, Y, (W / 2 + off, H / 2)); fs.append(f); D = np.array(c.matrix_world.to_3x3())            # columns: camera axes in world; CV axes flip y and z
            M = np.array(D).T @ np.array([[1, 0, 0], [0, 1, 0], [0, 0, 1]], float); T = np.diag([1, -1, -1]) @ M; turn.append(max(math.degrees(math.acos(min(1, abs(float(R[:, i] @ T[:, i]))))) for i in (0, 1)))
        r[n] = dict(focal_error_percent=float(np.mean([abs(f / F - 1) for f in fs]) * 100), worst_axis_error_deg=float(np.mean(turn)))
    r["holds"] = r["read exactly"]["focal_error_percent"] < .1 and r["read exactly"]["worst_axis_error_deg"] < .1 and r["read to 0.5 px"]["focal_error_percent"] < 2; return r

def join():
    """a coloured ball put into a 'photo' of a floor with a red wall: error on the floor round the ball (in levels, standard view) for a shadow catcher laid over, the catcher pass multiplied, and the difference of two renders; with the floor modelled exactly, and modelled half as bright as in the photo"""
    def scene(obj, floor=.4, catch=False, sep=True):
        s = k.clean(); k.world(s, (.4, .45, .5), .5); f = plate(s, "floor", 6, 0, k.principled("f", (floor,) * 3, Roughness=.9)); m = k.principled("w", (.7, .06, .04), Roughness=.9); w = k.mesh(s, "wall", [(-.35, -1, 0), (-.35, 1, 0), (-.35, 1, .8), (-.35, -1, .8)], [(0, 1, 2, 3)], m); k.card(s, "key", (.7, -.5, 1.2), (0, 0, 0), (.25, .25), 25); k.camera(s, (0, -1.6, 1), (0, 0, .08), 55, None)
        if obj: ball(s, "ball", .13, (0, 0, .13), k.principled("b", (.9, .55, .05), Roughness=.5))
        if catch: f.is_shadow_catcher = True; w.hide_render = False; w.is_shadow_catcher = True; s.render.film_transparent = True; s.view_layers[0].cycles.use_pass_shadow_catcher = sep
        return s
    size = (240, 160); T = pic(scene(True), "j_true", *size, 1024); B = pic(scene(False), "j_plate", *size, 1024, seed=3); A = channels(k.render((lambda s: (setattr(s.render, "film_transparent", True), [setattr(o, "is_holdout", True) for o in s.objects if o.name in ("floor", "wall")], s)[2])(scene(True)), path("j_mask.exr"), *size, 64)); M = A["ViewLayer.Combined.A"][..., None]; near = np.zeros(M.shape[:2], bool); y, x = np.nonzero(M[..., 0] > .5); near[max(0, y.min() - 12):y.max() + 22, max(0, x.min() - 40):x.max() + 40] = True; near &= M[..., 0] < .001; r = {}
    v = lambda a: 255 * np.where(np.clip(a, 0, 1) <= .0031308, 12.92 * np.clip(a, 0, 1), 1.055 * np.clip(a, 1e-9, 1) ** (1 / 2.4) - .055); r["object changes the floor by"] = float(abs(v(T) - v(B))[near].mean())
    err = lambda a: dict(mean=float(abs(v(a) - v(T))[near].mean()), worst_5_percent=float(np.percentile(abs(v(a) - v(T))[near], 95)))
    c = shoot(scene(True, catch=True), "j_catch", *size, 1024, seed=5); C = rgb(c); al = c["ViewLayer.Combined.A"][..., None]; c0 = shoot(scene(True, catch=True, sep=False), "j_catch0", *size, 1024, seed=5); a0 = c0["ViewLayer.Combined.A"][..., None]; r["catcher laid over by alpha, pass off"] = err(rgb(c0) + (1 - a0) * B); r["catcher laid over by alpha, pass on"] = err(C + (1 - al) * B); r["catcher pass times the plate"] = err(rgb(c, "Shadow Catcher") * B) if any("Shadow Catcher" in n for n in c) else [n for n in c]
    for name, fl in (("exact floor", .4), ("floor half as bright", .2)):
        W, N = (pic(scene(o, fl), "j_%d" % o, *size, 1024, seed=8) for o in (1, 0)); r["difference, " + name] = err(M * W + (1 - M) * (B + W - N)); r["ratio, " + name] = err(M * W + (1 - M) * B * (W + 1e-4) / (N + 1e-4))
    r["holds"] = r["difference, exact floor"]["mean"] < 1.5 and r["catcher pass times the plate"]["mean"] < r["catcher laid over by alpha, pass off"]["mean"]; return r

def fit_axis():
    """does the framing change when the picture turns from wide to tall? Width of a 1 m plate as a share of the picture's width, with Sensor Fit Auto and Horizontal"""
    r = {}
    for fit in ("AUTO", "HORIZONTAL"):
        s = k.clean(); c = k.camera(s, (0, 0, 5), (0, 0, 0), 85, None); c.data.sensor_fit = fit; bpy.context.view_layer.update()
        for w, h in ((800, 600), (600, 800)): s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = w, h, 100; r["%s %dx%d" % (fit, w, h)] = float(w2c(s, c, Vector((.5, 0, 0))).x - w2c(s, c, Vector((-.5, 0, 0))).x)
    r["holds"] = abs(r["HORIZONTAL 800x600"] - r["HORIZONTAL 600x800"]) < 1e-5 and abs(r["AUTO 800x600"] - r["AUTO 600x800"]) > .05; return r

ALL = [blur_formula, two_vanishing_points, join, fit_axis]
if __name__ == "__main__": main("camera", ALL)
