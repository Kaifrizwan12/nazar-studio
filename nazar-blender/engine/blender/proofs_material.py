"""proofs_material.py: colour in, textures, bump and displacement, baking, noise, coordinates, scatter, screens. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_material.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mesh_check import box

def tex(m, im, where="Base Color", interp="Linear", uv="uv"):
    t = m.node_tree; n = t.nodes.new("ShaderNodeTexImage"); n.image = im; n.interpolation = interp
    if where is not None: t.links.new(n.outputs[0], next(x for x in t.nodes if x.type in ("BSDF_PRINCIPLED", "EMISSION")).inputs[where])
    return n
def ortho(s, w, at=(0, 0, 5), to=(0, 0, 0)): c = k.camera(s, at, to, 50, None); c.data.type = "ORTHO"; c.data.ortho_scale = w; return c
def file_image(name, a, bits=8, space="sRGB"):
    """0..1 array written as a real PNG, read back as a user would"""
    import OpenImageIO as oiio
    a = np.asarray(a); a = a[..., None].repeat(3, -1) if a.ndim == 2 else a; f = path(name); h, w = a.shape[:2]; o = oiio.ImageOutput.create(f); q = oiio.ImageSpec(w, h, 3, oiio.UINT8 if bits == 8 else oiio.UINT16); o.open(f, q); o.write_image(np.ascontiguousarray(np.round(a * (2 ** bits - 1)).astype(np.uint8 if bits == 8 else np.uint16))); o.close(); im = bpy.data.images.load(f, check_existing=False); im.colorspace_settings.name = space; return im

def colour_in():
    """a grey patch of 128 (of 255): as sRGB image, as the same image set to Non-Color, as a node colour of 0.216 and of 0.5: what does the picture show under Standard?"""
    r = {}
    for kind in ("image sRGB", "image Non-Color", "node 0.2159", "node 0.5"):
        s = k.clean(); s.view_settings.view_transform = "Standard"; v = .2159 if kind.endswith("9") else .5; m = k.emission("e", (v,) * 3)
        if "image" in kind: tex(m, file_image("grey.png", np.full((8, 8), 128 / 255), 8, "sRGB" if "sRGB" in kind else "Non-Color"), 0)
        plate(s, "p", 2, 0, m, uv=True); ortho(s, 1); r[kind] = shown(s, [(float(grey(s, "col", 8, 8, 4).mean()),) * 3], view="Standard")[0][0]
    r["holds"] = r["image sRGB"] == 128 and r["node 0.2159"] == 128 and abs(r["node 0.5"] - 188) <= 1 and r["image Non-Color"] == r["node 0.5"]; return r

def uv_true_size():
    """artwork 100 x 60 mm with a 10 mm grid, UV = x / width, y / height: how many pixels is a cell, against the plan?"""
    s = k.clean(1); a = np.ones((600, 1000)); a[::100] = 0; a[:, ::100] = 0; m = k.emission("e"); tex(m, file_image("grid.png", a), 0); o = k.mesh(s, "p", [(0, 0, 0), (100, 0, 0), (100, 60, 0), (0, 60, 0)], [(0, 1, 2, 3)], m); l = o.data.uv_layers.new(name="uv")
    for i, q in enumerate(o.data.loops): p = o.data.vertices[q.vertex_index].co; l.data[i].uv = (p.x / 100, p.y / 60)
    c = k.camera(s, (50, 30, 500), (50, 30, 0), 150, None); g = grey(s, "grid", 600, 360, 16); px = 600 * 150 / (36 * 500); x = np.nonzero(g[185] < .75)[0]; y = np.nonzero(g[:, 325] < .75)[0]; gr = lambda x: float(np.median(np.diff([q.mean() for q in np.split(x, np.nonzero(np.diff(x) > 1)[0] + 1)]))); return dict(cell_x_px=gr(x), cell_y_px=gr(y), plan_px=10 * px, holds=abs(gr(x) - 10 * px) < 1 and abs(gr(y) - 10 * px) < 1)

def texture_size():
    """fine line art seen at a slant: texture at 0.5, 1, 2 and 8 texels per render pixel, at 16 and 256 samples, against 8 x at 4096 samples"""
    r = {}; P = 128
    def art(n): y, x = np.mgrid[:n * 8, :n * 8] / (n * 8); f = (np.sin(2 * math.pi * 24 * (x + .3 * y)) > .3) * 1.; return f.reshape(n, 8, n, 8).mean((1, 3))
    def one(q, spp): s = k.clean(); m = k.emission("e"); tex(m, image("a", art(int(P * q))), 0); plate(s, "p", 1, 0, m, uv=True); c = k.camera(s, (0, -.5, 3), (0, 0, 0), 100, None); return grey(s, "tex", P, P, spp)[10:-10, 10:-10]
    ref = one(8, 4096)
    for spp in (16, 256):
        for q in (.5, 1, 2, 4, 8): a = one(q, spp); r["%g texels per pixel, %d samples" % (q, spp)] = dict(error=float(abs(a - ref).mean()), line_contrast=float(a.std() / ref.std()), megabytes=(P * q) ** 2 * 16 / 1e6)
    e = lambda q: r["%g texels per pixel, 256 samples" % q]["error"]; r["holds"] = e(.5) > .15 and e(1) > .05 and e(2) < .03 and e(4) < .01; return r

def _groove(s, mode, d=.0005, Dist=None, img=None, interp="Linear"):
    """ball of 50 mm with 16 grooves of 0.5 mm, metre scene"""
    m = k.principled("m", (.5,) * 3, Roughness=.5); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); c = t.nodes.new("ShaderNodeTexCoord"); x = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["Object"], x.inputs[0]); q = t.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 2 * math.pi * 16 / .05; t.links.new(x.outputs[2], q.inputs[0]); w = t.nodes.new("ShaderNodeMath"); w.operation = "SINE"; t.links.new(q.outputs[0], w.inputs[0]); h = t.nodes.new("ShaderNodeMath"); h.operation = "MULTIPLY_ADD"; h.inputs[1].default_value = h.inputs[2].default_value = .5; t.links.new(w.outputs[0], h.inputs[0])
    o = ball(s, "b", .025, (0, 0, 0), m, 256 if mode == "displacement" else 96)
    if mode == "bump": u = new(t, "ShaderNodeBump", Distance=d if Dist is None else Dist); t.links.new(h.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
    if mode != "bump" and mode != "none": u = new(t, "ShaderNodeDisplacement", Scale=d); t.links.new(h.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], node(m, "OUTPUT_MATERIAL").inputs["Displacement"]); m.displacement_method = "DISPLACEMENT" if "displacement" == mode else "BUMP"
    k.card(s, "key", (.3, -.05, .4), (0, 0, 0), (.03, .03), 5); k.camera(s, (0, -.4, 0), (0, 0, 0), 230, None); return m

def bump_or_displacement():
    """grooves of 0.5 mm on a ball: does Bump, or Displacement left at Bump Only, change the outline? and is the Bump node's Distance the real height?"""
    r = {}; pics = {}
    for mode in ("none", "bump", "bump only setting", "displacement"):
        s = k.clean(); _groove(s, mode); c = shoot(s, "dis", 200, 200, 64); m = s.objects["b"]; s.render.film_transparent = True; al = next(v for n, v in shoot(s, "dis", 200, 200, 16).items() if n.endswith("Combined.A")) > .5; pics[mode] = rgb(c).mean(2); w = al.sum(1); r[mode] = dict(outline_wobble_px=float(np.abs(np.diff(w[40:160].astype(float), 2)).mean()), pixels=int(al.sum())); pics[mode + "a"] = al
    y, x = np.mgrid[:200, :200] - 99.5; face = np.hypot(x, y) < 50; d = lambda a, b: float(abs(pics[a] - pics[b])[face].mean() / pics[b][face].mean()); r["bump_outline_pixels_changed"] = int((pics["bumpa"] != pics["nonea"]).sum()); r["displacement_outline_pixels_changed"] = int((pics["displacementa"] != pics["nonea"]).sum()); r["bump_only_against_bump"] = d("bump only setting", "bump"); s = k.clean(); _groove(s, "bump"); q = grey(s, "dis", 200, 200, 64, seed=5); r["noise_bar_other_seed"] = float(abs(q - pics["bump"])[face].mean() / pics["bump"][face].mean()); r["bump_against_displacement"] = d("bump", "displacement"); r["nothing_against_displacement"] = d("none", "displacement")
    for f in (.5, 2): s = k.clean(); _groove(s, "bump", Dist=.0005 * f); a = grey(s, "dis", 200, 200, 64); r["bump with %g x the height, against displacement" % f] = float(abs(a - pics["displacement"])[face].mean() / pics["displacement"][face].mean())
    r["default_bump_distance"] = new(bpy.data.materials["m"].node_tree, "ShaderNodeBump").inputs["Distance"].default_value
    r["holds"] = r["bump_outline_pixels_changed"] == 0 < r["displacement_outline_pixels_changed"] and r["bump_only_against_bump"] < .12 and r["bump_against_displacement"] < min(r["bump with 0.5 x the height, against displacement"], r["bump with 2 x the height, against displacement"]); return r

def bump_pitch():
    """sine relief under low light: bump against true relief at 1 to 16 pixels per wave, on the face (no outline), with gentle and with steep waves"""
    r = {}; P = 96
    for px in (1, 2, 4, 8, 16):
        for low, steep in ((30, .25), (12, .25), (30, 1), (12, 1)):
            q = []
            for kind in ("mesh", "bump"):
                s = k.clean(1); W = P / 10; pitch = px / 10; A = steep * pitch / (2 * math.pi); m = k.principled("m", (.5,) * 3, Roughness=.6); t = m.node_tree; n = int(W * 1.1 / pitch * 16); x = np.linspace(-W * .55, W * .55, n + 1)
                if kind == "mesh": V = np.array([(a, y, A * math.sin(2 * math.pi * a / pitch)) for y in (-W, W) for a in x]); fast_mesh(s, "p", V, np.array([(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]), m, True)
                else: plate(s, "p", W * 2, 0, m); c = t.nodes.new("ShaderNodeTexCoord"); X = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["Object"], X.inputs[0]); a = t.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 2 * math.pi / pitch; t.links.new(X.outputs[0], a.inputs[0]); w = t.nodes.new("ShaderNodeMath"); w.operation = "SINE"; t.links.new(a.outputs[0], w.inputs[0]); u = new(t, "ShaderNodeBump", Distance=A); t.links.new(w.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], node(m, "BSDF_PRINCIPLED").inputs["Normal"])
                e = math.radians(low); d = bpy.data.lights.new("sun", "SUN"); d.energy = 5; d.angle = .02; o = bpy.data.objects.new("sun", d); o.location = (math.cos(e), 0, math.sin(e)); k.aim(o, (0, 0, 0)); s.collection.objects.link(o); k.to_group(s, o, "sun"); k.camera(s, (0, 0, 100), (0, 0, 0), 36 * 100 / W, None); q.append(grey(s, "pit", P, 24, 256))
            r["%g px per wave, slope %g, light at %d degrees" % (px, steep, low)] = dict(difference=float(abs(q[0] - q[1]).mean() / q[0].mean()), brightness=float(q[1].mean() / q[0].mean()))
    r["holds"] = all((v["difference"] < .06) if "slope 0.25" in n else (v["brightness"] > 1.3) for n, v in r.items() if not ("slope 1" in n and "30" in n)); return r

def bit_depth():
    """slow height ramp as 8 bit Linear, 8 bit Cubic, 16 bit Linear and 16 bit Cubic under Bump on a polished face: how rough is the shading against the formula? (steps)"""
    r = {}; n = 256; u = (np.arange(n) + .5) / n; H = np.tile(.5 + .4 * np.sin(2 * math.pi * u), (n, 1)); pics = {}
    for kind in ("8 Linear", "8 Cubic", "16 Linear", "16 Cubic", "float formula"):
        s = k.clean(); m = k.principled("m", (.8,) * 3, Metallic=1, Roughness=.2); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); plate(s, "p", 1, 0, m, uv=True)
        if kind[0] == "f": c = t.nodes.new("ShaderNodeTexCoord"); X = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["UV"], X.inputs[0]); a = t.nodes.new("ShaderNodeMath"); a.operation = "MULTIPLY"; a.inputs[1].default_value = 2 * math.pi; t.links.new(X.outputs[0], a.inputs[0]); w = t.nodes.new("ShaderNodeMath"); w.operation = "SINE"; t.links.new(a.outputs[0], w.inputs[0]); q = t.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = .4; t.links.new(w.outputs[0], q.inputs[0]); src = q.outputs[0]
        else: src = tex(m, file_image("h%s.png" % kind[:2].strip(), H, int(kind.split()[0]), "Non-Color"), None, kind.split()[1]).outputs[0]
        v = new(t, "ShaderNodeBump", Distance=.03); t.links.new(src, v.inputs["Height"]); t.links.new(v.outputs[0], b.inputs["Normal"]); k.card(s, "key", (0, 2, 2), (0, 0, 0), (1, 1), 50); k.camera(s, (0, -2, 2), (0, 0, 0), 100, None); pics[kind] = grey(s, "bit", 256, 64, 64)[20:44, 30:226]
    f = pics.pop("float formula"); r = {n: float(abs(a - f).mean() / f.mean()) for n, a in pics.items()}; r["holds"] = r["8 Linear"] > 3 * r["16 Cubic"] and r["16 Cubic"] < .03; return r

def groove_mesh():
    """a sharp V groove at 30 degrees across the grid, as mesh relief: edges running along the groove against a square grid: how uneven is the brightness along the groove?"""
    r = {}
    def h(d): return -.02 * np.maximum(0, 1 - abs(d) / .03)
    for kind, n in (("grid", 40), ("grid", 80), ("grid", 160), ("grid", 320), ("edges along the groove", 0)):
        s = k.clean(); m = k.principled("m", (.6,) * 3, Roughness=.4); a = math.radians(30); D = lambda X, Y: Y * math.cos(a) - X * math.sin(a)
        if n: plate(s, "p", 1, 0, m, n=n, height=lambda X, Y: h(D(X, Y))); [setattr(q, "use_smooth", False) for q in s.objects["p"].data.polygons]
        else: ds = [-.6, -.03, 0, .03, .6]; V = [(t * math.cos(a) - d * math.sin(a), t * math.sin(a) + d * math.cos(a), float(h(np.array(d)))) for d in ds for t in (-.8, .8)]; k.mesh(s, "p", V, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(4)], m)
        d = bpy.data.lights.new("sun", "SUN"); d.energy = 3; q = bpy.data.objects.new("sun", d); q.location = (-.5, 1, 1); k.aim(q, (0, 0, 0)); s.collection.objects.link(q); k.to_group(s, q, "sun"); ortho(s, .8); g = grey(s, "gro", 320, 320, 64); t = np.linspace(-.25, .25, 400); X = lambda d: ((t * math.cos(a) - d * math.sin(a)) / .8 * 320 + 160).astype(int); Y = lambda d: (160 - (t * math.sin(a) + d * math.cos(a)) / .8 * 320).astype(int); L = np.mean([g[Y(d), X(d)] for d in (-.018, -.015, -.012)], 0); r[kind + (" %d" % n if n else "")] = dict(unevenness=float(L.std() / L.mean()), cells_across_the_groove=.06 * n if n else 2)
    v = list(r.values()); r["holds"] = v[-1]["unevenness"] < .03 and v[0]["unevenness"] > 3 * v[-1]["unevenness"]; return r

def bake_rules():
    """baking: unset height, margin, and cage extrusion on a low block under a high one with a 0.2 mm boss and a 0.1 mm gap (millimetres)"""
    r = {}
    def image_for(o, w, h, name="bake"):
        im = bpy.data.images.new(name, w, h, float_buffer=True, is_data=True); m = o.data.materials[0]; n = m.node_tree.nodes.new("ShaderNodeTexImage"); n.image = im; m.node_tree.nodes.active = n; return im
    def pixels(im): a = np.empty(im.size[0] * im.size[1] * 4, np.float32); im.pixels.foreach_get(a); return a.reshape(im.size[1], im.size[0], 4)
    s = k.clean(1); o = plate(s, "p", 10, 0, k.emission("e", (1, .5, .2)), uv=True); [setattr(l, "uv", [.25 + .5 * c for c in l.uv]) for l in o.data.uv_layers[0].data]; o.select_set(True); bpy.context.view_layer.objects.active = o; s.cycles.samples = 4
    for mg in (0, 16): im = image_for(o, 64, 64, "m%d" % mg); bpy.ops.object.bake(type="EMIT", margin=mg, use_clear=True); r["pixels filled at margin %d" % mg] = int((pixels(im)[..., 0] > .5).sum())
    s.render.bake.margin = 0; im = image_for(o, 64, 64, "u"); bpy.ops.object.bake(type="EMIT", use_clear=True); r["pixels filled, margin left out, scene margin 0"] = int((pixels(im)[..., 0] > .5).sum())
    s.render.bake.margin = 16; im = image_for(o, 64, 64, "v"); bpy.ops.object.bake(type="EMIT", use_clear=True); r["pixels filled, margin left out, scene margin 16"] = int((pixels(im)[..., 0] > .5).sum())
    f = path("bake_out.png"); q = bpy.ops.object.bake(type="EMIT", save_mode="EXTERNAL", filepath=f, width=64, height=64); r["save_mode EXTERNAL from a script"] = [str(q), "file" if [x for x in os.listdir(os.path.dirname(f)) if x.startswith("bake_out")] else "no file"]
    for ex in (0, .11, .35, 3.0):
        s = k.clean(1); s.cycles.samples = 4; low = plate(s, "low", 10, 0, k.emission("l", (0, 0, 0)), uv=True); hi = k.mesh(s, "hi", *box((-6, -6, -1), (6, 6, .1)), k.emission("h", (0, 1, 0))); boss = k.mesh(s, "boss", *box((-2, -2, .1), (2, 2, .3)), k.emission("b", (1, 0, 0))); over = k.mesh(s, "neighbour", *box((-6, 3, 1.5), (6, 6, 2)), k.emission("n", (0, 0, 1))); im = image_for(low, 64, 64, "c")
        for q in (hi, boss, over, low): q.select_set(True)
        bpy.context.view_layer.objects.active = low
        try: bpy.ops.object.bake(type="EMIT", use_selected_to_active=True, cage_extrusion=ex, margin=0, use_clear=True); p = pixels(im); r["extrusion %g" % ex] = dict(boss=float((p[..., 0] > .5).mean()), ground=float((p[..., 1] > .5).mean()), neighbour_by_mistake=float((p[..., 2] > .5).mean()), empty=float((p[..., :3].max(2) < .5).mean()))
        except RuntimeError as x: r["extrusion %g" % ex] = str(x)[:120]
    r["want"] = dict(boss=.16, ground=.84); a = r["extrusion 0.35"]; r["holds"] = abs(a["boss"] - .16) < .02 and a["neighbour_by_mistake"] == 0 and r["extrusion 3"]["neighbour_by_mistake"] > .1 and r["extrusion 0.11"]["boss"] < .1; return r

def noise_detail():
    """noise on a plate: smallest octave = 1 / (scale x 2^detail). Difference to detail 15 when that octave is 8, 4, 2, 1 pixels wide, and the time"""
    r = {}; P = 200; Sc = 5.0                                                                 # plate of 1 unit over 200 px
    def one(det, spp=256): s = k.clean(); m = k.emission("e"); t = m.node_tree; n = new(t, "ShaderNodeTexNoise", Scale=Sc, Detail=det); c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], node(m, "EMISSION").inputs[1]); plate(s, "p", 2, 0, m); ortho(s, 1); t0 = time.time(); g = grey(s, "noi", P, P, spp); return g, time.time() - t0
    ref, tr = one(15)
    for px in (16, 8, 4, 2, 1, .5): d = math.log2(P / (Sc * px)); g, t = one(d); r["smallest octave %g px (detail %.1f)" % (px, d)] = dict(difference=float(abs(g - ref).mean() / ref.mean()), detail_lost=float(1 - (g * 1.).std() / ref.std()), seconds=t)
    r["detail 15 seconds"] = tr; r["holds"] = r["smallest octave 2 px (detail 4.3)"]["difference"] < .01; return r

def coordinates():
    """a 1 x 1 x 3 block: is a checker stretched by Generated coordinates, by Object coordinates with scale left at 3, and right after the scale is applied? cell height / width"""
    r = {}
    for kind in ("Generated", "Object, scale left", "Object, scale applied"):
        s = k.clean(); m = k.emission("e"); t = m.node_tree; c = new(t, "ShaderNodeTexChecker", Scale=8); q = t.nodes.new("ShaderNodeTexCoord"); a = t.nodes.new("ShaderNodeVectorMath"); a.operation = "ADD"; a.inputs[1].default_value = (.013,) * 3; t.links.new(q.outputs[kind.split(",")[0]], a.inputs[0]); t.links.new(a.outputs[0], c.inputs["Vector"]); c.inputs[1].default_value, c.inputs[2].default_value = (0, 0, 0, 1), (1, 1, 1, 1); t.links.new(c.outputs[0], node(m, "EMISSION").inputs[0])
        z = 1 if "left" in kind else 3; o = k.mesh(s, "b", *box((-.5, -.5, -.5 * z), (.5, .5, .5 * z)), m); o.scale.z = 3 / z; ortho(s, 3.2, (0, -5, 0)); g = grey(s, "coo", 320, 320, 16) > .5; X = np.nonzero(np.diff(g[163, 115:205].astype(int)))[0]; Y = np.nonzero(np.diff(g[15:305, 163].astype(int)))[0]; r[kind] = float(np.median(np.diff(Y)) / np.median(np.diff(X)))
    r["holds"] = r["Generated"] > 2.8 and r["Object, scale left"] > 2.8 and abs(r["Object, scale applied"] - 1) < .1; return r

def scatter_scale():
    """a 20 mm ball half in light: Subsurface Scale at the default 0.05 (metres) against 0.001: how far does red leak past the shadow line? (light on the dark side / light side)"""
    r = {}
    for sc in (.05, .01, .001, .0002):
        s = k.clean(); m = k.principled("w", (.8, .6, .5), Subsurface_Weight=1, Subsurface_Scale=sc, Specular_IOR_Level=0); m.node_tree.nodes["Principled BSDF"].subsurface_method = "RANDOM_WALK"; ball(s, "b", .01, (0, 0, 0), m, 48); k.card(s, "key", (.5, 0, 0), (0, 0, 0), (.02, .02), 5); k.camera(s, (0, -.4, 0), (0, 0, 0), 500, None); p = pic(s, "sss", 120, 120, 256)[50:70]; r["scale %g" % sc] = dict(dark_side_red=float(p[:, 20:45, 0].mean() / p[:, 70:100, 0].mean()), dark_side_blue=float(p[:, 20:45, 2].mean() / p[:, 70:100, 2].mean()))
    r["default"] = float(k.principled("d").node_tree.nodes["Principled BSDF"].inputs["Subsurface Scale"].default_value); r["holds"] = r["scale 0.05"]["dark_side_red"] > .05 > .002 > r["scale 0.001"]["dark_side_red"]; return r

def screen():
    """a lit screen as one surface (Emission + Coat) against a glass pane 0.5 mm above an emitter: brightness of a patch head on and at 60 degrees; and does Emission 1.0 come out as 1.0?"""
    r = {}
    for deg in (0, 60):
        for kind in ("no cover", "one surface", "pane above"):
            s = k.clean(1); m = k.principled("m", (0, 0, 0), Roughness=.5, Specular_IOR_Level=0, Emission_Strength=1.0, Coat_Weight=1.0 if kind == "one surface" else 0, Coat_Roughness=0); node(m, "BSDF_PRINCIPLED").inputs["Emission Color"].default_value = (1, .5, .2, 1); plate(s, "p", 40, 0, m)
            if kind == "pane above": k.mesh(s, "g", *box((-60, -60, .5), (60, 60, 1.2)), k.glass("g", 1.5))
            a = math.radians(deg); k.camera(s, (0, -500 * math.sin(a), 500 * math.cos(a)), (0, 0, 0), 2000, None); r["%s at %d" % (kind, deg)] = [float(v) for v in pic(s, "scr", 20, 20, 256)[6:14, 6:14].mean((0, 1))]
    r["holds"] = abs(r["no cover at 0"][1] - .5) < .002 and abs(r["one surface at 0"][0] / r["pane above at 0"][0] - 1) < .06; return r

def map_direction():
    """light from the left on a raised bump, as Bump and as an OpenGL normal map: is the left side the bright one? and Invert?"""
    r = {}; n = 128; y, x = np.mgrid[:n, :n] / n - .5; h = np.maximum(0, .2 - np.hypot(x, y)); gx, gy = np.gradient(h, 1 / n)[::-1]; q = np.stack([-gx, -gy, np.ones_like(gx)], -1); q /= np.linalg.norm(q, axis=2, keepdims=True); N = q * .5 + .5
    for kind in ("bump", "bump inverted", "normal map", "normal map, green turned over", "normal map as sRGB"):
        s = k.clean(); m = k.principled("m", (.5,) * 3); t = m.node_tree; plate(s, "p", 1, 0, m, uv=True); b = node(m, "BSDF_PRINCIPLED")
        if "bump" in kind: i = tex(m, image("h", h), None); u = new(t, "ShaderNodeBump", Distance=1); u.invert = "inv" in kind; t.links.new(i.outputs[0], u.inputs["Height"])
        else: M = N.copy(); M[..., 1] = 1 - M[..., 1] if "green" in kind else M[..., 1]; i = tex(m, file_image("n.png", M[::-1], 16, "sRGB" if "sRGB" in kind else "Non-Color"), None); u = new(t, "ShaderNodeNormalMap"); u.uv_map = "uv"; t.links.new(i.outputs[0], u.inputs["Color"])
        t.links.new(u.outputs[0], b.inputs["Normal"]); v = []
        for at in ((-3, 0, 3), (0, 3, 3)):
            for o in [o for o in s.objects if o.type == "LIGHT"]: s.collection.objects.unlink(o)
            k.card(s, "key%d" % len(v), at, (0, 0, 0), (.2, .2), 200); ortho(s, 1); g = grey(s, "dir", 64, 64, 64); v.append(float(g[28:36, 20:28].mean() - g[28:36, 36:44].mean()) if len(v) == 0 else float(g[20:28, 28:36].mean() - g[36:44, 28:36].mean()))
        r[kind] = dict(left_minus_right=v[0], top_minus_bottom=v[1], flat_corner=float(g[2:8, 2:8].mean()))
    r["holds"] = min(r["bump"].values()) > 0 and min(r["normal map"].values()) > 0 and r["bump inverted"]["left_minus_right"] < 0 and r["normal map, green turned over"]["top_minus_bottom"] < 0 < r["normal map, green turned over"]["left_minus_right"] and abs(r["normal map"]["left_minus_right"] / r["bump"]["left_minus_right"] - 1) < .1; return r

def node_cost():
    """render time of a cube that fills the picture: plain, with the Bevel node, with the Ambient Occlusion node, and with real bevels (seconds, best of 3)"""
    r = {}
    for n in ("plain", "bevel node", "ambient occlusion node", "real bevel"):
        s = k.clean(); k.world(s, (1, 1, 1), .5); m = k.principled("m", (.6, .5, .4)); q = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); o = k.mesh(s, "c", *box((-1, -1, -1), (1, 1, 1)), m); k.card(s, "key", (2, -3, 3), (0, 0, 0), (1, 1), 300); k.camera(s, (2.4, -3.2, 2.2), (0, 0, 0), 70, None)
        if n == "bevel node": e = new(q, "ShaderNodeBevel", Radius=.1); q.links.new(e.outputs[0], b.inputs["Normal"])
        if n == "ambient occlusion node": e = new(q, "ShaderNodeAmbientOcclusion", Distance=1); e.inputs["Color"].default_value = (.6, .5, .4, 1); q.links.new(e.outputs["Color"], b.inputs["Base Color"])
        if n == "real bevel": v = o.modifiers.new("b", "BEVEL"); v.width, v.segments = .1, 4
        t = []
        for _ in range(3): a = time.time(); k.render(s, path("cost.exr"), 320, 240, 128); t.append(time.time() - a)
        r[n] = min(t)
    r["holds"] = r["bevel node"] > 1.1 * r["plain"] and r["ambient occlusion node"] > 1.1 * r["plain"]; return r

def dicing():
    """adaptive subdivision (4.5: Experimental) of a wavy plate at 4, 2, 1 and 0.5 px: seconds, highest memory of the process, and difference to the finest"""
    r, P = {}, {}
    for rate in (4, 2, 1, .5):
        s = k.clean(); s.cycles.feature_set = "EXPERIMENTAL"; m = k.principled("m", (.5, .5, .5), Roughness=.6); q = m.node_tree; m.displacement_method = "DISPLACEMENT"; o = plate(s, "p", 1, 0, m, uv=True); b = o.modifiers.new("s", "SUBSURF"); b.subdivision_type = "SIMPLE"; o.cycles.use_adaptive_subdivision = True; s.cycles.dicing_rate = rate; s.cycles.max_subdivisions = 12
        c, n, d = q.nodes.new("ShaderNodeTexCoord"), new(q, "ShaderNodeTexNoise", Scale=30, Detail=3), new(q, "ShaderNodeDisplacement", Scale=.03); q.links.new(c.outputs["UV"], n.inputs["Vector"]); q.links.new(n.outputs[0], d.inputs["Height"]); q.links.new(d.outputs[0], node(m, "OUTPUT_MATERIAL").inputs["Displacement"]); k.card(s, "key", (1, 0, .4), (0, 0, 0), (.1, .1), 20); k.camera(s, (0, 0, 2), (0, 0, 0), 72, None); t = time.time(); P[rate] = grey(s, "dice", 500, 500, 32); r["%g px" % rate] = dict(seconds=time.time() - t, peak_mb=peak_mb())
    for q in (4, 2, 1): r["%g px" % q]["difference to 0.5 px"] = float(abs(P[q] - P[.5]).mean() / P[.5].mean())
    r["holds"] = r["0.5 px"]["peak_mb"] > r["1 px"]["peak_mb"] > r["2 px"]["peak_mb"] and r["2 px"]["difference to 0.5 px"] > r["1 px"]["difference to 0.5 px"]; return r

ALL = [dicing, colour_in, uv_true_size, texture_size, bump_or_displacement, bump_pitch, bit_depth, groove_mesh, bake_rules, noise_detail, coordinates, scatter_scale, screen, map_direction, node_cost]          # dicing first: the memory peak counts for the whole process
if __name__ == "__main__": main("material", ALL)
