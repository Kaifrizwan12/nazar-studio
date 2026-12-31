"""proofs.py: the rules of this kit that can be measured, tested on plain objects. Run it again after every Blender update.

  blender -b --factory-startup --python-exit-code 1 -P proofs.py -- <out folder> [name ...]
Writes proofs.json: what was measured, what theory says, holds or not. About a minute on a laptop processor."""
import json, math, os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
import bpy, numpy as np
import scene_kit as k, light_layers, picture_check, render_numbers as rn
from mesh_check import box

OUT = "."
def shoot(s, name, w=160, h=160, spp=64, **a): return light_layers.read(k.render(s, os.path.join(OUT, name + ".exr"), w, h, spp, **a))[0]
def grey(L): return L["beauty"].mean(2)
def plate(s, name, size, z, mat, x=0, y=0): r = size / 2; return k.mesh(s, name, [(x - r, y - r, z), (x + r, y - r, z), (x + r, y + r, z), (x - r, y + r, z)], [(0, 1, 2, 3)], mat)

def lens_scale():
    """1 unit = 1 mm: is the f-stop x 0.001 rule true, and does Blender blur like a real close-up lens? edge 100 mm behind the sharp plane"""
    def edge(unit, fix, F=100, N=4, d=400):
        m = 1.0 / unit; s = k.clean(unit); k.mesh(s, "half", [(0, -500 * m, -100 * m), (500 * m, -500 * m, -100 * m), (500 * m, 500 * m, -100 * m), (0, 500 * m, -100 * m)], [(0, 1, 2, 3)], k.emission("e"))
        c = k.camera(s, (0, 0, d * m), (0, 0, 0), F, N)
        if not fix: c.data.dof.aperture_fstop = N
        p = grey(shoot(s, "lens", 240, 40, 256)).mean(0); p = p / p[-20:].mean(); return float(np.interp(.9, p, np.arange(240)) - np.interp(.1, p, np.arange(240)))
    real = lambda F, N, d: 0.6870 * F ** 2 / N * 100 / ((d + 100) * (d - F)) * 240 / 36          # textbook blur disc on the sensor, its 10-90 % edge width, in pixels
    r = dict(metres=edge(1000, True), mm_corrected=edge(1, True), mm_plain=edge(1, False), blender_theory=real(100, 4, 400) * .75)
    for F, N, d in ((100, 4, 400), (60, 2.8, 200)): r["%g mm f/%g at %g" % (F, N, d)] = dict(real_lens=real(F, N, d), typed_in=edge(1, True, F, N, d), with_macro=edge(1, True, *rn.macro(F, N, d), d))
    r["holds"] = abs(r["mm_corrected"] - r["metres"]) < .05 and r["mm_plain"] < 1.5 and all(abs(v["with_macro"] / v["real_lens"] - 1) < .05 and v["typed_in"] < .85 * v["real_lens"] for v in r.values() if isinstance(v, dict)); return r

def shared_plane():
    """two parts ending on one plane: speckle? and how small a step cures it"""
    r = {}
    for size in (1.0, 40.0):
        for step in (0, 1e-6, 1e-5, 1e-4, 1e-3):
            s = k.clean(); q = size; k.mesh(s, "a", *box((-q, -q, 0), (q * .5, q, q)), k.emission("a", (1, 0, 0))); k.mesh(s, "b", *box((-q * .5, -q * .7, 0), (q, q * .7, q * (1 - step))), k.emission("b", (0, 0, 1)))
            k.camera(s, (q * .9, -q * 2, q * 5), (0, 0, q), 85, None); a = shoot(s, "plane", 160, 160, 1)["beauty"]; c = a[66:94, 66:94]; red = float((c[..., 0] > c[..., 2]).mean()); r["size %g step %g" % (size, step)] = round(red, 3)
    r["holds"] = all(.02 < v < .98 for n, v in r.items() if n.endswith("step 0")) and all(v == 1 for n, v in r.items() if n.endswith(("0.0001", "0.001"))); return r

def empty_link():
    """a lamp whose receiver collection is empty: does it light everything or nothing?"""
    v = []
    for mode in ("free", "empty", "other"):
        s = k.clean(); plate(s, "floor", 4, 0, k.principled("p", (.5,) * 3)); o = plate(s, "other", .1, .1, k.principled("q"), 5); l = k.card(s, "key", (0, 0, 2), (0, 0, 0), (1, 1), 50); k.camera(s, (0, -3, 3), (0, 0, 0), 50, None)
        if mode == "other": k.only(l, [o])
        if mode == "empty": l.light_linking.receiver_collection = bpy.data.collections.new("empty")
        v.append(float(grey(shoot(s, "link", 60, 60, 32))[20:40, 20:40].mean()))
    return dict(free=v[0], empty=v[1], linked_elsewhere=v[2], empty_means="everything" if v[1] > .9 * v[0] else "nothing", holds=v[1] > .9 * v[0] and v[2] < .01 * v[0])

def lamp_count():
    """does adding lamps linked to A change the brightness of B?"""
    r = {}
    for tree in (True, False):
        v = []
        for n in (2, 16):
            s = k.clean(); s.cycles.use_light_tree = tree; m = k.principled("p", (.5,) * 3); a = plate(s, "a", 1, 0, m, -1); b = plate(s, "b", 1, 0, m, 1); k.only(k.card(s, "main", (1, 0, 2), (1, 0, 0), (.5, .5), 20), [b])
            for i in range(n): k.only(k.card(s, "x%d" % i, (-1 + .1 * i, 0, 1.5), (-1, 0, 0), (.3, .3), 20, group="x"), [a])
            k.camera(s, (0, 0, 6), (0, 0, 0), 50, None); g = grey(shoot(s, "count", 120, 60, 512)); v.append(g[24:36, 84:94]); assert g[24:36, 26:36].mean() > .01
        r["tree" if tree else "no tree"] = dict(ratio=float(v[1].mean() / v[0].mean()), noise_2=float(v[0].std() / v[0].mean()), noise_16=float(v[1].std() / v[1].mean()))
    r["holds"] = max(abs(x["ratio"] - 1) for x in r.values()) < .02; return r

def slab():
    """how far a clear flat cover shifts what lies under it: Snell against a render"""
    r = {}
    for index, angle in ((1.5, 35), (1.77, 35), (1.5, 60)):
        c = []
        for cover in (0, 1):
            s = k.clean(1); plate(s, "dot", 1, 0, k.emission("e"));  t = 2.0
            if cover: k.mesh(s, "glass", *box((-60, -60, .01), (60, 60, .01 + t)), k.glass("g", index))
            a = math.radians(angle); k.camera(s, (0, -2000 * math.sin(a), 2000 * math.cos(a)), (0, 0, 0), 5000, None); g = grey(shoot(s, "slab", 200, 200, 32)); g = np.where(g > .3 * g.max(), g, 0); c.append(float((g.sum(1) * np.arange(200)).sum() / g.sum()))
        px = 200 / (36 * 2000 / 5000); r["index %g angle %d" % (index, angle)] = dict(mm=abs(c[1] - c[0]) / px / math.cos(a), theory=rn.slab_shift(t, index, angle))
    r["holds"] = all(abs(v["mm"] - v["theory"]) < .04 for v in r.values()); return r

def link_through_glass():
    """a polished part under a clear cover, lit by a card linked to that part only: does the part still show the card?"""
    v = {}
    for mode in ("no cover", "cover", "cover linked too"):
        s = k.clean(); m = plate(s, "mirror", 2, 0, k.principled("m", (.9,) * 3, Metallic=1, Roughness=0)); g = [k.mesh(s, "glass", *box((-1.5, -1.5, .1), (1.5, 1.5, .15)), k.glass("g"))] if mode != "no cover" else []
        k.only(k.card(s, "key", (0, 3, 3), (0, 0, 0), (4, 4), 100), [m] + (g if mode == "cover linked too" else [])); k.camera(s, (0, -3, 3), (0, 0, 0), 85, None); v[mode] = float(grey(shoot(s, "through", 80, 80, 64))[34:46, 34:46].mean())
    v["holds"] = v["cover"] < .1 * v["no cover"] and v["cover linked too"] > .6 * v["no cover"]; return v

def groups_add_up():
    """is the sum of the light groups the picture? in linear values, with bounces, a world and a glowing part in the scene"""
    s = k.clean(); plate(s, "floor", 6, 0, k.principled("p", (.6, .5, .4), Roughness=.3)); b = k.mesh(s, "box", *box((-.4, -.4, 0), (.4, .4, .8)), k.principled("m", (.8,) * 3, Metallic=1, Roughness=.2)); k.world(s, (.1, .12, .15))
    k.card(s, "key", (2, -2, 3), (0, 0, 0), (1, 1), 80); k.card(s, "rim", (-2, 2, 2), (0, 0, 0), (.5, 2), 60); g = plate(s, "glow", .3, .5, k.emission("e", (1, .5, .2), 3), 1); k.camera(s, (0, -5, 2), (0, 0, .3), 70, None)
    L = shoot(s, "groups", spp=32); left = L["beauty"] - sum(v for n, v in L.items() if n != "beauty"); k.to_group(s, g, "glow"); M = shoot(s, "groups2", spp=32); left2 = M["beauty"] - sum(v for n, v in M.items() if n != "beauty")
    return dict(missing_without_glow_group=float(left.max()), missing_with_all=float(abs(left2).max()), holds=float(abs(left2).max()) < 1e-2 and float(left.max()) > .1)

def noise_or_scene():
    """two seeds: does the correlation of fine detail tell noise from real detail?"""
    r = {}
    for name in ("noise", "scene"):
        p = []
        for seed in (1, 2):
            s = k.clean(); m = k.principled("p", (.5,) * 3); t = m.node_tree
            if name == "scene":
                n = t.nodes.new("ShaderNodeTexWhiteNoise"); q = t.nodes.new("ShaderNodeTexCoord"); v = t.nodes.new("ShaderNodeVectorMath"); v.operation = "SNAP"; v.inputs[1].default_value = (.06,) * 3; b = next(x for x in t.nodes if x.type == "BSDF_PRINCIPLED")
                t.links.new(q.outputs["Object"], v.inputs[0]); t.links.new(v.outputs[0], n.inputs["Vector"]); t.links.new(n.outputs["Value"], b.inputs["Base Color"])
            plate(s, "floor", 4, 0, m); k.card(s, "key", (1, 0, 2), (0, 0, 0), (2, 2), 60); k.camera(s, (0, 0, 5), (0, 0, 0), 50, None); p.append(grey(shoot(s, "seed", spp=8 if name == "noise" else 256, seed=seed)) * 255)
        r[name] = picture_check.noise(*p)
    r["holds"] = r["noise"]["verdict"] == "noise" and r["scene"]["verdict"] == "scene"; return r

ALL = [lens_scale, shared_plane, empty_link, lamp_count, slab, link_through_glass, groups_add_up, noise_or_scene]
if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:]; OUT = os.path.abspath(a[0]); os.makedirs(OUT, exist_ok=True); res = dict(blender=bpy.app.version_string)
    for f in ALL:
        if a[1:] and f.__name__ not in a[1:]: continue
        t = time.time(); res[f.__name__] = dict(f(), question=" ".join(f.__doc__.split()), seconds=0); res[f.__name__]["seconds"] = round(time.time() - t, 1)
    j = json.dumps(res, indent=1, default=float); open(os.path.join(OUT, "proofs.json"), "w").write(j); print("PROOFS\n" + j)
