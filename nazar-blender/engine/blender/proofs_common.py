"""proofs_common.py: what the proofs_<area>.py files share. Not a test itself.

Each proof is a function: its docstring is the question, it returns the measured numbers and "holds" (True or False). `main` runs them, writes
proofs_<area>.json into the out folder, keeps results of earlier runs, and a proof whose own setup breaks is written down as "error", never as evidence."""
import ctypes, json, math, os, sys, time, traceback
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [p for p in (HERE, os.path.dirname(HERE)) if p not in sys.path]
import bpy, numpy as np
import scene_kit as k

OUT = "."
def path(n): return os.path.join(OUT, n)

def channels(p):
    """every channel of an EXR (also of one part per pass) as {name: 2D float array}"""
    import OpenImageIO as oiio
    ch, i, sub = {}, oiio.ImageInput.open(p), 0
    while i.seek_subimage(sub, 0):
        s = i.spec(); a = np.asarray(i.read_image(sub, 0, 0, s.nchannels, "float")).reshape(s.height, s.width, s.nchannels); sub += 1
        for n, name in enumerate(s.channelnames): ch[name] = a[..., n]
    i.close(); return ch

def rgb(ch, name="Combined"):
    q = {n.rsplit(".", 1)[-1]: c for n, c in ch.items() if n.split(".")[-2:-1] == [name]}
    return np.stack([q[c] for c in ("RGB" if "R" in q else "XYZ")], -1)

def shoot(s, name, w=160, h=160, spp=64, **a): return channels(k.render(s, path(name + ".exr"), w, h, spp, **a))
def pic(s, name, w=160, h=160, spp=64, **a): return rgb(shoot(s, name, w, h, spp, **a))
def grey(s, name, w=160, h=160, spp=64, **a): return pic(s, name, w, h, spp, **a).mean(2)

def read8(p):
    """a PNG or JPEG as it is stored, 0-255"""
    import OpenImageIO as oiio
    b = oiio.ImageBuf(p); s = b.spec(); return np.asarray(b.get_pixels(oiio.UINT8)).reshape(s.height, s.width, s.nchannels)[..., :3].astype(int)

def shown(s, linear, name="shown.png", view=None):
    """what the screen shows for linear colours: list of (r, g, b) -> list of 0-255 values, through the scene's view transform"""
    if view: s.view_settings.view_transform = view
    n = len(linear); im = bpy.data.images.new("lin", 8 * n, 8, float_buffer=True); a = np.ones((8, 8 * n, 4), np.float32)
    for i, c in enumerate(linear): a[:, 8 * i:8 * i + 8, :3] = c
    im.colorspace_settings.name = "Linear Rec.709"; im.pixels.foreach_set(a.ravel()); im.update()
    f = s.render.image_settings; f.file_format, f.color_mode, f.color_depth = "PNG", "RGB", "8"; s.render.dither_intensity = 0
    im.save_render(path(name), scene=s); q = read8(path(name)); return [q[4, 8 * i + 4].tolist() for i in range(n)]

def image(name, a, space="Non-Color"):
    """numpy H x W or H x W x 3 (row 0 = bottom, as Blender stores it) -> a float image"""
    a = np.asarray(a, np.float32); a = a[..., None].repeat(3, -1) if a.ndim == 2 else a; h, w = a.shape[:2]
    im = bpy.data.images.new(name, w, h, float_buffer=True); im.colorspace_settings.name = space
    im.pixels.foreach_set(np.concatenate([a, np.ones((h, w, 1), np.float32)], -1).ravel()); im.update(); return im

def plate(s, name, size, z, mat, x=0, y=0, n=1, height=None, uv=False):
    """flat square, or an n x n grid; height(x, y) makes relief"""
    r = size / 2; t = np.linspace(-r, r, n + 1); X, Y = np.meshgrid(t, t); Z = np.zeros_like(X) if height is None else height(X, Y); m = n + 1
    V = np.stack([X + x, Y + y, Z + z], -1).reshape(-1, 3); a = (np.arange(n)[:, None] * m + np.arange(n)).ravel(); F = np.stack([a, a + 1, a + 1 + m, a + m], -1)
    o = fast_mesh(s, name, V, F, mat, height is not None)
    if uv:
        l = o.data.uv_layers.new(name="uv"); v = np.empty(len(o.data.loops), np.int32); o.data.loops.foreach_get("vertex_index", v)
        l.data.foreach_set("uv", np.stack([(X.ravel()[v] + r) / size, (Y.ravel()[v] + r) / size], -1).astype(np.float32).ravel())
    return o

def fast_mesh(s, name, V, F, mat=None, smooth=False):
    """quads or triangles as arrays; much faster than from_pydata"""
    V, F = np.asarray(V, np.float32), np.asarray(F, np.int32); c = F.shape[1]; m = bpy.data.meshes.new(name)
    m.vertices.add(len(V)); m.vertices.foreach_set("co", V.ravel()); m.loops.add(F.size); m.loops.foreach_set("vertex_index", F.ravel())
    m.polygons.add(len(F)); m.polygons.foreach_set("loop_start", np.arange(0, F.size, c, np.int32)); m.update(calc_edges=True); m.validate()
    m.polygons.foreach_set("use_smooth", np.full(len(m.polygons), smooth)); o = bpy.data.objects.new(name, m); s.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o

def ball(s, name, r, at=(0, 0, 0), mat=None, n=48, smooth=True, scale=(1, 1, 1)):
    V, F = [], []
    for i in range(n + 1):
        for j in range(2 * n):
            t, p = math.pi * i / n, math.pi * j / n; V.append((math.sin(t) * math.cos(p) * r * scale[0] + at[0], math.sin(t) * math.sin(p) * r * scale[1] + at[1], math.cos(t) * r * scale[2] + at[2]))
    for i in range(n):
        for j in range(2 * n): F.append((i * 2 * n + j, (i + 1) * 2 * n + j, (i + 1) * 2 * n + (j + 1) % (2 * n), i * 2 * n + (j + 1) % (2 * n)))
    import bmesh
    b = bmesh.new(); vs = [b.verts.new(v) for v in V]
    for f in F: b.faces.new([vs[i] for i in f])
    bmesh.ops.remove_doubles(b, verts=b.verts, dist=r * 1e-6); m = bpy.data.meshes.new(name); b.to_mesh(m); b.free()
    m.polygons.foreach_set("use_smooth", [smooth] * len(m.polygons)); o = bpy.data.objects.new(name, m); s.collection.objects.link(o)
    if mat: m.materials.append(mat)
    return o

def turned(s, name, profile, mat=None, n=96, smooth=True):
    """profile [(radius, z)] turned round Z; the first and last point may sit on the axis (radius 0). Outward when the profile runs from bottom to top."""
    V, F, ring = [], [], []
    for r, z in profile:
        ring.append(len(V)); V += [(0, 0, z)] if r == 0 else [(r * math.cos(2 * math.pi * j / n), r * math.sin(2 * math.pi * j / n), z) for j in range(n)]
    for (a, (ra, _)), (b, (rb, _)) in zip(zip(ring, profile), list(zip(ring, profile))[1:]):
        for j in range(n):
            q = (j + 1) % n; F.append(tuple(dict.fromkeys(((a if ra == 0 else a + j), (a if ra == 0 else a + q), (b if rb == 0 else b + q), (b if rb == 0 else b + j)))))
    F = [f for f in F if len(f) > 2]; return k.mesh(s, name, V, F, mat, smooth)

def new(t, kind, **v):
    """a node with its values: new(tree, 'ShaderNodeBump', Distance=.1)"""
    n = t.nodes.new(kind)
    for a, b in v.items(): n.inputs[a.replace("_", " ")].default_value = b
    return n

def node(m, kind): return next(n for n in m.node_tree.nodes if n.type == kind)

def peak_mb():
    """highest memory of this process so far (Windows); elsewhere from resource"""
    if os.name != "nt":
        import resource; return resource.getrusage(resource.RUSAGE_SELF).ru_maxrss / 1024
    class C(ctypes.Structure): _fields_ = [("cb", ctypes.c_uint32), ("faults", ctypes.c_uint32)] + [(n, ctypes.c_size_t) for n in "peak now a b c d page peakpage".split()]
    c = C(); c.cb = ctypes.sizeof(C); h = ctypes.windll.kernel32.GetCurrentProcess; h.restype = ctypes.c_void_p
    ctypes.windll.psapi.GetProcessMemoryInfo(ctypes.c_void_p(h()), ctypes.byref(c), c.cb); return c.peak / 1e6

def clean_json(o):
    if isinstance(o, dict): return {str(a): clean_json(b) for a, b in o.items()}
    if isinstance(o, (list, tuple)): return [clean_json(b) for b in o]
    if isinstance(o, (bool, np.bool_)): return bool(o)
    if isinstance(o, np.ndarray): return clean_json(o.tolist())
    if isinstance(o, (float, np.floating)): return float("%.5g" % o)
    if isinstance(o, np.integer): return int(o)
    return o

def main(area, ALL):
    global OUT
    a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); os.makedirs(OUT, exist_ok=True); f = path("proofs_%s.json" % area)
    res = json.load(open(f)) if os.path.exists(f) else {}; res["blender"] = bpy.app.version_string; names = {q.__name__ for q in ALL}
    if set(a[1:]) - names: raise SystemExit("no such proof: %s" % sorted(set(a[1:]) - names))
    for q in ALL:
        if a[1:] and q.__name__ not in a[1:]: continue
        t = time.time()
        try: r = q()
        except Exception: r = dict(error=traceback.format_exc()[-900:], holds=None)
        res[q.__name__] = dict(question=" ".join(q.__doc__.split()), **clean_json(r), seconds=round(time.time() - t, 1)); print("PROOF", q.__name__, json.dumps(res[q.__name__]), flush=True)
        json.dump(res, open(f, "w"), indent=1)
    bad = [n for n, v in res.items() if isinstance(v, dict) and not v.get("holds")]; print("DOES NOT HOLD:", bad or "none")
