"""proofs_look.py: surroundings of gems, glass and polished metal, coats, sheen, groups, guiding, fog, picture sums. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_look.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from proofs_glass import cut, brilliant, facet, on
from mesh_check import report

def dome(s, stops):
    """a world that depends on the angle from straight up only: stops [(angle in degrees from the zenith, brightness)], each valid from there outwards"""
    t = s.world.node_tree; t.nodes.clear(); n = {q: t.nodes.new("ShaderNode" + q) for q in ("OutputWorld", "Background", "TexCoord", "SeparateXYZ", "ValToRGB")}; r = n["ValToRGB"].color_ramp; r.interpolation = "CONSTANT"; r.elements.remove(r.elements[1])
    t.links.new(n["TexCoord"].outputs["Generated"], n["SeparateXYZ"].inputs[0]); m = t.nodes.new("ShaderNodeMath"); m.operation = "ARCCOSINE"; d = t.nodes.new("ShaderNodeMath"); d.operation = "DIVIDE"; d.inputs[1].default_value = math.pi
    t.links.new(n["SeparateXYZ"].outputs[2], m.inputs[0]); t.links.new(m.outputs[0], d.inputs[0]); t.links.new(d.outputs[0], n["ValToRGB"].inputs[0]); t.links.new(n["ValToRGB"].outputs[0], n["Background"].inputs[0]); t.links.new(n["Background"].outputs[0], n["OutputWorld"].inputs[0])
    for i, (a, v) in enumerate(stops): e = r.elements[0] if i == 0 else r.elements.new(a / 180); e.position, e.color = a / 180, (v, v, v, 1)

def gem(stops, pav=40.75, seat=None, flip=False, spp=128, seed=0, px=140, denoise=False):
    """a 10 mm diamond seen from above in a dome, over nothing or over a seat of one tone 0.2 mm below its point; brightness inside the outline"""
    s = k.clean(); o = cut(s, "stone", brilliant(pav), k.glass("g", 2.417), .01); q = report(*k.as_lists(o)); dome(s, stops)
    if flip: f = max((p for p in o.data.polygons if p.normal.z < -.3), key=lambda p: p.area); f.flip(); o.data.update(); q = report(*k.as_lists(o))
    if seat is not None: plate(s, "seat", .012, -.0047, k.emission("e", (seat,) * 3))
    c = k.camera(s, (0, 0, .2), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = .0105
    if denoise: s.view_layers[0].cycles.denoising_store_passes = True
    a = grey(s, "gem", px, px, spp, seed=seed, denoise=denoise); y, x = np.mgrid[0:px, 0:px] - (px - 1) / 2; return a, np.hypot(x, y) < .47 / 1.05 * px, q
def tones(a, m): v = a[m]; return dict(mean=float(v.mean()), spread_over_mean=float(v.std() / v.mean()), dark_share=float((v < .1).mean()), white_share=float((v > .85).mean()))

FULL, VIEWER, SMALL = [(0, 1), (90, .18)], [(0, 0), (23, 1), (90, .18)], [(0, 0), (30, 8), (33, 0), (50, 8), (53, 0), (90, .02)]
def stone_surroundings():
    """a diamond under an all white dome, with the dark circle of a viewer (23 deg) round the lens, with a dark circle of 45 deg, and in the dark with two narrow bright rings: spread of tones, dark and white share"""
    r = {}
    for n, st in dict(all_white=FULL, dark_23=VIEWER, dark_45=[(0, 0), (45, 1), (90, .18)], small_lights=SMALL).items(): a, m, q = gem(st); r[n] = tones(a, m)
    r["holds"] = r["dark_23"]["spread_over_mean"] > 1.3 * r["all_white"]["spread_over_mean"] and r["small_lights"]["spread_over_mean"] > 1.5 * r["dark_23"]["spread_over_mean"]; return r

def stone_angles():
    """the same diamond with pavilion angles 38 to 44 deg: brightness against the best, and how much of a white seat below shines through (the leak)"""
    r = {}
    for p in (38, 39.5, 40.75, 41.8, 43, 44): a, m, _ = gem(VIEWER, p, 0.0); b, _, _ = gem(VIEWER, p, 1.0); r["pavilion %g" % p] = dict(mean=float(a[m].mean()), leak=float((b - a)[m].mean()), leaking_share=float(((b - a)[m] > .3).mean()))
    r["holds"] = r["pavilion 40.75"]["mean"] > 1.2 * r["pavilion 38"]["mean"] and r["pavilion 43"]["leak"] > 2 * r["pavilion 40.75"]["leak"]; return r

def face_turned_over():
    """one pavilion facet of the diamond wound the wrong way: does the mesh check see it, and what does the picture do?"""
    a, m, q = gem(VIEWER); b, _, w = gem(VIEWER, flip=True); r = dict(check_good=q["ok"], check_turned=w["ok"], mixed_edges=w["mixed_winding"], picture_changes=float(abs(a - b)[m].mean() / a[m].mean())); r["holds"] = r["check_good"] and not r["check_turned"]; return r

def denoised_stone():
    """a diamond at 32 samples, raw and denoised, and raw at 128, against 2048 samples, in the viewer's dome and under small bright lights: error in the stone, and steepness of the facet edges"""
    r = {}
    for n, st in dict(dome=VIEWER, small_lights=SMALL).items():
        t, m, _ = gem(st, spp=2048, seed=7, px=110); e = lambda q: float(np.sqrt(((q - t)[m] ** 2).mean()) / t[m].mean()); g = lambda q: float(np.percentile(abs(np.diff(q, axis=1))[m[:, 1:]], 95))
        r[n] = {h: dict(error=e(a), edge=g(a) / g(t)) for h, a in dict(raw_32=gem(st, spp=32, px=110)[0], raw_128=gem(st, spp=128, px=110)[0], denoised_32=gem(st, spp=32, px=110, denoise=True)[0]).items()}
    r["holds"] = all(r[n]["raw_128"]["error"] < r[n]["denoised_32"]["error"] for n in ("dome", "small_lights")); return r

def glass_edges():
    """a glass (40 mm wide, wall 3 mm) before a lit ground: panel as wide as the picture, 3 times and 10 times as wide, and lit from the front only; edge of the glass against the ground. Then on black with two strips behind at the sides, and with none"""
    def one(panel=None, front=False, strips=False):
        s = k.clean(1); m = k.glass("g", 1.5); turned(s, "glass", [(0, -40), (20, -40), (20, 40), (17, 40), (17, -36), (0, -36)], m, 1440, False); W = 70
        if panel: o = k.mesh(s, "panel", [(-W / 2 * panel, 150, -W / 2 * panel), (W / 2 * panel, 150, -W / 2 * panel), (W / 2 * panel, 150, W / 2 * panel), (-W / 2 * panel, 150, W / 2 * panel)], [(0, 1, 2, 3)], k.emission("w"))
        if front: k.mesh(s, "ground", [(-300, 150, -300), (300, 150, -300), (300, 150, 300), (-300, 150, 300)], [(0, 1, 2, 3)], k.principled("w", (.8,) * 3, Roughness=1, Specular_IOR_Level=0)); k.card(s, "soft", (-300, -400, 300), (0, 0, 0), (300, 300), 6e6)
        if strips:
            for x in (-1, 1): k.mesh(s, "strip%d" % x, [(x * 70, 90, -100), (x * 130, 60, -100), (x * 130, 60, 100), (x * 70, 90, 100)], [(0, 1, 2, 3)], k.emission("w"))
        k.camera(s, (0, -800, 0), (0, 0, 0), 36 * 950 / W * .95, None); g = grey(s, "ge", 240, 60, 256)[20:40].mean(0); mm = (np.arange(240) - 119.5) * (W / .95 / 950 * 800) / 240; edge = (abs(mm) > 17.5) & (abs(mm) < 19.8); mid = abs(mm) < 12; out = (abs(mm) > 23) & (abs(mm) < 28); return dict(edge=float(g[edge].mean()), edge_darkest=float(g[edge].min()), edge_brightest=float(g[edge].max()), middle=float(g[mid].mean()), ground=float(g[out].mean()))
    r = dict(panel_1=one(1), panel_3=one(3), panel_10=one(10), front_light=one(front=True), black_with_strips=one(strips=True)); q = lambda n: r[n]["edge"] / r[n]["ground"]; r["edge_over_ground"] = {n: q(n) for n in ("panel_1", "panel_3", "panel_10", "front_light")}
    r["holds"] = q("panel_1") < .6 and q("panel_1") < q("panel_10") and r["black_with_strips"]["edge_brightest"] > .3 and r["black_with_strips"]["ground"] < .01; return r

def chrome_on_white():
    """a polished tube 30 mm across in an all white room: how dark is its edge without anything, with black cards just outside the picture, and with the cards twice as far?"""
    r = {}
    for n, d in (("none", 0), ("near", 45), ("far", 90)):
        s = k.clean(1); k.world(s, (1,) * 3); turned(s, "tube", [(15, -100), (15, 100)], k.principled("c", (.9,) * 3, Metallic=1, Roughness=.02), 256)
        for x in (-1, 1) if d else (): k.mesh(s, "card%d" % x, [(x * d, -10, -100), (x * d, 30, -100), (x * d, 30, 100), (x * d, -10, 100)], [(0, 1, 2, 3)], k.emission("k", (0, 0, 0)))
        k.camera(s, (0, -800, 0), (0, 0, 0), 36 * 800 / 60, None); g = grey(s, "cw", 400, 40, 128)[10:30].mean(0); mm = (np.arange(400) - 199.5) * 60 / 400; i = abs(mm) < 14.8; r[n] = dict(darkest=float(g[i].min()), dark_line_mm=float((g[i] < .45).sum() * 60 / 400 / 2), next_to_it=float(g[abs(mm) > 17].mean()))
    r["holds"] = r["none"]["darkest"] > .85 and r["near"]["darkest"] < .1 and r["near"]["dark_line_mm"] > 1.3 * r["far"]["dark_line_mm"]; return r

def run_on_a_diffuser():
    """a narrow strip lamp behind a white cloth at 50, 100, 200 and 300 mm: width of the bright band on the cloth (half brightness) and share of light at the edge of a 600 mm cloth"""
    r = {}
    for d in (50, 100, 200, 300):
        s = k.clean(1); m = k.principled("t"); t = m.node_tree; t.nodes.clear(); a, o = t.nodes.new("ShaderNodeBsdfTranslucent"), t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs[0], o.inputs[0]); plate(s, "cloth", 600, 0, m); k.card(s, "strip", (0, 0, -d), (0, 0, 0), (20, 600), 1e6); k.camera(s, (0, 0, 2000), (0, 0, 0), 36 * 2000 / 600, None); g = grey(s, "rd", 200, 40, 256)[15:25].mean(0); r["%d mm" % d] = dict(half_width_mm=float((g > g.max() / 2).sum() * 3), edge_over_middle=float(g[2:6].mean() / g.max()))
    r["holds"] = r["300 mm"]["half_width_mm"] > 3 * r["50 mm"]["half_width_mm"]; return r

def flat_part():
    """a polished and a matt flat part seen at 45 deg: brightness under a lamp off the mirror direction at three heights, and with a card in the mirror direction"""
    r = {}
    for n, m in (("polished", dict(Metallic=1, Roughness=.03)), ("matt", dict(Roughness=.9, Specular_IOR_Level=.2))):
        q = {}
        for a in (20, 50, 80, "card"):
            s = k.clean(); plate(s, "p", .3, 0, k.principled("m", (.6,) * 3, **m)); k.camera(s, (0, -1, 1), (0, 0, 0), 150, None)
            if a == "card": k.card(s, "c", (0, 1, 1), (0, 0, 0), (.6, .6), 20)
            else: e = math.radians(a); k.card(s, "c", (1.4 * math.cos(e), 0, 1.4 * math.sin(e)), (0, 0, 0), (.6, .6), 20)
            q[str(a)] = float(grey(s, "fp", 100, 100, 128)[40:60, 40:60].mean())
        r[n] = q
    r["holds"] = max(r["polished"][a] for a in ("20", "50", "80")) < .02 * r["polished"]["card"] and r["matt"]["80"] > 2 * r["matt"]["20"]; return r

def relief_and_lamp_height():
    """one bumpy matt sheet, lamp at 15 to 75 deg above it: spread of tones over the mean"""
    r = {}
    for a in (15, 30, 45, 60, 75): s = k.clean(); plate(s, "p", .3, 0, k.principled("m", (.5,) * 3, Roughness=.8), n=300, height=lambda x, y: .0006 * np.sin(210 * x) * np.sin(190 * y)); e = math.radians(a); k.card(s, "c", (1.5 * math.cos(e), 0, 1.5 * math.sin(e)), (0, 0, 0), (.1, .1), 20); k.camera(s, (0, 0, 1), (0, 0, 0), 150, None); g = grey(s, "rl", 160, 160, 128); r["%d deg" % a] = float(g.std() / g.mean())
    v = list(r.values()); r["holds"] = all(x > y for x, y in zip(v, v[1:])); return r

def coat_or_low_roughness():
    """a dark brown ball under one lamp: rough base with a clear coat, against the same base with low roughness and no coat, and the rough base alone: brightness at the peak, and of the broad glow 20 deg beside it"""
    r = {}
    for n, v in dict(rough=dict(Roughness=.5), coated=dict(Roughness=.5, Coat_Weight=1, Coat_Roughness=.03), low_roughness=dict(Roughness=.1)).items():
        s = k.clean(); ball(s, "b", .3, mat=k.principled("m", (.08, .04, .02), **v), n=96); k.card(s, "c", (0, -2, 2), (0, 0, 0), (.15, .15), 30); k.camera(s, (0, -3, 0), (0, 0, 0), 36 * 3 / .7, None); g = grey(s, "co", 200, 200, 256); X = lambda a: g[int(99.5 - .3 * math.sin(math.radians(a)) / .7 * 200) + np.array([-1, 0, 1]), 98:102].mean(); r[n] = dict(peak=float(X(22.5)), beside=float(X(42)), far=float(X(-10)))
    r["holds"] = r["coated"]["peak"] > 3 * r["rough"]["peak"] and r["coated"]["beside"] > 1.3 * r["low_roughness"]["beside"]; return r

def sheen_on_smooth():
    """a near black smooth ball in soft light, Sheen 0 and 1, and a dusty mask of 0.3: brightness of the rim and of the middle"""
    r = {}
    for w in (0, .3, 1): s = k.clean(); k.world(s, (.5,) * 3); ball(s, "b", .3, mat=k.principled("m", (.01,) * 3, Roughness=.35, Sheen_Weight=w, Sheen_Roughness=.5), n=96); k.camera(s, (0, -20, 0), (0, 0, 0), 36 * 20 / .66, None); g = grey(s, "sh", 160, 160, 128); y, x = np.mgrid[0:160, 0:160] - 79.5; q = np.hypot(x, y) / (160 * .3 / .66); r["sheen %g" % w] = dict(rim=float(g[(q > .85) & (q < .97)].mean()), middle=float(g[q < .4].mean()))
    r["holds"] = r["sheen 1"]["rim"] > 1.3 * r["sheen 0"]["rim"]; return r

def guiding():
    """path guiding on the processor at 64 and 512 samples, error against a clean picture: a matt ball and a polished one in a box lit only by a small bright spot on its ceiling; and time"""
    def one(kind, g, spp, seed, clamp=0):
        s = k.clean(); s.cycles.sample_clamp_indirect = clamp; m = k.principled("m", (.7,) * 3, Roughness=1 if kind == "matt" else .03, Metallic=0 if kind == "matt" else 1); w = k.principled("w", (.7,) * 3, Roughness=1, Specular_IOR_Level=0)
        for n, V in dict(floor=[(-1, -1, 0), (1, -1, 0), (1, 1, 0), (-1, 1, 0)], back=[(-1, 1, 0), (1, 1, 0), (1, 1, 2), (-1, 1, 2)], left=[(-1, -1, 0), (-1, 1, 0), (-1, 1, 2), (-1, -1, 2)], right=[(1, 1, 0), (1, -1, 0), (1, -1, 2), (1, 1, 2)], top=[(-1, 1, 2), (1, 1, 2), (1, -1, 2), (-1, -1, 2)]).items(): k.mesh(s, n, V, [(0, 1, 2, 3)], w)
        ball(s, "b", .35, (0, 0, .35), m); L = k.card(s, "up", (.6, .5, 1.9), (.6, .5, 2), (.1, .1), 60); plate(s, "shade", .3, 1.88, w, .6, .5); s.cycles.use_guiding = g; k.camera(s, (0, -3.2, 1), (0, 0, .8), 35, None); return grey(s, "gu", 72, 72, spp, seed=seed)
    r = {}; I = (slice(37, 57), slice(29, 43)); e = lambda a, t: float(np.sqrt(np.mean((a - t) ** 2)) / t.mean())
    for kind in ("matt", "polished"):
        t = (one(kind, False, 5000, 9) + one(kind, True, 3000, 8)) / 2
        for n in (64, 512):
            z = time.time(); a = one(kind, False, n, 1); u = time.time(); b = one(kind, True, n, 1); v = time.time(); r["%s, %d samples" % (kind, n)] = dict(error=e(a, t), guided_error=e(b, t), ball_error=e(a[I], t[I]), guided_ball_error=e(b[I], t[I]), more_time=(v - u) / (u - z))
    r["light_kept_with_clamp_10"] = dict(plain=float(np.median(one("matt", False, 512, 1, 10)) / np.median(t)), guided=float(np.median(one("matt", True, 512, 1, 10)) / np.median(t)))
    r["holds"] = r["matt, 512 samples"]["guided_ball_error"] < .85 * r["matt, 512 samples"]["ball_error"] and r["light_kept_with_clamp_10"]["plain"] < .8; return r

def volume_steps():
    """a cloud with detail, step rate 1, 3 and 10: time and difference from rate 0.3"""
    def one(q, spp=64):
        s = k.clean(); V = k.mesh(s, "v", *__import__("mesh_check").box((-.5, -.5, -.5), (.5, .5, .5))); m = k.principled("m"); t = m.node_tree; t.nodes.clear(); p, o, n, c, f = (t.nodes.new("ShaderNode" + x) for x in ("VolumePrincipled", "OutputMaterial", "TexNoise", "TexCoord", "MapRange")); n.inputs["Scale"].default_value = 9; f.inputs[1].default_value, f.inputs[2].default_value, f.inputs[3].default_value, f.inputs[4].default_value = .5, .6, 0, 40; t.links.new(c.outputs["Object"], n.inputs["Vector"]); t.links.new(n.outputs[0], f.inputs[0]); t.links.new(f.outputs[0], p.inputs["Density"]); t.links.new(p.outputs[0], o.inputs["Volume"]); V.data.materials.append(m); k.card(s, "c", (2, -1, 2), (0, 0, 0), (.3, .3), 200); k.camera(s, (0, -4, 0), (0, 0, 0), 100, None); s.cycles.volume_step_rate, s.cycles.volume_max_steps = q, 4096; z = time.time(); return grey(s, "vs", 100, 100, spp), time.time() - z
    t, _ = one(.3, 256); r = {}
    for q in (1, 3, 10): a, z = one(q, 512); r["rate %g" % q] = dict(s=z, off_by=float(abs(a - t).mean() / t.mean()), mean=float(a.mean() / t.mean()))
    r["holds"] = r["rate 10"]["s"] < .85 * r["rate 1"]["s"] and r["rate 10"]["off_by"] > r["rate 1"]["off_by"]; return r

def groups_mixed():
    """two light groups: added in linear, added after the display curve, and mixed with Lighten after it, against the picture with both lamps (levels of 255). And a lamp with a group name that does not exist: does Blender say anything, and where does its light go?"""
    s = k.clean(); plate(s, "f", 3, 0, k.principled("f", (.5,) * 3)); ball(s, "b", .3, (0, 0, .3), k.principled("b", (.6, .3, .1), Roughness=.3)); k.card(s, "a", (-2, -1, 2), (0, 0, 0), (.4, .4), 60, group="a"); L = k.card(s, "z", (2, -1, 1.5), (0, 0, 0), (.4, .4), 40, group="z"); k.camera(s, (0, -3, 2), (0, 0, .2), 60, None)
    c = shoot(s, "gm", 160, 120, 64); D = lambda v: np.where(v <= .0031308, 12.92 * v, 1.055 * np.clip(v, 0, 1) ** (1 / 2.4) - .055) * 255; G = [rgb(c, "Combined_" + n) for n in ("a", "z", "world")]; T = D(np.clip(rgb(c), 0, 1)); d = lambda q: float(abs(np.clip(q, 0, 255) - T).mean())
    r = dict(added_linear=d(D(np.clip(sum(G), 0, 1))), added_after_curve=d(sum(D(np.clip(g, 0, 1)) for g in G)), lighten=d(np.maximum.reduce([D(np.clip(g, 0, 1)) for g in G]))); L.lightgroup = "no_such"; c = shoot(s, "gm", 160, 120, 64); G = [rgb(c, "Combined_" + n) for n in ("a", "z", "world")]; r["unknown_group"] = dict(raised=False, light_missing_in_groups=float(1 - sum(G).mean() / rgb(c).mean()), still_in_picture=float(rgb(c).mean())); r["holds"] = r["added_linear"] < .1 < 5 < r["lighten"] and r["unknown_group"]["light_missing_in_groups"] > .1; return r

def turned_with_lamps():
    """a polished object turned a quarter in the picture, with its lamps left in place and with the lamps turned along: difference from the turned picture"""
    from mathutils import Matrix
    def one(obj, lamps):
        s = k.clean(); a = ball(s, "b", .3, mat=k.principled("m", (.8,) * 3, Metallic=1, Roughness=.15), scale=(1, .5, .3)); L = [k.card(s, "l%d" % i, p, (0, 0, 0), (.5, .5), 30) for i, p in enumerate(((1.5, .4, 1), (-1, 1, 1.5)))]; bpy.context.view_layer.update(); R = Matrix.Rotation(math.pi / 2, 4, "Z")
        for o in ([a] if obj else []) + (L if lamps else []): o.matrix_world = R @ o.matrix_world
        k.camera(s, (0, 0, 3), (0, 0, 0), 120, None); return grey(s, "tl", 160, 160, 256)
    a = np.rot90(one(0, 0)); r = dict(lamps_left=float(abs(one(1, 0) - a).mean() / a.mean()), lamps_turned=float(abs(one(1, 1) - a).mean() / a.mean())); r["holds"] = r["lamps_turned"] < .05 < .3 < r["lamps_left"]; return r

def bent_strip():
    """a strip of thickness t bent round an inner radius: stretch of the outer side against t / (2 R + t)"""
    r = {}
    for R, t in ((9, 2), (4.5, 1), (2, 2)): s = k.clean(1); n = 720; L = 2 * math.pi * (R + t / 2) / 4; V = [(L * i / n - L / 2, z, y) for i in range(n + 1) for y in (0, 1) for z in (-t / 2, t / 2)]; o = k.mesh(s, "p", V, [(4 * i, 4 * i + 4, 4 * i + 6, 4 * i + 2) for i in range(n)] + [(4 * i + 1, 4 * i + 3, 4 * i + 7, 4 * i + 5) for i in range(n)]); m = o.modifiers.new("b", "SIMPLE_DEFORM"); m.deform_method = "BEND"; m.angle = math.pi / 2; m.deform_axis = "Z"; W = np.array(k.as_lists(o)[0]).reshape(n + 1, 2, 2, 3); q = [float(np.linalg.norm(np.diff(W[:, 0, z], axis=0), axis=1).sum()) / L - 1 for z in (0, 1)]; r["inner radius %g, thickness %g" % (R, t)] = dict(measured=max(q), other_side=min(q), formula=t / (2 * R + t))
    r["holds"] = all(abs(v["measured"] - v["formula"]) < .002 for v in r.values()); return r

def wood_cuts():
    """growth rings 4 mm apart round an axis 120 mm away, cut by a face across the rings' radius and by one along it: widest and narrowest stripe on a 100 mm wide face"""
    def bands(d): c = np.floor(d / 4); e = np.nonzero(np.diff(c))[0]; w = np.diff(e) * 100 / len(d); return dict(widest=float(w.max()), narrowest=float(w.min()))
    x = np.linspace(-50, 50, 20001); r = dict(plain_sawn=bands(np.hypot(x, 60)), quarter_sawn=bands(120 + x)); r["holds"] = r["plain_sawn"]["widest"] > 3 * r["plain_sawn"]["narrowest"] and r["quarter_sawn"]["widest"] < 1.02 * r["quarter_sawn"]["narrowest"]; return r

def premultiplied_curve():
    """a half covered edge pixel of an object of 0.6 laid over 0.2: error when gamma 1/1.5 is put on the premultiplied value, and when it is put on the straight colour and multiplied again; the same for a plain gain"""
    a, c, b = .5, .6, .2; f = lambda v: v ** (1 / 1.5); true = a * f(c) + (1 - a) * b; r = dict(on_premultiplied=float((f(a * c) + (1 - a) * b) / true - 1), on_straight=float((a * f(a * c / a) + (1 - a) * b) / true - 1), gain_either_way=float((2 * (a * c) - a * (2 * c)))); r["holds"] = abs(r["on_premultiplied"]) > .05 and abs(r["on_straight"]) < 1e-9; return r

def ssim_pools():
    """a picture with noise-like detail; the same mean squared error made by a brightness shift, by blur, and by a fault in 2 % of the area: SSIM mean and mean of the worst 6 %"""
    g = np.exp(-(np.arange(11) - 5) ** 2 / 4.5); g /= g.sum(); C = lambda q: np.apply_along_axis(np.convolve, 1, np.apply_along_axis(np.convolve, 0, q, g, "valid"), g, "valid")
    def ssim(a, b): ma, mb = C(a), C(b); va, vb, ab = C(a * a) - ma ** 2, C(b * b) - mb ** 2, C(a * b) - ma * mb; m = (2 * ma * mb + 1e-4) * (2 * ab + 9e-4) / ((ma ** 2 + mb ** 2 + 1e-4) * (va + vb + 9e-4)); w = np.sort(m.ravel()); return dict(mean=float(m.mean()), worst_6_percent=float(w[:int(len(w) * .06)].mean()))
    R = np.random.default_rng(1); y, x = np.mgrid[0:200, 0:200] / 200; a = .5 + .15 * np.sin(12 * x) * np.cos(9 * y) + .08 * (np.kron(R.random((50, 50)), np.ones((4, 4))) - .5); bl = a.copy()
    for _ in range(4): bl = (bl + np.roll(bl, 1, 0) + np.roll(bl, -1, 0) + np.roll(bl, 1, 1) + np.roll(bl, -1, 1)) / 5
    e = math.sqrt(((bl - a) ** 2).mean()); fault = a.copy(); fault[60:88, 60:88] += R.choice([-1, 1], (28, 28)) * e / math.sqrt(28 * 28 / 40000); r = dict(rms_error=float(e), shift=ssim(a, a + e), blur=ssim(a, bl), local_fault=ssim(a, fault)); r["holds"] = r["shift"]["mean"] > r["blur"]["mean"] and r["local_fault"]["mean"] - r["local_fault"]["worst_6_percent"] > .3; return r

ALL = [stone_surroundings, stone_angles, face_turned_over, denoised_stone, glass_edges, chrome_on_white, run_on_a_diffuser, flat_part, relief_and_lamp_height, coat_or_low_roughness, sheen_on_smooth, guiding, volume_steps, groups_mixed, turned_with_lamps, bent_strip, wood_cuts, premultiplied_curve, ssim_pools]
if __name__ == "__main__": main("look", ALL)
