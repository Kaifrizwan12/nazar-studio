"""helpers.py - small Blender (bpy) helpers for product renders, each one from a real failure. Runs INSIDE Blender only.

    import sys; sys.path.insert(0, "<skills>/nazar-packaging/engine/blender"); import helpers as H

  H.end_mask(nt, axis="Z", thr=0.9)   mask socket for an end face from OBJECT-space normals. A world-space normal test
                                      ("normal.z > 0.9") fails on a lying or rotated object: its whole top side passes and
                                      the end texture smears along the body.
  H.region_mix(nt, mask, value_socket, bsdf_input)   apply a material tweak (sheen, coat, subsurface) only inside a mask.
                                      Global BSDF inputs leak onto protected areas (an approved tip, a printed band).
  H.assert_linked(mat, "Base Color", ...)   fail loudly when an input you meant to drive is unlinked (a one-line edit
                                      whose trailing comment swallowed the link renders a flat colour, silently).
  H.debug_dump()                      every visible mesh: parent, material slots, set of face material indices, world bbox.
                                      Settles "what is that stray object" in seconds; call it under a DEBUGOBJ env and exit.
  H.remark_faces(obj, test, index)    re-mark per-face material slots AFTER mesh.materials.clear() (which zeroes every
                                      polygon's material_index) and after re-adding slots.
"""
import bpy
from mathutils import Vector


def end_mask(nt, axis="Z", thr=0.9, absolute=False):
    """Returns an output socket: 1 where the object-space normal's `axis` component > thr (abs() for both ends)."""
    N, L = nt.nodes, nt.links
    geo = N.new("ShaderNodeNewGeometry")
    vt = N.new("ShaderNodeVectorTransform"); vt.vector_type = "NORMAL"; vt.convert_from = "WORLD"; vt.convert_to = "OBJECT"
    L.new(geo.outputs["Normal"], vt.inputs["Vector"])
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(vt.outputs["Vector"], sep.inputs["Vector"])
    src = sep.outputs[axis.upper()]
    if absolute:
        ab = N.new("ShaderNodeMath"); ab.operation = "ABSOLUTE"; L.new(src, ab.inputs[0]); src = ab.outputs[0]
    gt = N.new("ShaderNodeMath"); gt.operation = "GREATER_THAN"; gt.inputs[1].default_value = thr; L.new(src, gt.inputs[0])
    return gt.outputs[0]


def region_mix(nt, mask, value, bsdf_input):
    """bsdf_input = mask * value. `value` is a float or a socket. Use for sheen/coat/subsurface weights on one region."""
    N, L = nt.nodes, nt.links
    m = N.new("ShaderNodeMath"); m.operation = "MULTIPLY"; L.new(mask, m.inputs[0])
    if isinstance(value, (int, float)):
        m.inputs[1].default_value = value
    else:
        L.new(value, m.inputs[1])
    L.new(m.outputs[0], bsdf_input)
    return m


def assert_linked(mat, *inputs):
    b = next(n for n in mat.node_tree.nodes if n.type == "BSDF_PRINCIPLED")
    missing = [i for i in inputs if not b.inputs[i].is_linked]
    if missing:
        raise RuntimeError(f"{mat.name}: unlinked {missing} (texture silently dropped?)")


def debug_dump():
    for o in bpy.context.scene.objects:
        if o.type != "MESH" or o.hide_render:
            continue
        bb = [o.matrix_world @ Vector(c) for c in o.bound_box]
        lo = [round(min(v[i] for v in bb) * 1000, 1) for i in range(3)]; hi = [round(max(v[i] for v in bb) * 1000, 1) for i in range(3)]
        idx = sorted({p.material_index for p in o.data.polygons})
        print(f"OBJ {o.name:24s} parent={o.parent.name if o.parent else '-':12s} slots={[s.material.name if s.material else None for s in o.material_slots]} "
              f"face_idx={idx} bbox_mm={lo}..{hi}")


def remark_faces(obj, test, index):
    """test(polygon) -> bool. Sets material_index on matching faces; returns the count (0 means your test is wrong)."""
    n = 0
    for p in obj.data.polygons:
        if test(p):
            p.material_index = index; n += 1
    return n
