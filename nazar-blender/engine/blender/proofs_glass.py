"""proofs_glass.py: stones, clear covers, drinks, coats, coloured glass, masks through glass. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_glass.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
import bmesh
from mesh_check import box, report
from mathutils import Matrix, Vector

def cut(s, name, planes, mat, size=1.0, start=None):
    """a convex solid from planes [(outward normal, point)], cut out of a big block"""
    b = bmesh.new(); bmesh.ops.create_cube(b, size=4)
    for n, p in planes:
        q = bmesh.ops.bisect_plane(b, geom=b.verts[:] + b.edges[:] + b.faces[:], plane_co=p, plane_no=n, clear_outer=True, dist=1e-7); e = [x for x in q["geom_cut"] if isinstance(x, bmesh.types.BMEdge)]
        if e: bmesh.ops.contextual_create(b, geom=e)
    bmesh.ops.recalc_face_normals(b, faces=b.faces); bmesh.ops.scale(b, vec=(size,) * 3, verts=b.verts); m = bpy.data.meshes.new(name); b.to_mesh(m); b.free(); m.materials.append(mat); o = bpy.data.objects.new(name, m); s.collection.objects.link(o); return o

def facet(tilt, az, p): t, a = math.radians(tilt), math.radians(az); return (math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t)), p
def on(r, az, z): a = math.radians(az); return (r * math.cos(a), r * math.sin(a), z)
def brilliant(pav=40.75):
    P = []; g = .012; h = .215 * math.tan(math.radians(34.5))
    for i in range(64): P.append(facet(90, i * 5.625, on(.5, i * 5.625, 0)))
    P.append(((0, 0, 1), (0, 0, g + h)))
    for i in range(8):
        a = 45 * i; P += [facet(34.5, a, on(.5, a, g)), facet(180 - pav, a, on(.5, a, -g)), facet(21.4, a + 22.5, on(.285, a, g + h))]
        for d in (-11.25, 11.25): P += [facet(41.1, a + d, on(.5, a, g)), facet(180 - pav - 1.15, a + d, on(.5, a, -g))]
    return P
def step():
    P = [((0, 0, 1), (0, 0, .015 + sum(.2 / 3 * math.tan(math.radians(t)) for t in (40, 34.5, 32))))]
    for a, d in ((0, .7), (90, .5), (180, .7), (270, .5), *((x, (.7 + .5 - .14) / 2 ** .5) for x in (45, 135, 225, 315))):
        P.append(facet(90, a, on(d, a, 0))); zc, zp = .015, -.015
        for i, t in enumerate((40, 34.5, 32)): P.append(facet(t, a, on(d - i * .2 / 3, a, zc))); zc += .2 / 3 * math.tan(math.radians(t))
        for i, t in enumerate((53.5, 42, 37.5)): P.append(facet(180 - t, a, on(d - i * .5 / 3, a, zp))); zp -= .5 / 3 * math.tan(math.radians(t))
    return P

def stone(kind, rough=0.0, glossy=12, total=16, clamp=0, spp=128, light="cards", ior=2.417, seed=0, px=160, tilt=0):
    """10 mm stone over grey with cards all round and a dark disc at the lens (23 degrees); returns the grey picture and the stone's mask"""
    s = k.clean(); m = k.glass("g", ior, rough); o = cut(s, "stone", brilliant() if kind == "round" else step(), m, .01); q = report(*k.as_lists(o)); assert q["ok"], q; o.location.z = .006; o.rotation_euler = (math.radians(tilt), 0, .2); plate(s, "g", .2, 0, k.principled("p", (.18,) * 3)); L = .2
    if light == "cards":                                                                                     # a dome of bright and dark bands, dark round the lens
        t = s.world.node_tree; t.nodes.clear(); w = t.nodes.new("ShaderNodeOutputWorld"); b = t.nodes.new("ShaderNodeBackground"); c = t.nodes.new("ShaderNodeTexCoord"); z = t.nodes.new("ShaderNodeSeparateXYZ"); r = t.nodes.new("ShaderNodeValToRGB"); r.color_ramp.interpolation = "CONSTANT"; t.links.new(c.outputs["Generated"], z.inputs[0]); t.links.new(z.outputs[2], r.inputs[0]); t.links.new(r.outputs[0], b.inputs[0]); t.links.new(b.outputs[0], w.inputs[0]); e = r.color_ramp.elements; e[0].position, e[0].color = 0, (.9,) * 3 + (1,); e[1].position, e[1].color = math.cos(math.radians(23)), (0, 0, 0, 1)
    else: k.world(s, (.3,) * 3); d = plate(s, "lamp", .02, .3, k.emission("e", (1,) * 3, 500), .12); d.data.flip_normals()
    s.cycles.sample_clamp_indirect = clamp; c = k.camera(s, (0, 0, L), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = .0145 if kind == "step" else .0105; s.view_layers[0].use_pass_object_index = True; o.pass_index = 1
    r = s.render; r.resolution_x = r.resolution_y = px; f = _raw(s, "stone", px, px, spp, seed, total, glossy, total); i = next(v for n, v in f.items() if n.endswith("IndexOB.X")); return rgb(f).mean(2), i > .99

def _raw(s, name, w, h, spp, seed, total, glossy, trans):
    c = s.cycles; f = path(name + ".exr"); r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = w, h, 100; r.use_file_extension = False; r.filepath = f; r.image_settings.file_format = "OPEN_EXR_MULTILAYER"; r.image_settings.color_depth = "32"
    c.samples, c.seed, c.use_denoising, c.use_adaptive_sampling, c.max_bounces, c.glossy_bounces, c.transmission_bounces = spp, seed, False, False, total, glossy, trans; bpy.ops.render.render(write_still=True); return channels(f)

def bounces_in_stones():
    """a round brilliant and a step cut in diamond: how much light is lost at Glossy bounces 2, 4, 8, 12 against 24 (total 24)? and does Transmission alone do it?"""
    r = {}
    for kind in ("round", "step"):
        a, m = stone(kind, glossy=24, total=24)
        for g in (2, 4, 8, 12): b, _ = stone(kind, glossy=g, total=24); r["%s, glossy %d" % (kind, g)] = dict(mean=float(b[m].mean() / a[m].mean()), black_share=float((b[m] < .05).mean()), black_share_at_24=float((a[m] < .05).mean()))
        b, _ = stone(kind, glossy=12, total=12); r["%s, glossy 12, total 12" % kind] = dict(mean=float(b[m].mean() / a[m].mean())); b, _ = stone(kind, glossy=12, total=16); r["%s, glossy 12, total 16" % kind] = dict(mean=float(b[m].mean() / a[m].mean()))
    r["holds"] = r["step, glossy 4"]["mean"] < .9 and r["round, glossy 4"]["mean"] < .9 and r["step, glossy 12, total 16"]["mean"] > .94; return r

def rough_facets():
    """polish in a stone: roughness 0, 0.003, 0.012, 0.028, 0.05: share of black, contrast between neighbours, difference from the polished one"""
    r = {}
    for kind in ("round", "step"):
        a = None
        for v in (0, .003, .012, .028, .05, .1): b, m = stone(kind, v); a = b if a is None else a; d = abs(np.diff(b, axis=1))[m[:, 1:]]; r["%s, roughness %g" % (kind, v)] = dict(black_share=float((b[m] < .05).mean()), contrast=float(b[m].std() / b[m].mean()), steepest_step=float(np.percentile(d, 99)), changed=float(abs(b - a)[m].mean() / a[m].mean()))
    r["holds"] = r["step, roughness 0.003"]["changed"] < .02 and r["round, roughness 0.028"]["changed"] > .03 and r["round, roughness 0.028"]["contrast"] < .95 * r["round, roughness 0"]["contrast"]; return r

def clamp_in_stones():
    """small lamp of strength 500 on a brilliant: brightest half percent of the stone at indirect clamp 10, 50, 100 and 0"""
    r = {}
    for c in (0, 100, 50, 10): b, m = stone("round", clamp=c, light="lamp", spp=512); q = np.sort(b[m]); r["clamp %d" % c] = dict(brightest=float(q[-len(q) // 200:].mean()), mean=float(q.mean()), white_share=float((q > 1).mean()))
    r["holds"] = r["clamp 10"]["brightest"] < .7 * r["clamp 0"]["brightest"]; return r

def window_share():
    """round cuts with a pavilion of 38 and 40.75 degrees in diamond, sapphire and glass 1.52 over a bright ground in a dark world: how much of the stone lets the ground straight through?"""
    r = {}
    for pav in (38, 40.75, 43):
        for n in (2.417, 1.768, 1.52):
            s = k.clean(); s.cycles.sample_clamp_indirect = 0; o = cut(s, "st", brilliant(pav), k.glass("g", n), 1); o.location.z = .6; plate(s, "g", 40, 0, k.emission("e")); c = k.camera(s, (0, 0, 5), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = 1.05; g = grey(s, "win", 120, 120, 64, bounces=16); y, x = np.mgrid[:120, :120] - 59.5; g = g[np.hypot(x, y) < 55]; r["pavilion %g, index %g" % (pav, n)] = float((g > .5).mean())
    r["holds"] = r["pavilion 38, index 2.417"] < .05 and r["pavilion 38, index 1.52"] > .2 and r["pavilion 43, index 1.52"] < .05; return r

def caustics_switch():
    """polished ball and matt ball under a 5 mm glass plate, one area lamp above: what do the caustics switches, the plate's shadow and a linked lamp do to each? against no plate"""
    r = {}
    for mode in ("no plate", "plate, caustics on", "plate, caustics off", "plate, caustics off, no shadow from the plate", "plate, caustics on, no shadow from the plate", "plate, lamp linked to the balls only", "plate, linked, plate in the lamp's set too", "plate, linked, plate hidden from glossy rays", "plate, linked, plate hidden from glossy and transmission rays"):
        s = k.clean(); A = ball(s, "metal", .015, (-.02, 0, .015), k.principled("m", (.9,) * 3, Metallic=1, Roughness=.1)); B = ball(s, "matt", .015, (.02, 0, .015), k.principled("w", (.7,) * 3, Specular_IOR_Level=0)); plate(s, "f", .3, 0, k.principled("f", (.1,) * 3)); l = k.card(s, "key", (0, .25, .25), (0, 0, 0), (.1, .1), 3); s.cycles.sample_clamp_indirect = 0
        if mode != "no plate":
            g = k.mesh(s, "glass", *box((-.08, -.08, .04), (.08, .08, .045)), k.glass("g", 1.52)); s.cycles.caustics_reflective = s.cycles.caustics_refractive = "off" not in mode; g.visible_shadow = "no shadow" not in mode
            if "linked" in mode: k.only(l, [A, B] + ([g] if "set too" in mode else [])); g.visible_shadow = False
            if "hidden" in mode: g.visible_glossy = False; g.visible_transmission = "transmission" not in mode
        k.camera(s, (0, -.1, .25), (0, 0, .01), 100, None); p = grey(s, "cau", 160, 100, 512); w = lambda x: p[25:70, x - 22:x + 22]; r[mode] = dict(metal_top=float(np.sort(w(48).ravel())[-12:].mean()), matt_top=float(np.percentile(w(112), 90)))
    f = lambda m, w: r[m][w] / r["no plate"][w]; r["share_of_no_plate"] = {m: {w: f(m, w) for w in ("metal_top", "matt_top")} for m in list(r)}; q = r["share_of_no_plate"]; a = "plate, caustics off"; r["holds"] = q["plate, caustics on, no shadow from the plate"]["matt_top"] > 1.2 and q[a]["metal_top"] > .8 and q[a]["matt_top"] < .1 and q["plate, caustics off, no shadow from the plate"]["matt_top"] > .8 and q["plate, lamp linked to the balls only"]["metal_top"] < .2 and q["plate, linked, plate in the lamp's set too"]["metal_top"] > .8; return r

def drink():
    """glass tube 30 mm outside, 26 inside, red drink: how wide does the drink look, and how bright is the wall edge? air gap 0.1 mm, overlap 0.2 mm, shared faces"""
    r = {}; N = 128; H = 40
    def raw(s, name, R, n, flip=False):
        V = [(R * math.cos(2 * math.pi * i / N), R * math.sin(2 * math.pi * i / N), z) for z in (-H, H) for i in range(N)]; F = [(i, (i + 1) % N, N + (i + 1) % N, N + i) for i in range(N)]; return k.mesh(s, name, V, [f[::-1] for f in F] if flip else F, n, True)
    for mode in ("gap", "overlap", "shared faces"):
        s = k.clean(1); g = k.glass("g", 1.52); red = k.glass("w", 1.333); t = red.node_tree; a = new(t, "ShaderNodeVolumeAbsorption", Density=.5); a.inputs[0].default_value = (1, .02, .02, 1); t.links.new(a.outputs[0], node(red, "OUTPUT_MATERIAL").inputs["Volume"]); raw(s, "out", 15, g)
        if mode == "shared faces": w = k.glass("wet", 1.333 / 1.52); t = w.node_tree; a = new(t, "ShaderNodeVolumeAbsorption", Density=.5); a.inputs[0].default_value = (1, .02, .02, 1); t.links.new(a.outputs[0], node(w, "OUTPUT_MATERIAL").inputs["Volume"]); raw(s, "wet", 13, w)
        else: raw(s, "in", 13, g, True); raw(s, "drink", 12.9 if mode == "gap" else 13.2, red)
        k.mesh(s, "back", [(-200, 100, -150), (200, 100, -150), (200, 100, 150), (-200, 100, 150)], [(0, 1, 2, 3)], k.emission("e")); k.world(s, (.0,) * 3); c = k.camera(s, (0, -400, 0), (0, 0, 0), 100, None); c.data.type = "ORTHO"; c.data.ortho_scale = 34; p = pic(s, "drink", 340, 12, 256, bounces=16).mean(0); q = p[:, 0] - p[:, 1]; x = (np.arange(340) + .5) / 10 - 17; on_ = abs(x[(q > .15 * p[:, 0].max()) & (abs(x) < 15)]); c_ = p[165:175].mean(0); r[mode] = dict(drink_half_width=float(on_.max()), seen_at_12mm=[float(v) for v in p[int(170 + 125)]], centre=[float(v) for v in c_], rim_14_to_15=[float(v) for v in p[312:319].mean(0)], theory_half_width_with_drink_at_13=min(15, 13 * 1.52))
    r["holds"] = r["shared faces"]["drink_half_width"] > 14.5 and r["overlap"]["drink_half_width"] > 14.5 and r["gap"]["drink_half_width"] < 14; return r

def matte_through_glass():
    """red cube under a clear slab, camera 35 degrees off: does Cryptomatte find the cube with Film > Transparent Glass off and on, with a Transparent BSDF, and does the object index?"""
    r = {}
    for mode in ("no cover", "glass", "glass, film sees through glass", "transparent bsdf"):
        s = k.clean(1); b = k.mesh(s, "cube", *box((-5, -5, 0), (5, 5, 10)), k.emission("red", (1, 0, 0))); m = k.glass("g", 1.5)
        if mode == "transparent bsdf": m = bpy.data.materials.new("t"); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); a, o = t.nodes.new("ShaderNodeBsdfTransparent"), t.nodes.new("ShaderNodeOutputMaterial"); t.links.new(a.outputs[0], o.inputs[0])
        if mode != "no cover": k.mesh(s, "slab", *box((-60, -60, 12), (60, 60, 17)), m)
        plate(s, "f", 200, -.01, k.emission("k", (0, 0, .2))); a = math.radians(35); k.camera(s, (0, -200 * math.sin(a), 200 * math.cos(a)), (0, 0, 5), 200, None); v = s.view_layers[0]; v.use_pass_cryptomatte_object = True; v.use_pass_object_index = True; b.pass_index = 1; s.render.film_transparent = mode.endswith("through glass"); s.cycles.film_transparent_glass = mode.endswith("through glass")
        c = shoot(s, "mat", 160, 160, 64); seen = rgb(c)[..., 0]; seen = seen / max(seen.max(), 1e-9) > .5; h = _crypto(c, "cube"); i = next(v for n, v in c.items() if n.endswith("IndexOB.X")) > .5
        off = lambda M: None if M.sum() < 20 else [float(np.nonzero(M)[1].mean() - np.nonzero(seen)[1].mean()), float(np.nonzero(M)[0].mean() - np.nonzero(seen)[0].mean())]; r[mode] = dict(cube_pixels_seen=int(seen.sum()), cryptomatte_pixels=int((h > .3).sum()), coverage=float(np.median(h[h > .3])) if (h > .3).any() else 0, offset_px=off(h > .3), index_pixels=int(i.sum()), index_offset_px=off(i))
    r["holds"] = r["glass"]["cryptomatte_pixels"] == 0 and r["glass, film sees through glass"]["cryptomatte_pixels"] > 100 and r["transparent bsdf"]["cryptomatte_pixels"] > 100; return r

def _crypto(c, name):
    """coverage of one object from the Cryptomatte layers"""
    import struct
    def mm3(b, seed=0):
        M = 0xffffffff; h = seed; n = len(b) // 4 * 4; rot = lambda x, r: ((x << r) | (x >> (32 - r))) & M
        for i in range(0, n, 4): q = struct.unpack("<I", b[i:i + 4])[0] * 0xcc9e2d51 & M; q = rot(q, 15) * 0x1b873593 & M; h = (rot(h ^ q, 13) * 5 + 0xe6546b64) & M
        q = 0; t = b[n:]
        for i in range(len(t) - 1, -1, -1): q = q << 8 | t[i]
        if t: h ^= rot(q * 0xcc9e2d51 & M, 15) * 0x1b873593 & M
        h ^= len(b); h = (h ^ h >> 16) * 0x85ebca6b & M; h = (h ^ h >> 13) * 0xc2b2ae35 & M; return h ^ h >> 16
    h = mm3(name.encode()); e = h >> 23 & 255; h ^= (1 << 23) if e in (0, 255) else 0; want = struct.unpack("<f", struct.pack("<I", h))[0]; L = {}
    for n, v in c.items():
        if "CryptoObject" in n: a, b = n.rsplit(".", 1); L.setdefault(a, {})[{"r": "R", "g": "G", "b": "B", "a": "A"}.get(b, b)] = v
    out = 0
    for v in L.values(): out = out + np.where(v["R"] == np.float32(want), v["G"], 0) + np.where(v["B"] == np.float32(want), v["A"], 0)
    return np.asarray(out, float)

def mirror_shares():
    """how much does one face mirror? plain dielectric 1.5 at 0, 45, 60, 70, 80 degrees; bare and coated (Thin Film 100 nm, 1.38) sapphire and glass head on"""
    r = {}; fr = lambda a, n: (lambda c, t: (((c - n * t) / (c + n * t)) ** 2 + ((t - n * c) / (t + n * c)) ** 2) / 2)(math.cos(a), math.sqrt(1 - (math.sin(a) / n) ** 2))
    def face(n, deg, film=0):
        s = k.clean(); m = k.principled("m", (0, 0, 0), Roughness=0, IOR=n, Thin_Film_Thickness=film, Thin_Film_IOR=1.38); plate(s, "p", 1, 0, m); k.world(s, (1, 1, 1)); a = math.radians(deg); k.camera(s, (0, -50 * math.sin(a), 50 * math.cos(a)), (0, 0, 0), 3000, None); return pic(s, "mir", 20, 20, 256)[8:12, 8:12].mean((0, 1))
    for d in (0, 45, 60, 70, 80): r["index 1.5 at %d" % d] = dict(share=float(face(1.5, d).mean()), theory=fr(math.radians(d), 1.5))
    for n in (1.768, 1.52):
        for f in (0, 100): r["index %g, film %d nm" % (n, f)] = [float(v) for v in face(n, 0, f)]
    r["holds"] = all(abs(v["share"] - v["theory"]) < .004 for v in r.values() if isinstance(v, dict)) and np.mean(r["index 1.768, film 100 nm"]) < .012 and np.mean(r["index 1.52, film 100 nm"]) < .02; return r

def tint_by_depth():
    """coloured glass by depth: density = -ln(T) / d. Is the light left after 50 mm the wanted share, and its square after 100 mm? (faces taken out by a clear block of the same size)"""
    r = {}; T = (.8, .4, .1); a = [-math.log(t) / .05 for t in T]; D = max(a); v = {}
    for d in (.05, .1):
        for on_ in (0, 1):
            s = k.clean(); m = k.glass("g", 1.5); t = m.node_tree
            if on_: q = new(t, "ShaderNodeVolumeAbsorption", Density=D); q.inputs[0].default_value = (*[1 - x / D for x in a], 1); t.links.new(q.outputs[0], node(m, "OUTPUT_MATERIAL").inputs["Volume"])
            k.mesh(s, "b", *box((-.1, -.1, 0), (.1, .1, d)), m); plate(s, "e", .19, -.01, k.emission("e")); k.camera(s, (0, 0, 2), (0, 0, 0), 1000, None); v[d, on_] = pic(s, "tint", 24, 24, 256)[8:16, 8:16].mean((0, 1))
        r["%d mm" % (d * 1000)] = [float(x) for x in v[d, 1] / v[d, 0]]
    r["wanted_at_50"] = T; r["wanted_at_100"] = [t * t for t in T]; r["holds"] = max(abs(np.array(r["50 mm"]) - T)) < .02 and max(abs(np.array(r["100 mm"]) - np.array(T) ** 2)) < .02; return r

ALL = [bounces_in_stones, rough_facets, clamp_in_stones, window_share, caustics_switch, drink, matte_through_glass, mirror_shares, tint_by_depth]
if __name__ == "__main__": main("glass", ALL)
