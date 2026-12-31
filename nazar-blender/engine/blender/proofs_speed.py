"""proofs_speed.py: windows, noise and time, loops, turning teeth, memory of light groups, merging samples. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_speed.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from proofs_colour import _shiny
from proofs_light import _denoise

def window_seam():
    """a 480 px picture in two halves: denoised each and put side by side, denoised each with 96 px of overlap and cut, or joined noisy and denoised once. Step at the join against the picture denoised in one go"""
    s = k.clean(); _shiny(s); s.view_layers[0].cycles.denoising_store_passes = True; W, H = 480, 240; c = shoot(s, "ws", W, H, 24); C, A, N = rgb(c), rgb(c, "Denoising Albedo"), rgb(c, "Denoising Normal"); D = _denoise(s, C, A, N); r = {}; m = W // 2
    half = lambda a, b: _denoise(s, C[:, a:b], A[:, a:b], N[:, a:b]); cut = np.concatenate([half(0, m), half(m, W)], 1); over = np.concatenate([half(0, m + 96)[:, :m], half(m - 96, W)[:, 96:]], 1)
    s.render.use_border, s.render.use_crop_to_border = True, False; s.render.border_min_x, s.render.border_max_x, s.render.border_min_y, s.render.border_max_y = 0, .5, 0, 1; b = rgb(shoot(s, "wb", W, H, 24)); r["noisy window against the full frame, largest"] = float(abs(b[:, :m] - C[:, :m]).max())
    for n, x in (("no overlap", cut), ("96 px overlap", over)): e = abs(x - D) / (D + .02); r[n] = dict(at_the_join=float(e[:, m - 4:m + 4].mean()), elsewhere=float(e[:, 20:m - 100].mean()), step_across_the_join=float(np.mean((x[:, m] - x[:, m - 1]) - (D[:, m] - D[:, m - 1])) / D.mean()), worst_row=float(abs((x[:, m] - x[:, m - 1]) - (D[:, m] - D[:, m - 1])).max() / D.mean()))
    r["holds"] = r["noisy window against the full frame, largest"] < 1e-4 and r["no overlap"]["at_the_join"] > 3 * r["96 px overlap"]["at_the_join"]; return r

def noise_and_time():
    """64 against 256 samples: how much less noise and how much more time? And the light tree with 1 lamp and with 40 lamps: noise and seconds"""
    def one(lamps, tree, n, seed):
        s = k.clean(); plate(s, "f", 2, 0, k.principled("f", (.5, .5, .5))); ball(s, "b", .2, (0, 0, .2), k.principled("b", (.6, .3, .2), Roughness=.4)); g = np.random.default_rng(0)
        for i in range(lamps): x, y = g.uniform(-1, 1, 2); k.card(s, "l%d" % i, (x, y, .3 + .5 * g.random()), (x * .5, y * .5, 0), (.05, .05), 6 / lamps * g.uniform(.2, 2), group="all")
        s.cycles.use_light_tree = tree; k.camera(s, (0, -2, 1.6), (0, 0, .1), 50, None); t = time.time(); p = grey(s, "nt", 160, 120, n, seed=seed); return p, time.time() - t
    r = {}
    for lamps in (1, 40):
        for tree in (False, True):
            q = {}
            for n in (64, 256): (a, ta), (b, tb) = one(lamps, tree, n, 1), one(lamps, tree, n, 2); d = (a - b) / (a + b + 1e-3) * 2; q[n] = (float(np.percentile(abs(d), 68) / 2 ** .5), (ta + tb) / 2, float(np.sqrt((d ** 2).mean() / 2)))
            r["%d lamps, tree %s" % (lamps, "on" if tree else "off")] = dict(noise_64=q[64][0], noise_256=q[256][0], noise_ratio=q[256][0] / q[64][0], ratio_with_outliers=q[256][2] / q[64][2], seconds_256=q[256][1], noise2_x_time=q[256][0] ** 2 * q[256][1] * 1e6)
    r["holds"] = .35 < np.mean([v["noise_ratio"] for v in r.values()]) < .62 and r["40 lamps, tree on"]["noise2_x_time"] < r["40 lamps, tree off"]["noise2_x_time"]; return r

def _gear(s, teeth=8):
    P = [(0, 0)] + [((.42 if (i // 2) % 2 else .3) * math.cos(a), (.42 if (i // 2) % 2 else .3) * math.sin(a)) for i in range(4 * teeth) for a in [math.pi * (i + (.5 if i % 2 else 0)) / (2 * teeth)]]; n = len(P) - 1
    return k.mesh(s, "gear", [(x, y, 0) for x, y in P], [(0, 1 + i, 1 + (i + 1) % n) for i in range(n)], k.emission("e"))

def loop():
    """a turn keyed at frames 1 and N + 1 against keys at 1 and N: is every step alike, also over the join, with Linear and with the default easing?"""
    from bpy_extras import anim_utils
    r = {}; N = 12
    for end, how in ((N + 1, "LINEAR"), (N, "LINEAR"), (N + 1, "BEZIER")):
        s = k.clean(); o = _gear(s); s.frame_start, s.frame_end = 1, N
        for f, a in ((1, 0), (end, 2 * math.pi)): o.rotation_euler.z = a; o.keyframe_insert("rotation_euler", index=2, frame=f)
        d = o.animation_data; bag = anim_utils.action_get_channelbag_for_slot(d.action, d.action_slot)
        for q in bag.fcurves.find("rotation_euler", index=2).keyframe_points: q.interpolation = how
        a = []
        for f in range(1, N + 1): s.frame_set(f); a.append(math.degrees(o.evaluated_get(bpy.context.evaluated_depsgraph_get()).rotation_euler.z))
        st = np.diff(a); r["last key at %s, %s" % ("N+1" if end > N else "N", how.lower())] = dict(step_inside=[float(st.min()), float(st.max())], step_over_the_join=float(round(360 + a[0] - a[-1], 3) % 360))
    v = list(r.values()); r["holds"] = abs(v[0]["step_over_the_join"] - 30) < .01 and v[1]["step_over_the_join"] < .01; return r

def turning_teeth():
    """a wheel with 8 teeth turned by a part of a tooth per frame: which way and how far does it seem to move, with sharp frames and with half a frame of motion blur? (best match of two frames, turned from -half to +half a tooth)"""
    s = k.clean(); o = _gear(s); k.camera(s, (0, 0, 3), (0, 0, 0), 100, None); r = {}; W = 160; rad = W * .33; T = np.radians(np.arange(0, 360, .5)); at = lambda g: g[np.clip((W / 2 - rad * np.sin(T)).round().astype(int), 0, W - 1), np.clip((W / 2 + rad * np.cos(T)).round().astype(int), 0, W - 1)]
    for blur in (False, True):
        for part in (.25, .45, .75, 1.0):
            o.animation_data_clear()
            for f in (0, 1, 2, 3): o.rotation_euler.z = math.radians(45 * part) * f; o.keyframe_insert("rotation_euler", index=2, frame=f)
            s.render.use_motion_blur = blur; g = []
            for f in (1, 2): s.frame_set(f); g.append(at(grey(s, "tt", W, W, 32)))
            a, b = (q - q.mean() for q in g); c = [float((np.roll(a, i) * b).sum()) for i in range(-45, 45)]; r["%.2f tooth per frame%s" % (part, ", blur" if blur else "")] = dict(seems_to_move=float((np.argmax(c) - 45) / 90), contrast=float(g[0].std()))
    r["holds"] = abs(r["0.25 tooth per frame"]["seems_to_move"] - .25) < .05 and abs(r["0.75 tooth per frame"]["seems_to_move"] + .25) < .05 and abs(r["1.00 tooth per frame"]["seems_to_move"]) < .05; return r

def group_memory():
    """a 1500 x 1500 picture with 0, 4, 8 light groups: highest memory of the process (full float)"""
    r = {}; P = 1500 * 1500
    for n in (0, 4, 8):
        s = k.clean(); v = s.view_layers[0]; s.world.lightgroup = ""; ball(s, "b", .3, mat=k.principled("b")); k.camera(s, (0, -3, 0), (0, 0, 0), 85, None)
        for i in range(8): o = k.card(s, "l%d" % i, (i * .2, -1, 1), (0, 0, 0), (.1, .1), 3, group="g%d" % min(i, max(n - 1, 0)))
        while len(v.lightgroups) > n: v.active_lightgroup_index = len(v.lightgroups) - 1; bpy.ops.scene.view_layer_remove_lightgroup()
        r["%d groups" % n] = dict(groups=len(v.lightgroups), peak_mb=(k.render(s, path("gm%d.exr" % n), 1500, 1500, 1), peak_mb())[1])
    a, b, c = (r["%d groups" % n] for n in (0, 4, 8)); r["bytes per pixel per group"] = float((c["peak_mb"] - b["peak_mb"]) * 1e6 / P / 4); r["holds"] = c["groups"] == 8 and b["groups"] == 4 and 12 <= r["bytes per pixel per group"] <= 80; return r

def merge():
    """two halves of 64 samples (Sample Subset) merged against one render of 64: difference, and what comes back when an input is missing"""
    f = []; r = {}
    for off, n in ((0, 64), (0, 32), (32, 32)):
        s = k.clean(); _shiny(s); c = s.cycles
        if n < 64: c.use_sample_subset, c.sample_offset, c.sample_subset_length = True, off, n
        f.append(k.render(s, path("mg_%d_%d.exr" % (off, n)), 160, 100, 64))
    o = path("mg_out.exr")
    if os.path.exists(o): os.replace(o, o + ".old")
    try: r["merge returns"] = str(bpy.ops.cycles.merge_images(input_filepath1=f[1], input_filepath2=f[2], output_filepath=o))
    except RuntimeError as e: r["merge returns"] = "error " + str(e)[:150]
    a = rgb(channels(f[0])); b, c = (rgb(channels(x)) for x in f[1:]); r["mean of the halves against one render, largest"] = float(abs((b + c) / 2 - a).max()); r["one half against one render, mean"] = float(abs(b - a).mean() / a.mean())
    if os.path.exists(o): r["merged against one render, largest"] = float(abs(rgb(channels(o)) - a).max())
    bad = path("mg_bad.exr")
    try: r["with a missing input"] = str(bpy.ops.cycles.merge_images(input_filepath1=f[1], input_filepath2=path("no_such.exr"), output_filepath=bad))
    except RuntimeError as e: r["with a missing input"] = "error " + str(e)[:150]
    s = k.clean(); _shiny(s); small = k.render(s, path("mg_small.exr"), 80, 50, 32)
    for n, i, q in (("with inputs of two sizes", small, path("mg_bad2.exr")), ("with an output folder that is not there", f[2], path("none/x.exr"))):
        try: r[n] = str(bpy.ops.cycles.merge_images(input_filepath1=f[1], input_filepath2=i, output_filepath=q)) + (" file" if os.path.exists(q) else " no file")
        except RuntimeError as e: r[n] = "error " + str(e)[:150]
    r["file made with a missing input"] = os.path.exists(bad); r["holds"] = r["mean of the halves against one render, largest"] < 1e-3 and "merged against one render, largest" in r; return r

ALL = [window_seam, noise_and_time, loop, turning_teeth, group_memory, merge]
if __name__ == "__main__": main("speed", ALL)
