"""proofs_metal.py: brushing, grain against pixels, roughness, colour of metals, black surfaces. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_metal.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mesh_check import box

def widths():
    """measured widths 0.04 along and 0.135 across the grain -> Roughness 0.27, Anisotropic 0.78: does the highlight get those two widths? read from the half width of the mirrored point lamp"""
    out = {}
    for name, ro, an in (("0.27 / 0.78", .2711, .7819), ("0.27 / 0", .2711, 0), ("0.27 / 1", .2711, 1)):
        w = []
        for turn in (0, 90):
            s = k.clean(); m = k.principled("m", (1, 1, 1), Metallic=1, Roughness=ro, Anisotropic=an); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); b.distribution = "GGX"; g = t.nodes.new("ShaderNodeTangent"); g.direction_type, g.uv_map = "UV_MAP", "uv"; t.links.new(g.outputs[0], b.inputs["Tangent"]); o = plate(s, "p", 40, 0, m, uv=True); o.rotation_euler.z = math.radians(turn)
            d = bpy.data.lights.new("l", "POINT"); d.shadow_soft_size = .02; q = bpy.data.objects.new("l", d); q.location = (0, 0, 50); s.collection.objects.link(q); k.to_group(s, q, "l"); d.energy = 1e5; k.camera(s, (0, 0, 50), (0, 0, 0), 90, None); q.visible_camera = False
            p = grey(s, "w", 401, 5, 64, bounces=1)[2]; ortho = 50 * 36 / 90; x = abs(np.arange(401) - 200) / 401 * ortho; tilt = np.arctan(x / 50); half = p / p[198:203].max(); i = np.nonzero(half[200:] < .5)[0]; w.append(float(np.tan(tilt[200 + i[0]])) if len(i) else None)
        out[name] = w
    f = lambda a: a * math.sqrt(2 ** .5 - 1) if a else None                                  # GGX falls to half at tan = alpha sqrt(sqrt 2 - 1), before the cosine terms
    return dict(half_tangent_x_y=out, theory={n: [f(a), f(b)] for n, a, b in (("0.27 / 0.78", .04, .135), ("0.27 / 0", .0735, .0735), ("0.27 / 1", .0232, .232))}, holds=all(v and abs(sorted(out["0.27 / 0.78"])[i] / f((.04, .135)[i]) - 1) < .06 for i, v in enumerate(out["0.27 / 0.78"])) if all(out["0.27 / 0.78"]) else False)

def brushing_direction():
    """a polished disc with Tangent = Radial, Z: Rotation 0 or 0.25, which one gives the fans of a sunray and which the fans of circular brushing? against real grooves cut from the centre, and real rings"""
    r = {}; pics = {}
    for kind in ("rotation 0", "rotation 0.25", "grooves from the centre", "rings"):
        s = k.clean(1); m = k.principled("m", (.7,) * 3, Metallic=1, Roughness=.27 if "rot" in kind else .1, Anisotropic=.78 if "rot" in kind else 0); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED")
        if "rot" in kind: g = t.nodes.new("ShaderNodeTangent"); g.direction_type, g.axis = "RADIAL", "Z"; t.links.new(g.outputs[0], b.inputs["Tangent"]); b.inputs["Anisotropic Rotation"].default_value = float(kind.split()[1])
        else:
            c = t.nodes.new("ShaderNodeTexCoord"); x = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["Object"], x.inputs[0]); a = t.nodes.new("ShaderNodeMath"); a.operation = "ARCTAN2"; t.links.new(x.outputs[1], a.inputs[0]); t.links.new(x.outputs[0], a.inputs[1]); l = t.nodes.new("ShaderNodeVectorMath"); l.operation = "LENGTH"; t.links.new(c.outputs["Object"], l.inputs[0]); q = t.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 300 if "centre" in kind else 30; t.links.new((a if "centre" in kind else l).outputs[0 if "centre" in kind else "Value"], q.inputs[0]); w = t.nodes.new("ShaderNodeMath"); w.operation = "SINE"; t.links.new(q.outputs[0], w.inputs[0]); u = new(t, "ShaderNodeBump", Distance=.008); t.links.new(w.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
        V = [(20 * math.cos(2 * math.pi * i / 128), 20 * math.sin(2 * math.pi * i / 128), 0) for i in range(128)]; k.mesh(s, "disc", V, [tuple(range(128))], m); L = k.card(s, "key", (0, -300, 300), (0, 0, 0), (60, 60), 4e6); k.camera(s, (0, 120, 400), (0, 0, 0), 340, None); g = grey(s, "disc", 128, 128, 256); y, x = np.mgrid[:128, :128] - 63.5; rad = np.hypot(x, y) / 60; ang = np.degrees(np.arctan2(-y, x)) % 180; ring = (rad > .4) & (rad < .85); h = np.array([g[ring & (ang >= d) & (ang < d + 15)].mean() for d in range(0, 180, 15)]); pics[kind] = h / h.max(); r[kind] = dict(brightest_direction=int(h.argmax() * 15 + 7), darkest_over_brightest=float(h.min() / h.max()))
    cor = lambda a, b: float(np.corrcoef(pics[a], pics[b])[0, 1]); r["agreement"] = {a + " with " + b: cor(a, b) for a in ("rotation 0", "rotation 0.25") for b in ("grooves from the centre", "rings")}
    q = r["agreement"]; r["holds"] = q["rotation 0 with grooves from the centre"] > .7 > q["rotation 0 with rings"] and q["rotation 0.25 with rings"] > .7; return r

def grain_and_pixels():
    """ribs of one slope on a metal plate, at 1.5 to 12 pixels per rib: real relief, Bump, and roughness only (alpha = root(alpha0^2 + 2 slope^2)), each against a render four times larger, made smaller; mean brightness and largest cell error"""
    r = {}; P = 96; a0 = .15 ** 2; slope = .15
    def one(kind, px, big=1, spp=256):
        s = k.clean(1); W = P / 10; pitch = px / 10; A = slope * 2 ** .5 * pitch / (2 * math.pi); m = k.principled("m", (.8,) * 3, Metallic=1, Roughness=.15); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED")
        if kind == "mesh": n = int(round(W * 1.05 / pitch * 12)); x = np.linspace(-W * .525, W * .525, n + 1); V = np.array([(q, y, A * math.sin(2 * math.pi * q / pitch)) for y in (-W * .55, W * .55) for q in x]); F = np.array([(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]); fast_mesh(s, "p", V, F, m, True)
        else: plate(s, "p", W * 1.1, 0, m, uv=True)
        if kind == "bump": c = t.nodes.new("ShaderNodeTexCoord"); x = t.nodes.new("ShaderNodeSeparateXYZ"); t.links.new(c.outputs["Object"], x.inputs[0]); q = t.nodes.new("ShaderNodeMath"); q.operation = "MULTIPLY"; q.inputs[1].default_value = 2 * math.pi / pitch; t.links.new(x.outputs[0], q.inputs[0]); w = t.nodes.new("ShaderNodeMath"); w.operation = "SINE"; t.links.new(q.outputs[0], w.inputs[0]); u = new(t, "ShaderNodeBump", Distance=A); t.links.new(w.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
        if kind == "roughness": ax, ay = math.sqrt(a0 ** 2 + 2 * slope ** 2), a0; b.inputs["Roughness"].default_value = math.sqrt(math.sqrt(ax * ay)); b.inputs["Anisotropic"].default_value = min((1 - ay / ax) / .9, 1); g = t.nodes.new("ShaderNodeTangent"); g.direction_type, g.uv_map = "UV_MAP", "uv"; t.links.new(g.outputs[0], b.inputs["Tangent"])
        k.card(s, "key", (100, 0, 200), (0, 0, 0), (120, 120), 2e5); k.world(s, (.1,) * 3); k.camera(s, (0, 0, 1000), (0, 0, 0), 36 * 1000 / W, None); return grey(s, "grain", P * big, P * big // 4, spp // (big * big) if big > 1 else spp)
    small = lambda a: a.reshape(P // 4, 4, P, 4).mean((1, 3))
    for px in (1.5, 2, 3, 4, 6, 8, 12):
        ref = small(one("mesh", px, 4, 1024)); q = {}
        for kind in ("mesh", "bump", "roughness"): a = one(kind, px); q[kind] = dict(mean=float(a.mean() / ref.mean()), pixel_error=float(abs(a - ref).mean() / ref.mean()), stripes=float(a.mean(0).std() / a.mean()))
        q["stripes_in_the_truth"] = float(ref.mean(0).std() / ref.mean()); r["%g px per rib" % px] = q
    r["holds"] = all(abs(v["mesh"]["mean"] - 1) < .03 and abs(v["bump"]["mean"] - 1) < .06 for v in r.values()) and r["2 px per rib"]["stripes_in_the_truth"] < .1 and r["3 px per rib"]["stripes_in_the_truth"] > .5; return r

def lost_relief():
    """irregular brushed grooves (slopes spread like a bell curve, rms 0.15), much finer than a pixel, against roughness only with alpha across = root(alpha0^2 + 2 slope^2): same brightness with the lamp 0, 10, 20, 30 and 40 degrees off the mirror direction, across the grain?"""
    r = {}; a0 = .15 ** 2; slope = .15; rng = np.random.default_rng(3); f = rng.uniform(.7, 1.4, 24) * 2 * math.pi / .1; ph = rng.uniform(0, 6.28, 24)
    for kind in ("grooves", "roughness 2", "roughness 3", "roughness 4"):
        for off in (0, 10, 20, 30, 40):
            s = k.clean(1); m = k.principled("m", (.8,) * 3, Metallic=1, Roughness=.15); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); W = 4.0
            if kind == "grooves": n = 1600; x = np.linspace(-W / 2, W / 2, n + 1); z = sum(slope * (2 / 24) ** .5 / q * np.sin(q * x + p) for q, p in zip(f, ph)); V = np.array([(a, y, c) for y in (-W / 2, W / 2) for a, c in zip(x, z)]); fast_mesh(s, "p", V, np.array([(i, i + 1, i + n + 2, i + n + 1) for i in range(n)]), m, True)
            else:
                plate(s, "p", W, 0, m, uv=True)
                ax = math.sqrt(a0 ** 2 + float(kind.split()[1]) * slope ** 2); b.inputs["Roughness"].default_value = math.sqrt(math.sqrt(ax * a0)); b.inputs["Anisotropic"].default_value = min((1 - a0 / ax) / .9, 1); g = t.nodes.new("ShaderNodeTangent"); g.direction_type, g.uv_map = "UV_MAP", "uv"; t.links.new(g.outputs[0], b.inputs["Tangent"])
            a = math.radians(off); k.card(s, "key", (300 * math.sin(a), 0, 300 * math.cos(a)), (0, 0, 0), (30, 30), 1e6).visible_camera = False; k.camera(s, (0, 0, 1000), (0, 0, 0), 36 * 1000 / 3, None); r["%s, %d degrees" % (kind, off)] = float(grey(s, "lost", 12, 12, 2048).mean())
    for c in (2, 3, 4): r["factor %d: roughness over grooves" % c] = [r["roughness %d, %d degrees" % (c, o)] / r["grooves, %d degrees" % o] for o in (0, 10, 20, 30, 40)]
    e = {c: float(np.abs(np.log(r["factor %d: roughness over grooves" % c])).mean()) for c in (2, 3, 4)}; r["mean_error"] = e; r["holds"] = e[2] < .3; return r

def roughness_and_black():
    """dark dielectric (base colour 0.005, 0.04, 0.4) with a fine grain, in the colour only or in the normal only: which one shows, in the mirror direction of a soft card? contrast (p95 - p5) / mean"""
    r = {}
    for base in (.005, .02, .04, .1, .4):
        for kind in ("colour", "normal"):
            s = k.clean(1); m = k.principled("m", (base,) * 3, Roughness=.4); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); v = new(t, "ShaderNodeTexVoronoi", Scale=.7); c = t.nodes.new("ShaderNodeTexCoord"); t.links.new(c.outputs["Object"], v.inputs["Vector"])
            if kind == "colour": x = t.nodes.new("ShaderNodeMapRange"); x.inputs["To Min"].default_value, x.inputs["To Max"].default_value = base * .6, base * 1.4; t.links.new(v.outputs[0], x.inputs[0]); t.links.new(x.outputs[0], b.inputs["Base Color"])
            else: u = new(t, "ShaderNodeBump", Distance=.15); t.links.new(v.outputs[0], u.inputs["Height"]); t.links.new(u.outputs[0], b.inputs["Normal"])
            plate(s, "b", 40, 0, m); k.card(s, "key", (-200, -200, 200), (0, 0, 0), (120, 120), 3e6); k.world(s, (.05,) * 3); k.camera(s, (200, 200, 250), (0, 0, 0), 340, None); g = grey(s, "dark", 160, 160, 128)[60:100, 60:100]; r["base %g, grain in %s" % (base, kind)] = float((np.percentile(g, 95) - np.percentile(g, 5)) / g.mean())
    r["normal_over_colour"] = {"base %g" % b: r["base %g, grain in normal" % b] / r["base %g, grain in colour" % b] for b in (.005, .02, .04, .1, .4)}; q = list(r["normal_over_colour"].values()); r["holds"] = q[0] > 2 and q[2] > 1 and q[0] > q[4]; return r

def dark_and_smooth():
    """a dark stone, rough 0.1, 0.3 and 0.6, seen away from the mirror angle: does the smoother one read darker?"""
    r = {}
    for ro in (.05, .1, .3, .6): s = k.clean(); plate(s, "p", 1, 0, k.principled("m", (.02,) * 3, Roughness=ro)); k.card(s, "key", (-1, 1, 1), (0, 0, 0), (.2, .2), 100); k.camera(s, (.3, .3, 2), (0, 0, 0), 100, None); r["roughness %g" % ro] = float(grey(s, "st", 32, 32, 128).mean())
    v = list(r.values()); r["holds"] = v[0] < v[2] < v[3]; return r

def energy():
    """rough metal in a white room: how much light comes back with Multiscatter GGX and with plain GGX? (1 = none lost)"""
    r = {}
    for d in ("GGX", "MULTI_GGX"):
        for ro in (.3, .6, 1.0): s = k.clean(); m = k.principled("m", (1, 1, 1), Metallic=1, Roughness=ro); node(m, "BSDF_PRINCIPLED").distribution = d; plate(s, "p", 1, 0, m); k.world(s, (1, 1, 1)); k.camera(s, (0, -1, 2), (0, 0, 0), 100, None); r["%s, roughness %g" % (d, ro)] = float(grey(s, "en", 20, 20, 512).mean())
    r["holds"] = r["MULTI_GGX, roughness 1"] > .98 and r["GGX, roughness 1"] < .75; return r

def which_light():
    """bumpy ball and flat plate of steel, roughness 0.05, 0.3, 0.5, in an even white room, under two lamps in a black room, and in a room that runs from bright to dark with one black strip: share of bright pixels and tone spread. No viewer ranking"""
    r = {}
    for ro in (.05, .3, .5):
        for light in ("even", "two lamps", "run"):
            s = k.clean(); m = k.principled("m", (.67, .64, .6), Metallic=1, Roughness=ro); V = lambda t, p: 1 + .06 * math.sin(5 * p) * math.sin(4 * t); o = ball(s, "b", .02, (-.025, 0, 0), m, 64); [setattr(v, "co", Vector((-.025, 0, 0)) + (v.co - Vector((-.025, 0, 0))) * V(math.acos(max(-1, min(1, v.co.z / .02))), math.atan2(v.co.y, v.co.x + .025))) for v in o.data.vertices]; k.mesh(s, "p", [(.005, 0, -.02), (.045, 0, -.02), (.045, 0, .02), (.005, 0, .02)], [(0, 1, 2, 3)], m)
            if light == "even": k.world(s, (1, 1, 1))
            if light == "two lamps": k.card(s, "a", (-.4, -.5, .4), (0, 0, 0), (.1, .1), 8); k.card(s, "b", (.5, -.3, .1), (0, 0, 0), (.1, .1), 5)
            if light == "run": t = s.world.node_tree; c = t.nodes.new("ShaderNodeTexCoord"); x = t.nodes.new("ShaderNodeSeparateXYZ"); q = t.nodes.new("ShaderNodeMapRange"); q.inputs["From Min"].default_value, q.inputs["From Max"].default_value, q.inputs["To Min"].default_value, q.inputs["To Max"].default_value = -1, 1, .05, 1.6; t.links.new(c.outputs["Generated"], x.inputs[0]); t.links.new(x.outputs[2], q.inputs[0]); t.links.new(q.outputs[0], node(s.world, "BACKGROUND").inputs[1]); node(s.world, "BACKGROUND").inputs[0].default_value = (1, 1, 1, 1)
            k.camera(s, (0, -.5, 0), (0, 0, 0), 180, None); p = grey(s, "wl", 200, 100, 128); y, x = np.mgrid[:100, :200]; B = np.hypot(x - 50, y - 50) < 36; F = (abs(x - 150) < 36) & (abs(y - 50) < 36)
            sh = lambda a: 255 * np.where(a < .0031308, 12.92 * a, 1.055 * np.maximum(a, 1e-9) ** (1 / 2.4) - .055).clip(0, 1); r["roughness %g, %s" % (ro, light)] = {n: dict(over_50=float((sh(p[M]) > 50).mean()), low=float(np.percentile(sh(p[M]), 5)), high=float(np.percentile(sh(p[M]), 95))) for n, M in (("ball", B), ("plate", F))}
    a = r["roughness 0.05, even"]; r["holds"] = a["plate"]["high"] - a["plate"]["low"] < 5 and r["roughness 0.05, two lamps"]["ball"]["over_50"] < .5 < r["roughness 0.05, run"]["ball"]["over_50"] and r["roughness 0.05, run"]["ball"]["high"] - r["roughness 0.05, run"]["ball"]["low"] > 60; return r
from mathutils import Vector

ALL = [widths, brushing_direction, grain_and_pixels, lost_relief, roughness_and_black, dark_and_smooth, energy, which_light]
if __name__ == "__main__": main("metal", ALL)
