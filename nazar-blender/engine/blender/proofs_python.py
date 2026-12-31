"""proofs_python.py: scripting habits: operators or data, stale values, names, arrays, picture comparison. Same use as proofs.py.
  blender -b --factory-startup --python-exit-code 1 -P proofs_python.py -- <out folder> [name ...]"""
import os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from proofs_common import *
import bmesh
from mathutils import Vector

def operators_or_data():
    """600 cubes by bpy.ops.mesh.primitive_cube_add, by bpy.data with own meshes, and by bpy.data with one shared mesh: seconds; and does an operator fail when the context is wrong?"""
    r = {}; s = k.clean(); t = time.time()
    for i in range(600): bpy.ops.mesh.primitive_cube_add(location=(i, 0, 0))
    r["operators s"] = time.time() - t
    for shared in (False, True):
        s = k.clean(); t = time.time(); m = None
        for i in range(600):
            if m is None or not shared: b = bmesh.new(); bmesh.ops.create_cube(b, size=2); m = bpy.data.meshes.new("c"); b.to_mesh(m); b.free()
            o = bpy.data.objects.new("c", m); o.location.x = i; s.collection.objects.link(o)
        r["data, %s s" % ("one mesh" if shared else "own meshes")] = time.time() - t
    k.clean()
    try: r["bevel with nothing active"] = str(bpy.ops.mesh.bevel())
    except RuntimeError as e: r["bevel with nothing active"] = "RuntimeError: " + str(e)[:90]
    r["holds"] = r["operators s"] > 5 * r["data, own meshes s"]; return r

def stale_values():
    """is matrix_world of a child old after its parent moved, until view_layer.update()? Does the mesh of an object know its modifiers?"""
    s = k.clean(); e = bpy.data.objects.new("e", None); s.collection.objects.link(e); o = plate(s, "p", 1, 0, None); o.parent = e; bpy.context.view_layer.update(); e.location.x = 5; a = o.matrix_world.translation.x; own = e.matrix_world.translation.x; bpy.context.view_layer.update(); b = o.matrix_world.translation.x; m = o.modifiers.new("s", "SUBSURF"); m.levels = 2; m.subdivision_type = "SIMPLE"; ev = o.evaluated_get(bpy.context.evaluated_depsgraph_get())
    r = dict(child_x_before_update=a, moved_object_itself_before_update=own, child_x_after=b, faces_on_the_object=len(o.data.polygons), faces_evaluated=len(ev.data.polygons)); r["holds"] = a == 0 and b == 5 and r["faces_on_the_object"] == 1 and r["faces_evaluated"] == 16; return r

def translated_names():
    """with a translated interface that also translates new names, does nodes['Principled BSDF'] still work? And lookup by type, and socket names?"""
    r = {}
    for l in ("de_DE", "fr_FR", "ja_JP"):
        k.clean(); v = bpy.context.preferences.view
        try: v.language = l
        except TypeError as e: r[l] = "not in this build: " + str(e)[:80]; continue
        v.use_translate_new_dataname = True; m = bpy.data.materials.new("m"); m.use_nodes = True; n = m.node_tree.nodes; e = n.new("ShaderNodeEmission"); im = n.new("ShaderNodeTexImage"); b = next((x for x in n if x.type == "BSDF_PRINCIPLED"), None)
        r[l] = dict(name_lookup_works="Principled BSDF" in n, principled_is_called=b.name if b else None, new_nodes_are_called=[e.name, im.name], socket_names_stay=b is not None and "Base Color" in b.inputs)
    v = bpy.context.preferences.view; v.language = "en_US"; q = [x for x in r.values() if isinstance(x, dict)]; r["holds"] = bool(q) and all(x["socket_names_stay"] for x in q) and any(x["new_nodes_are_called"][0] != "Emission" for x in q); return r

def names_and_users():
    """two materials asked for the same name, a name longer than allowed, and after saving and opening: which material without a user is still there?"""
    k.clean(); a, b = bpy.data.materials.new("Steel"), bpy.data.materials.new("Steel"); long = bpy.data.materials.new("x" * 80); b.use_fake_user = True; plate(bpy.context.scene, "p", 1, 0, None); r = dict(names=[a.name, b.name], long_name_kept=len(long.name)); f = path("users.blend"); bpy.ops.wm.save_as_mainfile(filepath=f, check_existing=False); bpy.ops.wm.open_mainfile(filepath=f); r["after reopening"] = [m.name for m in bpy.data.materials]
    r["holds"] = r["names"][1] == "Steel.001" and r["after reopening"] == ["Steel.001"]; return r

def bulk_arrays():
    """moving 250,000 points: a Python loop, foreach_set on vertices with a list, float32, float64, and on the position attribute with float32"""
    s = k.clean(); o = plate(s, "p", 1, 0, None, n=500); m = o.data; n = len(m.vertices); a = np.empty(n * 3, np.float32); m.vertices.foreach_get("co", a); r = {"points": n}
    t = time.time(); [setattr(v, "co", a[3 * i:3 * i + 3]) for i, v in enumerate(m.vertices)]; r["loop s"] = time.time() - t
    for name, x in (("list", a.tolist()), ("float32", a), ("float64", a.astype(np.float64))): t = time.perf_counter(); [m.vertices.foreach_set("co", x) for _ in range(5)]; r["foreach_set %s s" % name] = (time.perf_counter() - t) / 5
    q = m.attributes["position"].data; t = time.perf_counter(); [q.foreach_set("vector", a) for _ in range(20)]; r["position attribute, float32 s"] = (time.perf_counter() - t) / 20; t = time.perf_counter(); [q.foreach_set("vector", a.astype(np.float64)) for _ in range(5)]; r["position attribute, float64 s"] = (time.perf_counter() - t) / 5
    L = [tuple(map(float, a[3 * i:3 * i + 3])) for i in range(n)]; t = time.perf_counter(); [setattr(v, "co", c) for v, c in zip(m.vertices, L)]; r["loop over ready tuples s"] = time.perf_counter() - t; r["attribute is faster than the loop by"] = r["loop over ready tuples s"] / r["position attribute, float32 s"]
    r["float32 is faster than the loop by"] = r["loop s"] / max(r["foreach_set float32 s"], 1e-7); r["float32 is faster than a list by"] = r["foreach_set list s"] / max(r["foreach_set float32 s"], 1e-7); r["holds"] = r["attribute is faster than the loop by"] > 50; return r

def same_picture():
    """Blender's own test (a pixel counts over 0.016, fail above 1 %) in screen values 0-1: same seed, another seed, roughness 0.30 to 0.32, a moved highlight, a scratch of 12 x 2 px"""
    def one(seed=0, rough=.3, spp=128, dx=0): s = k.clean(); k.world(s, (.3, .3, .3)); plate(s, "f", 1, 0, k.principled("f", (.4, .4, .4))); ball(s, "b", .2, (0, 0, .2), k.principled("b", (.5, .1, .05), Roughness=rough)); k.card(s, "key", (.6 + dx, -.6, 1), (0, 0, .1), (.2, .2), 12); k.camera(s, (0, -1.6, 1), (0, 0, .15), 60, None); p = pic(s, "sp", 256, 192, spp, seed=seed); return np.clip(np.where(p <= .0031308, 12.92 * p, 1.055 * np.clip(p, 1e-9, None) ** (1 / 2.4) - .055), 0, 1)
    a = one(); sc = a.copy(); sc[100:102, 120:132] += .15; r = {}
    for n, x, y in (("same seed", a, one()), ("other seed", a, one(1)), ("other seed, 1024 samples each", one(3, spp=1024), one(4, spp=1024)), ("roughness 0.32", a, one(rough=.32)), ("lamp moved 1 cm", a, one(dx=.01)), ("scratch", a, sc)):
        d = abs(x - y).max(2); c = d.reshape(12, 16, 16, 16).mean((1, 3)); r[n] = dict(percent_over=float((d > .016).mean() * 100), worst_16px_cell=float(c.max()), blender_says="fail" if (d > .016).mean() > .01 else "pass")
    r["holds"] = r["same seed"]["percent_over"] == 0 and r["scratch"]["blender_says"] == "pass"; return r

ALL = [operators_or_data, stale_values, translated_names, names_and_users, bulk_arrays, same_picture]
if __name__ == "__main__": main("python", ALL)
