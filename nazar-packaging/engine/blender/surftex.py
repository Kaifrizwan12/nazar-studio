# Runs INSIDE Blender only (bpy). Not part of CI; test on a real scene with a 10-second low-sample render.
# SURFACE TEXTURE (exec'd by a pack script just before render): a real material texture (a photo or an AI texture the client approved in writing, disclosed) on chosen materials.
# env SURFTEX="matname[|matname2]=texture.jpg:colourK:bumpK:tile_m;..."   colour = multiply into the existing base colour (normalised to the texture mean),
# bump = the texture's relief chained onto the existing normal. Object-space box mapping, so every face gets grain at true scale. Foil/print stay as they are.
import os, bpy
for _spec in [s for s in os.environ.get("SURFTEX", "").split(";") if s.strip()]:
    _names, _rest = _spec.split("="); _p = _rest.split(":"); _path = _p[0]
    _ck = float(_p[1]) if len(_p) > 1 else 0.5; _bk = float(_p[2]) if len(_p) > 2 else 0.2; _tile = float(_p[3]) if len(_p) > 3 else 0.06
    if not os.path.exists(_path): print("SURFTEX missing", _path); continue
    _img = bpy.data.images.load(_path); _px = list(_img.pixels[:])                    # texture mean -> keep the print's own brightness
    _mean = sum(_px[i] + _px[i + 1] + _px[i + 2] for i in range(0, len(_px), 4 * 97)) / (3 * len(range(0, len(_px), 4 * 97)))
    _lm = ((_mean + 0.055) / 1.055) ** 2.4
    for _m in bpy.data.materials:
        if _m.name not in _names.split("|") or not _m.use_nodes: continue
        _N = _m.node_tree.nodes; _L = _m.node_tree.links
        _b = next((n for n in _N if n.type == "BSDF_PRINCIPLED"), None)
        if not _b: continue
        _tc = _N.new("ShaderNodeTexCoord"); _mp = _N.new("ShaderNodeMapping"); _s = 1.0 / _tile; _mp.inputs["Scale"].default_value = (_s, _s, _s)
        _L.new(_tc.outputs["Object"], _mp.inputs["Vector"])
        _t = _N.new("ShaderNodeTexImage"); _t.image = _img; _t.projection = "BOX"; _t.projection_blend = 0.3; _t.extension = "MIRROR"
        _L.new(_mp.outputs["Vector"], _t.inputs["Vector"])
        if _ck > 0:
            _sc = _N.new("ShaderNodeVectorMath"); _sc.operation = "SCALE"; _sc.inputs["Scale"].default_value = 1.0 / max(_lm, 0.02); _L.new(_t.outputs["Color"], _sc.inputs[0])
            _mx = _N.new("ShaderNodeMix"); _mx.data_type = "RGBA"; _mx.blend_type = "MULTIPLY"; _mx.inputs["Factor"].default_value = _ck
            _bc = _b.inputs["Base Color"]
            if _bc.is_linked: _src = _bc.links[0].from_socket; _L.remove(_bc.links[0]); _L.new(_src, _mx.inputs[6])
            else: _mx.inputs[6].default_value = _bc.default_value
            _L.new(_sc.outputs[0], _mx.inputs[7]); _L.new(_mx.outputs[2], _bc)
        if _bk > 0:
            _bp = _N.new("ShaderNodeBump"); _bp.inputs["Strength"].default_value = _bk; _bp.inputs["Distance"].default_value = 0.0003
            _L.new(_t.outputs["Color"], _bp.inputs["Height"]); _nm = _b.inputs["Normal"]
            if _nm.is_linked: _src = _nm.links[0].from_socket; _L.remove(_nm.links[0]); _L.new(_src, _bp.inputs["Normal"])
            _L.new(_bp.outputs["Normal"], _nm)
        print("SURFTEX", _m.name, os.path.basename(_path), _ck, _bk)
