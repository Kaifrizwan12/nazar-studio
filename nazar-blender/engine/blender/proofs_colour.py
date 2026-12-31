"""proofs_colour.py: view transforms, exposure, file formats, denoising guides, mask edges. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_colour.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
from proofs_light import _denoise

def lin(c): c = np.asarray(c, float) / 255; return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)
def srgb(c): c = np.clip(np.asarray(c, float), 0, 1); return 255 * np.where(c <= .0031308, 12.92 * c, 1.055 * c ** (1 / 2.4) - .055)
NEUTRAL = "Khronos PBR Neutral"
def neutral_inverse(c):
    """the value that Khronos PBR Neutral turns into linear c (Khronos, Apache-2.0)"""
    c = np.asarray(c, float).copy(); P = c.max(); d = .24
    if P > .76: o = d * d / (1 - P) - d + .76; q = .15 * (o - P) + 1; c = (c + (1 / q - 1) * P) * q * o / P
    y = c.min(); f = .04
    if y < .04: x = math.sqrt(y / 6.25); f = x - 6.25 * x * x
    return c + f

def view_values():
    """what fixed linear values show under each view: white 1.0, middle grey 0.18, and a brand red, gold and blue typed in as their hex value and, for Neutral, as the inverse value"""
    s = k.clean(); r = {}; brand = dict(red=(179, 32, 42), gold=(212, 160, 23), blue=(20, 60, 140), green=(40, 120, 70), cream=(240, 230, 210))
    for v in ("Standard", "AgX", "Filmic", NEUTRAL):
        q = shown(s, [(x, x, x) for x in (.18, .8, 1, 2, 4, 16)] + [tuple(lin(c)) for c in brand.values()], view=v); r[v] = dict({"grey %g" % x: q[i][0] for i, x in enumerate((.18, .8, 1, 2, 4, 16))}, **{n: q[6 + i] for i, n in enumerate(brand)})
    q = shown(s, [tuple(neutral_inverse(lin(c))) for c in brand.values()], view=NEUTRAL); r["Neutral, inverse value"] = dict(zip(brand, q)); r["inverse of the red"] = neutral_inverse(lin(brand["red"])); r["want"] = brand
    off = lambda a: max(max(abs(x - y) for x, y in zip(a[n], c)) for n, c in brand.items()); r["largest miss in levels"] = {n: off(r[n]) for n in ("Standard", "AgX", "Filmic", NEUTRAL, "Neutral, inverse value")}
    m = r["largest miss in levels"]; r["holds"] = m["Neutral, inverse value"] <= 2 and m["Standard"] <= 1 and m["AgX"] > 15 and r["AgX"]["grey 1"] < 205; return r

def lit_brand_colour():
    """a lit plastic plate facing the camera in an even white room of strength 1: how far is the shown colour from the hex of its base colour, by view and by colour?"""
    r = {}; C = dict(mid=(160, 120, 110), light=(225, 215, 205), red=(179, 32, 42), dark=(30, 30, 34), gold=(212, 160, 23), blue=(20, 60, 140))
    for n, c in C.items():
        s = k.clean(); k.world(s, (1, 1, 1)); plate(s, "p", 1, 0, k.principled("m", tuple(lin(c)), Roughness=.5)); k.camera(s, (0, 0, 2), (0, 0, 0), 100, None); p = pic(s, "lit", 24, 24, 512).mean((0, 1)); r[n] = dict(want=c, inside=bool(((lin(c) >= .08) & (lin(c) <= .8)).all()), linear=p)
        for v in ("Standard", "AgX", NEUTRAL): q = shown(s, [tuple(p)], view=v)[0]; r[n][v] = q; r[n]["miss " + v] = max(abs(a - b) for a, b in zip(q, c))
    r["holds"] = all(v["miss " + NEUTRAL] <= 6 for v in r.values() if v["inside"]) and all(v["miss AgX"] > v["miss " + NEUTRAL] for v in r.values() if v["inside"]); return r

def exposure_is_a_multiply():
    """is one stop of exposure (scene view and film) the same as doubling the linear values, so no new render is needed?"""
    s = k.clean(); q = [(.05, .1, .2), (.3, .1, .05)]; d = [tuple(2 * x for x in c) for c in q]; r = {}
    for v in ("Standard", NEUTRAL, "AgX"): s.view_settings.exposure = 1; a = shown(s, q, view=v); s.view_settings.exposure = 0; b = shown(s, d, view=v); r[v + ", levels apart"] = int(max(abs(x - y) for m, n in zip(a, b) for x, y in zip(m, n)))
    o = []
    for e in (1, 2): s = k.clean(); s.cycles.film_exposure = e; plate(s, "p", 1, 0, k.principled("m")); k.card(s, "key", (.5, -.5, 1), (0, 0, 0), (.2, .2), 5); k.camera(s, (0, 0, 2), (0, 0, 0), 60, None); o.append(pic(s, "ex", 48, 48, 32))
    r["film exposure 2 against 1"] = float(o[1].sum() / o[0].sum()); r["holds"] = max(v for n, v in r.items() if "levels" in n) <= 1 and abs(r["film exposure 2 against 1"] - 2) < .002; return r

def _shiny(s, grain=True):
    m = k.principled("cloth", (.35, .25, .2), Roughness=.7); t = m.node_tree; b = node(m, "BSDF_PRINCIPLED"); w = new(t, "ShaderNodeTexNoise", Scale=260, Detail=3); g = t.nodes.new("ShaderNodeTexCoord"); t.links.new(g.outputs["Object"], w.inputs[0]); c = t.nodes.new("ShaderNodeValToRGB"); c.color_ramp.elements[0].position, c.color_ramp.elements[1].position = .45, .55; c.color_ramp.elements[0].color, c.color_ramp.elements[1].color = (.2, .14, .1, 1), (.45, .35, .28, 1); t.links.new(w.outputs[0], c.inputs[0]); t.links.new(c.outputs[0], b.inputs["Base Color"]); h = new(t, "ShaderNodeBump", Distance=.002); t.links.new(w.outputs[0], h.inputs["Height"]); t.links.new(h.outputs[0], b.inputs["Normal"])
    plate(s, "cloth", .4, 0, m); ball(s, "steel", .035, (-.05, 0, .035), k.principled("steel", (.6, .6, .6), Metallic=1, Roughness=.12)); ball(s, "matt", .035, (.05, 0, .035), k.principled("matt", (.1, .2, .5), Roughness=.5)); k.card(s, "key", (.3, -.3, .5), (0, 0, 0), (.1, .1), 4); k.card(s, "dim", (-.5, .2, .3), (0, 0, 0), (.3, .3), .3); k.camera(s, (0, -.35, .35), (0, 0, .02), 80, None)

def denoise_guides():
    """error against a clean render (relative, in 8 px cells and per pixel) of a 6-sample picture: as it is, denoised without guides, with albedo, with albedo and normal"""
    s = k.clean(); _shiny(s); s.view_layers[0].cycles.denoising_store_passes = True; c = shoot(s, "dn", 240, 160, 6); C = rgb(c); A, N = (rgb(c, "Denoising " + x) for x in ("Albedo", "Normal")); ref = pic(s, "dnr", 240, 160, 2048, seed=7); r = {}
    parts = dict(cloth=np.s_[120:158, 10:230], steel=np.s_[55:95, 55:95], matt=np.s_[55:95, 145:185])
    for n, p in dict(noisy=C, no_guides=_denoise(s, C), albedo=_denoise(s, C, A), albedo_normal=_denoise(s, C, A, N)).items(): e = ((p - ref) / (ref + .02)) ** 2; r[n] = dict(all=float(np.sqrt(e.mean())), **{q: float(np.sqrt(e[w].mean())) for q, w in parts.items()}, detail_kept_on_cloth=float(np.corrcoef(p[parts["cloth"]].ravel(), ref[parts["cloth"]].ravel())[0, 1]))
    r["holds"] = r["albedo_normal"]["cloth"] < r["no_guides"]["cloth"] and r["albedo_normal"]["all"] < .95 * r["no_guides"]["all"]; return r

def codecs():
    """one dim light group stored as ZIP half, DWAA and full float, then made 4 times brighter: how far from the full float file? And which type do Cryptomatte layers get in a 16 bit file?"""
    import OpenImageIO as oiio
    r = {}; P = {}
    for depth, codec in (("32", "ZIP"), ("16", "ZIP"), ("16", "DWAA")):
        s = k.clean(); _shiny(s); s.view_layers[0].use_pass_cryptomatte_object = True; f = s.render.image_settings; old = k.render
        # scene_kit writes 32 bit: set the wanted type on a copy of its steps
        g = s.render; g.resolution_x, g.resolution_y, g.resolution_percentage, g.use_file_extension = 240, 160, 100, False; f.file_format = "OPEN_EXR_MULTILAYER"; f.color_depth, f.exr_codec = depth, codec; s.cycles.samples, s.cycles.use_denoising, s.cycles.use_adaptive_sampling = 128, False, False; g.filepath = path("codec_%s_%s.exr" % (depth, codec)); bpy.ops.render.render(write_still=True)
        c = channels(g.filepath); n = "%s bit %s" % (depth, codec); P[n] = rgb(c, "Combined_dim"); i = oiio.ImageInput.open(g.filepath); sp = i.spec(); t = {}
        for j, name in enumerate(sp.channelnames): t["cryptomatte" if "Crypto" in name else "picture"] = str(sp.channelformats[j]) if len(sp.channelformats) else str(sp.format)
        i.close(); r[n] = dict(types=t, kilobytes=os.path.getsize(g.filepath) // 1024)
    a = P["32 bit ZIP"]; show = lambda x: srgb(4 * x)
    for n, p in P.items(): d = abs(show(p) - show(a)); r[n].update(largest_miss_in_levels_after_x4=float(d.max()), mean_miss=float(d.mean()), relative=float(abs(p - a).mean() / a.mean()))
    r["holds"] = r["16 bit ZIP"]["largest_miss_in_levels_after_x4"] < .5; return r

def mask_edges():
    """are object index edges stepped and Cryptomatte edges smooth? A white ball on black: compare both masks with the true coverage (the picture itself)"""
    from proofs_glass import _crypto
    s = k.clean(); b = ball(s, "ball", .3, mat=k.emission("e"), n=64); b.pass_index = 1; k.camera(s, (0, -3, 0), (0, 0, 0), 100, None); v = s.view_layers[0]; v.use_pass_object_index = True; v.use_pass_cryptomatte_object = True; v.use_pass_z = True; c = shoot(s, "me", 200, 200, 128); T = rgb(c)[..., 0]; I = next(q for n, q in c.items() if n.endswith("IndexOB.X")); M = _crypto(c, "ball"); edge = (T > .02) & (T < .98)
    r = dict(edge_pixels=int(edge.sum()), index_between_0_and_1=int(((I > .02) & (I < .98)).sum()), cryptomatte_between=int(((M > .02) & (M < .98)).sum()), index_mean_miss_at_edge=float(abs(I - T)[edge].mean()), cryptomatte_mean_miss=float(abs(M - T)[edge].mean())); r["holds"] = r["index_between_0_and_1"] == 0 and r["cryptomatte_mean_miss"] < .05 < r["index_mean_miss_at_edge"]; return r

ALL = [view_values, lit_brand_colour, exposure_is_a_multiply, denoise_guides, codecs, mask_edges]
if __name__ == "__main__": main("colour", ALL)
