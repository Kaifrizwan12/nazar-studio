"""proofs_light.py: linking, groups, clamping, relighting, seeds, shadows, mirrors of lamps. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_light.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from mesh_check import box
from mathutils import Vector

def link_and_bounce():
    """a lamp linked to block A only: does light bounced off A still reach its neighbour B? A white, then black"""
    r = {}
    for a in (.8, .02):
        s = k.clean(); A = k.mesh(s, "A", *box((-.05, -.02, 0), (-.01, .02, .04)), k.principled("a", (a,) * 3, Specular_IOR_Level=0)); B = k.mesh(s, "B", *box((.01, -.02, 0), (.05, .02, .04)), k.principled("b", (.8,) * 3)); k.only(k.card(s, "key", (.3, -.1, .15), (-.01, 0, .02), (.05, .05), 3), [A])
        c = k.camera(s, (-.12, 0, .02), (.01, 0, .02), 60, None); A.visible_camera = False; r["A %g" % a] = float(grey(s, "bounce", 60, 60, 256)[24:36, 24:36].mean())
    r["times"] = r["A 0.8"] / max(r["A 0.02"], 1e-9); r["holds"] = r["A 0.8"] > .01 and r["times"] > 5; return r

def empty_blocker():
    """an empty blocker collection: normal shadows, or none?"""
    v = {}
    for mode in ("free", "empty", "another object"):
        s = k.clean(); plate(s, "f", 4, 0, k.principled("p", (.5,) * 3)); b = plate(s, "b", 1, .5, k.principled("q", (0,) * 3)); b.visible_camera = False; o = plate(s, "o", .1, 1, k.principled("z"), 9); l = k.card(s, "key", (0, 0, 3), (0, 0, 0), (.1, .1), 100)
        if mode != "free": c = bpy.data.collections.new("blk"); l.light_linking.blocker_collection = c; c.objects.link(o) if mode != "empty" else None
        k.camera(s, (0, 0, 6), (0, 0, 0), 60, None); g = grey(s, "blk", 60, 60, 64); v[mode] = float(g[27:33, 27:33].mean() / g[2:8, 2:8].mean())
    v["holds"] = v["free"] < .1 and v["empty"] < .1 and v["another object"] > 1; return v

def dot_in_group_name():
    """a light group called Key.001: is its pass filled?"""
    r = {}
    for n in ("Key.001", "Key_001"):
        s = k.clean(); plate(s, "f", 2, 0, k.principled("p")); k.card(s, "l", (0, 0, 2), (0, 0, 0), (1, 1), 50, group=n); k.camera(s, (0, 0, 3), (0, 0, 0), 60, None); c = shoot(s, "dot", 20, 20, 4); r[n] = {a: float(v.mean()) for a, v in c.items() if "Combined_" in a and a.endswith("R")}; r[n]["picture"] = float(rgb(c).mean())
    r["holds"] = max([v for a, v in r["Key.001"].items() if a != "picture"], default=0) < 1e-6 < max(v for a, v in r["Key_001"].items() if a != "picture"); return r

def shiny(s, small=.02, watts=10):
    """a bevelled ring-like solid of steel, a faceted glass block and a dark floor under one small lamp and one soft card"""
    plate(s, "floor", 1, 0, k.principled("f", (.05,) * 3, Roughness=.4)); st = k.principled("m", (.67, .64, .6), Metallic=1, Roughness=.12); turned(s, "ring", [(.03, 0), (.05, .002), (.05, .02), (.03, .022), (.03, 0)], st, 64).location.x = -.06
    g = turned(s, "gem", [(0, 0), (.04, .035), (.04, .04), (.022, .055), (0, .055)], k.glass("g", 1.52), 9, False); g.location = (.06, 0, .001); k.card(s, "spark", (.2, -.3, .4), (0, 0, 0), (small, small), watts); k.card(s, "soft", (-.4, -.2, .5), (0, 0, 0), (.4, .4), 4); return k.camera(s, (0, -.5, .35), (0, 0, .02), 90, None)

def clamp_cuts():
    """what does the indirect clamp (default 10) take from glass? a card of brightness 8, 80 and 800 (watts / pi / area) seen through a clear faceted block, clamp off, 100, 10 and 3; two seeds at clamp 0 give the noise bar"""
    r = {}
    for L in (8, 80, 800):
        for c, seed in ((0, 0), (0, 1), (100, 0), (10, 0), (3, 0)):
            s = k.clean(); shiny(s, .3, .05); s.objects["soft"].data.energy = L * math.pi * .16; s.cycles.sample_clamp_indirect = c; q = pic(s, "clamp", 160, 100, 256, seed=seed, bounces=16)[15:85, 80:145]; g = q.mean(2); r["card %g, clamp %g, seed %d" % (L, c, seed)] = dict(mean_over_card=float(g.mean() / L), brightest_over_card=float(np.sort(g.ravel())[-50:].mean() / L), after_exposure_down=float(np.clip(g / L * 1.0, 0, 1).mean()))
    f = lambda L, c, w: r["card %g, clamp %g, seed 0" % (L, c)][w] / r["card %g, clamp 0, seed 0" % L][w]; r["left_of_the_mean"] = {"card %g, clamp %g" % (L, c): f(L, c, "mean_over_card") for L in (8, 80, 800) for c in (100, 10, 3)}
    r["holds"] = f(8, 10, "mean_over_card") > .97 and f(80, 10, "mean_over_card") < .9; return r

def clamp_and_lamps():
    """matt block B under its own lamp; block A gets 2 or 16 small lamps, same total watts, linked to A. With clamp 10 and with 0, light tree on and off: does B move?"""
    r = {}
    for cl in (10, 0):
        for tree in (True, False):
            v = []
            for n in (2, 16):
                s = k.clean(); s.cycles.use_light_tree = tree; s.cycles.sample_clamp_indirect = cl; plate(s, "f", 1, 0, k.principled("p", (.7,) * 3)); m = k.principled("w", (.6,) * 3); A = turned(s, "A", [(.03, 0), (.05, .002), (.05, .02), (.03, .022), (.03, 0)], k.principled("m", (.9,) * 3, Metallic=1, Roughness=.1), 64); A.location.x = -.07; B = k.mesh(s, "B", *box((.03, -.03, 0), (.09, .03, .05)), m); k.only(k.card(s, "main", (.3, -.2, .5), (.06, 0, 0), (.1, .1), 4), [B])
                for i in range(n): k.only(k.card(s, "x%d" % i, (-.3 + .35 * i / n, -.15, .2), (-.07, 0, 0), (.004, .004), 6 / n, group="x"), [A])
                k.camera(s, (0, -.5, .35), (0, 0, .02), 80, None); c = shoot(s, "cl", 160, 100, 256); v.append((float(rgb(c).mean(2)[35:60, 95:130].mean()), float(rgb(c).mean())))
            r["clamp %d, tree %s" % (cl, tree)] = dict(B_16_lamps_over_2=v[1][0] / v[0][0], whole_picture_16_over_2=v[1][1] / v[0][1])
    r["holds"] = abs(r["clamp 0, tree True"]["B_16_lamps_over_2"] - 1) < .02; return r

def _denoise(s, C, A=None, N=None):
    """OIDN through the compositor, as Blender does it for a file on disk"""
    for n, a in (("c", C), ("a", A), ("n", N)):
        if a is None: continue
    h, w = C.shape[:2]; t = bpy.data.scenes.new("comp"); t.use_nodes = True; q = t.node_tree; q.nodes.clear(); t.render.resolution_x, t.render.resolution_y, t.render.resolution_percentage = w, h, 100; d = q.nodes.new("CompositorNodeDenoise"); d.prefilter = "ACCURATE"; o = q.nodes.new("CompositorNodeComposite"); v = q.nodes.new("CompositorNodeViewer")
    for a, sock in ((C, "Image"), (N, "Normal"), (A, "Albedo")):
        if a is not None: i = q.nodes.new("CompositorNodeImage"); i.image = image("x", a[::-1], "Linear Rec.709"); q.links.new(i.outputs[0], d.inputs[sock])
    q.links.new(d.outputs[0], o.inputs[0]); t.render.engine = "BLENDER_WORKBENCH"; t.camera = bpy.data.objects.new("c", bpy.data.cameras.new("c")); t.collection.objects.link(t.camera); f = t.render.image_settings; f.file_format, f.color_depth = "OPEN_EXR", "32"; t.render.filepath = path("den.exr"); t.render.use_file_extension = False; t.view_settings.view_transform = "Raw" if "Raw" in [x.name for x in t.view_settings.bl_rna.properties["view_transform"].enum_items] else "Standard"
    bpy.ops.render.render(write_still=True, scene="comp"); r = channels(path("den.exr")); bpy.data.scenes.remove(t); return np.stack([next(v for n, v in r.items() if n.split(".")[-1] == c) for c in "RGB"], -1)

def relight():
    """gains on light groups against a real render with those lamps: noisy groups added; groups denoised one by one and added; group shares used as a ratio on the denoised picture; the sum denoised once"""
    def scene(gain=(1, 1, 1)):
        s = k.clean(); plate(s, "f", 1, 0, k.principled("f", (.35, .3, .25), Roughness=.6)); turned(s, "ring", [(.03, 0), (.05, .002), (.05, .02), (.03, .022), (.03, 0)], k.principled("m", (.67, .64, .6), Metallic=1, Roughness=.2), 64).location.x = -.06; ball(s, "b", .03, (.06, 0, .03), k.principled("b", (.1, .2, .5), Roughness=.35))
        for g, (n, l, z, w) in zip(gain, (("key", (.3, -.3, .5), .1, 5), ("rim", (-.4, .3, .3), .05, 4), ("fill", (0, -.6, .4), .3, 2))): k.card(s, n, l, (0, 0, .01), (z, z), w * g)
        k.camera(s, (0, -.5, .35), (0, 0, .02), 80, None); s.view_layers[0].cycles.denoising_store_passes = True; return s
    size = (200, 130); s = scene(); c = shoot(s, "rl", *size, 64); N = rgb(c); G = {n: rgb(c, "Combined_" + n) for n in ("key", "rim", "fill")}; A, nn = (rgb(c, "Denoising " + x) for x in ("Albedo", "Normal")); D = _denoise(s, N, A, nn); dg = {n: _denoise(s, v, A, nn) for n, v in G.items()}
    r = dict(noise_before=float(abs(N - D).mean() / N.mean()), denoised_groups_miss_the_denoised_picture_by=float(abs(sum(dg.values()) - D).mean() / D.mean()))
    for gain in ((1, 1, 1), (2, 1, .5), (3, 1, 1), (6, 1, 1)):
        q = dict(zip(G, gain)); s = scene(gain); ref = pic(s, "ref", *size, 1500, seed=9); e = 1e-4; S = {n: np.stack([_box(v[..., i], 2) for i in range(3)], -1) for n, v in G.items()}
        er = lambda p: float(np.sqrt((((p - ref) / (ref + .02)) ** 2).mean())); r["gains %g %g %g" % gain] = dict(noisy_groups_added=er(sum(q[n] * G[n] for n in G)), denoised_groups_added=er(sum(q[n] * dg[n] for n in G)), ratio_blurred_groups=er(D * (sum(q[n] * S[n] for n in G) + e) / (sum(S.values()) + e)), ratio_denoised_groups=er(D * (sum(q[n] * dg[n] for n in G) + e) / (sum(dg.values()) + e)), sum_then_denoise_once=er(_denoise(s, sum(q[n] * G[n] for n in G), A, nn)))
    v = r["gains 2 1 0.5"]; r["holds"] = v["ratio_denoised_groups"] < v["noisy_groups_added"]; return r

def _box(a, r):
    q = np.pad(a, r, mode="edge"); c = np.pad(q, ((1, 0), (1, 0))).cumsum(0).cumsum(1); n = 2 * r + 1; return (c[n:, n:] - c[:-n, n:] - c[n:, :-n] + c[:-n, :-n]) / n ** 2

def seed_or_samples():
    """noise test: is the correlation of 64 against 256 samples with one seed higher than that of two seeds? (both sample patterns)"""
    r = {}
    for pat in ("TABULATED_SOBOL", "BLUE_NOISE"):
        def one(seed, n): s = k.clean(); shiny(s); s.cycles.sampling_pattern = pat; g = grey(s, "sd", 200, 120, n, seed=seed); return g
        a, b, c = one(1, 64), one(2, 64), one(1, 256); e = one(5, 2048)
        for part, w in (("ring", np.s_[35:75, 30:90]), ("glass", np.s_[25:85, 115:165]), ("floor", np.s_[95:118, 20:180])):
            h = lambda x: np.clip((x - e)[w], *np.percentile((x - e)[w], (1, 99))).ravel(); f = lambda x: np.clip((x - _box(x, 4))[w], *np.percentile((x - _box(x, 4))[w], (1, 99))).ravel(); r["%s, %s" % (pat, part)] = dict(r_two_seeds=float(np.corrcoef(f(a), f(b))[0, 1]), r_64_against_256=float(np.corrcoef(f(a), f(c))[0, 1]), true_noise_two_seeds=float(np.corrcoef(h(a), h(b))[0, 1]), true_noise_64_against_256=float(np.corrcoef(h(a), h(c))[0, 1]))
    r["holds"] = float(np.mean([v["true_noise_64_against_256"] for v in r.values()])) > .2 > float(np.mean([abs(v["true_noise_two_seeds"]) for v in r.values()])); return r

def seed_join():
    """8 seeds of 32 samples joined by the plain mean, the median, and the Gini-guided mean of the engines list, against 4096 samples: error and brightness on metal, glass and floor"""
    P = []
    for i in range(8): s = k.clean(); shiny(s, .01); P.append(pic(s, "sj", 160, 100, 32, seed=i + 1, bounces=16))
    s = k.clean(); shiny(s, .01); ref = pic(s, "sj", 160, 100, 4096, seed=77, bounces=16); P = np.sort(np.stack(P), 0); M = len(P); S = P.sum(0); j = np.arange(1, M + 1)[:, None, None, None]; G = np.where(S > 0, 2 * (j * P).sum(0) / (M * np.maximum(S, 1e-12)) - (M + 1) / M, 0); c = np.floor(G * M / 2).astype(int); K = np.arange(M)[:, None, None, None]; w = (K >= c) & (K < M - c); J = (P * w).sum(0) / w.sum(0); r = {}
    for part, q in (("ring", np.s_[25:65, 20:75]), ("glass", np.s_[20:70, 90:135]), ("floor", np.s_[78:98, 10:150])): r[part] = {n: dict(error=float(np.sqrt((((a - ref) / (ref + .02))[q] ** 2).mean())), brightness=float(a[q].mean() / ref[q].mean())) for n, a in (("mean", P.mean(0)), ("median", np.median(P, 0)), ("gini", J))}
    r["holds"] = all(v["mean"]["error"] < 1.05 * v["gini"]["error"] for v in list(r.values())[:3]) and r["glass"]["median"]["brightness"] < .95 and r["glass"]["gini"]["brightness"] < .97; return r

def shadow_caustics():
    """a clear lens over a white floor with shadow caustics ticked: is the bright patch only there when the lens is big in units? centre of the patch over the open floor"""
    r = {}
    for th in (.0005, .001, .002, .005, .02, .1):
        v = []
        for on in (0, 1):
            s = k.clean(); R = th * 2.5; P = [(R * math.sin(a), R * 2.5 - math.sqrt((R * 2.5) ** 2 - (R * math.sin(a)) ** 2)) for a in np.linspace(0, math.pi / 2, 24)]; top = P[-1][1]; prof = [(x, z) for x, z in P] + [(x, 2 * top - z + th * .1) for x, z in P[::-1]]; l = turned(s, "lens", prof, k.glass("g", 1.5), 64); l.location.z = R * 2; f = plate(s, "f", R * 12, 0, k.principled("f", (.8,) * 3, Specular_IOR_Level=0)); d = bpy.data.lights.new("p", "POINT"); d.shadow_soft_size = 0; d.energy = 1000 * R * R; o = bpy.data.objects.new("p", d); o.location = (0, 0, R * 14); s.collection.objects.link(o); k.to_group(s, o, "p")
            d.cycles.is_caustics_light = bool(on); l.cycles.is_caustics_caster = bool(on); f.cycles.is_caustics_receiver = bool(on); l.visible_camera = False; k.camera(s, (0, 0, R * 40), (0, 0, 0), 200, None); g = grey(s, "mnee", 80, 80, 128); v.append(float(g[36:44, 36:44].mean() / g[2:8, 2:8].mean()))
        r["lens %g mm thick" % (th * 1000 * 1.15)] = dict(off=v[0], on=v[1])
    v = list(r.values()); r["holds"] = v[-1]["on"] > 3 and v[-2]["on"] < .5 and v[0]["on"] < .02; return r

def shadow_edge():
    """shadow edge width = gap x lamp width / lamp distance"""
    r = {}
    for gap in (.002, .01, .03):
        s = k.clean(); plate(s, "f", .4, 0, k.principled("f", (.8,) * 3)); b = k.mesh(s, "b", [(0, -.2, gap), (.2, -.2, gap), (.2, .2, gap), (0, .2, gap)], [(0, 1, 2, 3)], k.principled("k", (0,) * 3, Specular_IOR_Level=0)); b.visible_camera = False; k.card(s, "key", (0, 0, 1), (0, 0, 0), (.2, .2), 20); c = k.camera(s, (0, 0, .5), (0, 0, 0), 100, None); c.data.type = "ORTHO"; w = gap * 1; c.data.ortho_scale = w; g = grey(s, "edge", 200, 10, 1024).mean(0); g = g / g.max(); x = (np.arange(200) + .5) / 200 * w; r["gap %g mm" % (gap * 1000)] = dict(mm=float((np.interp(-.02, -g, x) - np.interp(-.98, -g, x)) / .96 * 1000), theory=gap * .2 / (1 - gap) * 1000)
    r["holds"] = all(abs(v["mm"] / v["theory"] - 1) < .08 for v in r.values()); return r

def lamp_distance():
    """one lamp of fixed watts at 200 and at 400 mm, mirrored in a plate: does a polished plate keep its brightness while a rough one drops? and does Normalize dim the mirror image of a bigger lamp?"""
    r = {}
    for rough in (.05, .6):
        for d, size in ((.2, .3), (.4, .3), (.2, .6)):
            s = k.clean(); plate(s, "p", .04, 0, k.principled("m", (.7,) * 3, Metallic=1, Roughness=rough)); k.card(s, "key", (0, d * .7071, d * .7071), (0, 0, 0), (size, size), 5); k.camera(s, (0, -.3535, .3535), (0, 0, 0), 300, None); r["roughness %g, lamp at %g mm, %g mm wide" % (rough, d * 1000, size * 1000)] = float(grey(s, "dist", 60, 60, 256)[25:35, 25:35].mean())
    v = list(r.values()); r["polished_far_over_near"], r["rough_far_over_near"], r["polished_double_size"] = v[1] / v[0], v[4] / v[3], v[2] / v[0]; r["holds"] = abs(v[1] / v[0] - 1) < .05 and v[4] / v[3] < .6 and abs(v[2] / v[0] - .25) < .02; return r

def mirror_geometry():
    """flat polished face 40 mm wide, camera at 500, card at 150: is it just full with a card of 52 and not with 45? and on a polished tube, does a card seen from 40 to 100 degrees show from R sin 20 to R sin 50?"""
    r = {}
    for w in (45, 52, 53):
        s = k.clean(1); plate(s, "p", 40, 0, k.principled("m", (1,) * 3, Metallic=1, Roughness=0)); c = k.camera(s, (0, 0, 500), (0, 0, 0), 300, None); q = plate(s, "card", w, 150, k.emission("e")); q.visible_camera = False; g = grey(s, "flat", 200, 200, 16); px = 200 / 60; lo, hi = int(100 - 19.5 * px), int(100 + 19.5 * px); r["card %d mm" % w] = float((g[100, lo:hi] > .9).mean())
    s = k.clean(1); t = turned(s, "tube", [(20, -60), (20, 60)], k.principled("m", (1,) * 3, Metallic=1, Roughness=0), 512); D = 4000; A = np.radians(np.linspace(40, 100, 60)); V = [(D * math.sin(a), D * math.cos(a), z) for a in A for z in (-900, 900)]; k.mesh(s, "card", V, [(2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(59)], k.emission("e")).visible_camera = False; t.rotation_euler.x = 0
    c = k.camera(s, (0, 8000, 0), (0, 0, 0), 6000, None); g = grey(s, "tube", 480, 20, 32)[8:12].mean(0); x = abs((np.arange(480) + .5) / 480 * 48 - 24) / 20; on = x[(g > .5)]; r["tube_band"] = [float(on.min()), float(on.max())]; r["theory"] = [math.sin(math.radians(20)), math.sin(math.radians(50))]
    r["holds"] = r["card 52 mm"] > .99 > r["card 45 mm"] and abs(r["tube_band"][0] - .342) < .02 and abs(r["tube_band"][1] - .766) < .02; return r

def behind_the_camera():
    """polished plate square to the lens, soft cards at both sides, black world: how dark is it, and what do a card behind the camera, and a tilt of 5 degrees, change?"""
    r = {}
    for mode in ("nothing behind", "card behind", "tilted 5, small card at 10 degrees"):
        s = k.clean(1); p = plate(s, "p", 40, 0, k.principled("m", (.7,) * 3, Metallic=1, Roughness=.1)); k.camera(s, (0, 0, 500), (0, 0, 0), 300, None)
        for x in (-1, 1): plate(s, "side%d" % x, 200, 0, k.emission("e")).matrix_world = _facing((x * 400, 0, 200))
        if mode == "card behind": plate(s, "back", 200, 600, k.emission("b"))
        if mode.startswith("tilted"): p.rotation_euler.y = math.radians(5); a = math.radians(10); q = plate(s, "spot", 120, 0, k.emission("b")); q.matrix_world = _facing((600 * math.sin(a), 0, 600 * math.cos(a)))
        g = grey(s, "back", 60, 60, 64)[20:40, 20:40]; r[mode] = shown(s, [(float(g.mean()),) * 3], view="Standard")[0][0]
    r["holds"] = r["nothing behind"] < 20 and r["card behind"] > 120 and r["tilted 5, small card at 10 degrees"] > 120; return r

def _facing(p):
    from mathutils import Matrix
    d = -Vector(p).normalized(); return Matrix.Translation(p) @ d.to_track_quat("Z", "Y").to_matrix().to_4x4()

def group_noise():
    """gain on one group: from which gain on is the relit picture visibly noisier than the picture it came from? lamps of three sizes, 64 samples"""
    r = {}
    for size in (.02, .1, .4):
        N = []
        for seed in (1, 2): s = k.clean(); plate(s, "f", 1, 0, k.principled("f", (.4,) * 3)); ball(s, "b", .04, (0, 0, .04), k.principled("b", (.3,) * 3, Roughness=.3)); k.card(s, "key", (.4, -.3, .4), (0, 0, 0), (.3, .3), 8); k.card(s, "rim", (-.4, .3, .3), (0, 0, 0), (size, size), 2); k.camera(s, (0, -.5, .3), (0, 0, .03), 80, None); c = shoot(s, "gn", 160, 100, 64, seed=seed); N.append((rgb(c).mean(2), rgb(c, "Combined_rim").mean(2)))
        q = lambda g: float(((N[0][0] + (g - 1) * N[0][1]) - (N[1][0] + (g - 1) * N[1][1])).std() / 2 ** .5 / (N[0][0] + (g - 1) * N[0][1]).mean()); r["lamp %g mm" % (size * 1000)] = {"gain %g" % g: q(g) for g in (1, 2, 3, 6, 10)}
    r["holds"] = r["lamp 20 mm"]["gain 2"] < 1.15 * r["lamp 20 mm"]["gain 1"] and r["lamp 400 mm"]["gain 3"] > 1.4 * r["lamp 400 mm"]["gain 1"]; return r

ALL = [link_and_bounce, empty_blocker, dot_in_group_name, clamp_cuts, clamp_and_lamps, relight, seed_or_samples, seed_join, shadow_caustics, shadow_edge, lamp_distance, mirror_geometry, behind_the_camera, group_noise]
if __name__ == "__main__": main("light", ALL)
