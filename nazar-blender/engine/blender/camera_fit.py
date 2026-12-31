"""camera_fit.py: put the camera where the subject fills a safe box in the picture, by solving, without trial renders; and check any camera against
that box. Used INSIDE Blender, on a scene from scene_kit.

    import camera_fit as c
    cam, r = c.fit(s, [bottle, cap], (1080, 1350), focal=85, azimuth=30, elevation=12, safe=(.1, .1, .9, .7), focus=(0, -30, 90))
    r = c.check(s, [bottle, cap], (1080, 1350), safe=(.1, .1, .9, .7), frames=[1, 24, 48], min_fill=.9)     # the scene's camera, as it is now
    r["ok"], r["bounds"], r["fill"], r["breaks"]                    # breaks = {frame: ["right", "near_clip", ...]}

  safe = left, bottom, right, top as parts of the picture (0 to 1, from the bottom left). size = the pixels you will render: another shape, another fit.
  azimuth 0 looks from -Y, 90 from +X; elevation 90 looks straight down. focus = what must be sharp, a point or an object: it is never guessed.
  blender -b --factory-startup --python-exit-code 1 -P camera_fit.py -- --selftest          (needs Blender, so it is not in CI)

What it cannot do: say if the angle or the lens is a good one, see if something stands in front, or fit an orthographic or panoramic camera. It counts every
vertex of the objects you name, after modifiers, but not geometry node instances, shadows, reflections or blur. A lens shift is kept as given, not solved."""

# Parts of this file are ported and changed from EL4CTEO/blender-skills, commit 04fbfe6, skills/blender-camera-framing/scripts/camera_frame.py. Their licence:
#
# MIT License. Copyright (c) 2026 EL4CTEO
# Permission is hereby granted, free of charge, to any person obtaining a copy of this software and associated documentation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to whom the Software is furnished to do so, subject to the following conditions:
# The above copyright notice and this permission notice shall be included in all copies or substantial portions of the Software.
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
# SOFTWARE.

import math, os, sys; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from mathutils import Vector
import scene_kit as k

SIDES = ("left", "bottom", "right", "top")

def _setup(s, size, safe):
    b = np.asarray(safe, float)
    if b.shape != (4,) or not (0 <= b[0] < b[2] <= 1 and 0 <= b[1] < b[3] <= 1): raise ValueError("safe is left, bottom, right, top, each 0 to 1: %s" % (safe,))
    s.render.resolution_x, s.render.resolution_y, s.render.resolution_percentage = *size, 100; bpy.context.view_layer.update(); return b

def _points(objects):
    P = []
    for o in objects:
        V = k.as_lists(o)[0]
        if not V: raise ValueError("%s has no vertices to fit" % o.name)
        P.append(np.array(V))
    return np.concatenate(P)

def _over(s, frames):
    """go to each frame, then back to where the scene was; no frames = the scene as it stands"""
    if not frames: yield s.frame_current; return
    old = s.frame_current, s.frame_subframe
    try:
        for n in frames: s.frame_set(n); yield n
    finally: s.frame_set(old[0], subframe=old[1])

def _window(s, data):
    """the picture's edges one unit in front of the lens; view_frame knows the sensor fit, the shift and the pixel shape"""
    if data.type != "PERSP": raise ValueError("only a perspective camera can be fitted or checked, not " + data.type)
    c = np.array(data.view_frame(scene=s)); p = c[:, :2] / -c[:, 2:3]; return p.min(0), p.max(0)

def fit(s, objects, size, focal=85.0, azimuth=0.0, elevation=0.0, safe=(.05, .05, .95, .95), focus=None, f=11.0, shift=(0, 0), sensor=36.0, frames=None):
    """a new scene camera that holds the objects in the safe box over all frames, as large as it can -> (camera, check)"""
    b = _setup(s, size, safe)
    if f and focus is None: raise ValueError("say what must be sharp: focus=(x, y, z) or an object, or f=None for no blur")
    P = np.concatenate([_points(objects) for _ in _over(s, frames)]); mid = (P.min(0) + P.max(0)) / 2; a, e = math.radians(azimuth), math.radians(elevation)
    look = Vector((-math.cos(e) * math.sin(a), math.cos(e) * math.cos(a), -math.sin(e))); sharp = Vector(focus.matrix_world.translation if hasattr(focus, "matrix_world") else mid if focus is None else focus)
    cam = k.camera(s, Vector(mid) - look, mid, focal, f, sharp, sensor, shift); d = cam.data; R = np.array(cam.matrix_basis.to_3x3()); lo, hi = _window(s, d)
    left, right = lo + b[:2] * (hi - lo), lo + b[2:] * (hi - lo); q = (P - mid) @ R; xy, z = q[:, :2], q[:, 2:3]
    # every point asks for left <= (x - cx) / (distance - z) <= right: the nearest distance both axes allow, then centred in what is spare
    low, high = (xy + z * right).max(0), (xy + z * left).min(0)
    far = max(((low - high) / (right - left)).max(), z.max() + max(np.linalg.norm(np.ptp(q, 0)) * .01, 2 * d.clip_start))
    cam.location = mid + R @ np.array([*((low + high - (left + right) * far) / 2), far])
    if f: d.dof.focus_distance = -(cam.matrix_basis.inverted() @ sharp).z
    return cam, check(s, objects, size, safe, frames)

def check(s, objects, size, safe=(.05, .05, .95, .95), frames=None, min_fill=None):
    """which side of the safe box is broken in which frame, and how much of the box is used (its tighter side, 1 = full)"""
    b = _setup(s, size, safe); breaks, boxes = {}, []
    if s.camera is None: raise ValueError("the scene has no camera")
    for n in _over(s, frames):
        P = _points(objects); cam = s.camera.evaluated_get(bpy.context.evaluated_depsgraph_get()); lo, hi = _window(s, cam.data)
        M = np.array(cam.matrix_world.normalized().inverted()); q = P @ M[:3, :3].T + M[:3, 3]; z = -q[:, 2]; bad = []
        if z.min() < cam.data.clip_start: bad.append("behind" if z.min() <= 0 else "near_clip")
        if z.max() > cam.data.clip_end: bad.append("far_clip")
        if z.min() > 0:
            uv = (q[:, :2] / z[:, None] - lo) / (hi - lo); box = np.concatenate([uv.min(0), uv.max(0)]); boxes.append(box)
            bad += [side for side, m in zip(SIDES, (box - b) * [1, 1, -1, -1]) if m < -1e-5]
        if bad: breaks[n] = bad
    r = dict(ok=not breaks, camera=s.camera.name, bounds=None, fill=None, breaks=breaks)
    if boxes: B = np.array(boxes); u = np.concatenate([B[:, :2].min(0), B[:, 2:].max(0)]); r.update(bounds=[round(float(v), 6) for v in u], fill=round(float(((u[2:] - u[:2]) / (b[2:] - b[:2])).max()), 6))
    if min_fill is not None and (r["fill"] is None or r["fill"] < min_fill - 1e-5): r.update(ok=False, too_small=True)
    return r

def selftest():
    import tempfile
    from bpy_extras.object_utils import world_to_camera_view as w2c
    import proofs_common as pc
    from mesh_check import box
    near = lambda a, b, e: np.abs(np.subtract(a, b)).max() < e
    # a 2 m cube, 85 mm lens, square picture, straight from the front: its front face must touch .1 and .9, at a distance worked out by hand
    s = k.clean(1000); o = k.mesh(s, "cube", *box((-1, -1, -1), (1, 1, 1))); S = (.1, .1, .9, .9); cam, r = fit(s, [o], (200, 200), 85, safe=S, focus=(0, -1, 0)); d = 1 / (.4 * 36 / 85)
    assert r["ok"] and near(r["bounds"], S, 1e-4) and abs(r["fill"] - 1) < 1e-4 and near(cam.location, (0, -1 - d, 0), 1e-4) and abs(cam.data.dof.focus_distance - d) < 1e-4, (r, cam.location, d)
    # must be flagged: .2 m to the right moves the front face by .08 of the picture; too far away is too small; near, far and behind the lens
    o.location.x = .2; r = check(s, [o], (200, 200), S); assert r["breaks"] == {1: ["right"]} and not r["ok"] and near(r["bounds"], (.18, .1, .98, .9), 1e-4), r
    o.location = (0, 5, 0); r = check(s, [o], (200, 200), S); assert r["ok"] and .5 < r["fill"] < .6 and not check(s, [o], (200, 200), S, min_fill=.9)["ok"], r
    cam.data.clip_end = 5; assert check(s, [o], (200, 200), S)["breaks"] == {1: ["far_clip"]}; cam.data.clip_end = 1000; cam.data.clip_start = 11; assert check(s, [o], (200, 200), S)["breaks"] == {1: ["near_clip"]}
    o.location = (0, -20, 0); r = check(s, [o], (200, 200), S); assert r["breaks"] == {1: ["behind"]} and r["bounds"] is None, r
    # a turned part in a millimetre scene, tall picture, shifted lens, oblong pixels, uneven box: against Blender's own projection and a real render
    s = k.clean(1); s.render.pixel_aspect_x = 1.15; o = k.mesh(s, "part", *box((-13, -4, -20), (13, 4, 20)), k.emission("glow")); o.rotation_euler = (.25, .1, .6); o.location = (40, 5, 12)
    S, W, H = (.07, .23, .63, .96), 180, 320; cam, r = fit(s, [o], (W, H), 80, 30, 20, S, f=None, shift=(.1, -.05)); bpy.context.view_layer.update(); q = np.array([w2c(s, cam, Vector(v))[:2] for v in k.as_lists(o)[0]])
    assert r["ok"] and abs(r["fill"] - 1) < 1e-4 and near(r["bounds"], [*q.min(0), *q.max(0)], 1e-4), (r, q)
    with tempfile.TemporaryDirectory() as t: pc.OUT = t; y, x = np.nonzero(pc.grey(s, "fit", W, H, 16) > .5)
    seen = (x.min(), H - 1 - y.max(), x.max() + 1, H - y.min()); assert near(seen, np.multiply(r["bounds"], (W, H, W, H)), 1.5), (seen, r)
    # a moving part: a fit on the first frame only must be flagged later, a fit on both must hold, and the scene stays on its frame
    s = k.clean(1000); o = k.mesh(s, "cube", *box((-1, -1, -1), (1, 1, 1))); o.keyframe_insert("location", frame=1); o.location.z = 3; o.keyframe_insert("location", frame=14); s.frame_set(5)
    fit(s, [o], (200, 200), f=None, frames=[1]); assert check(s, [o], (200, 200), frames=[1, 14])["breaks"] == {14: ["top"]}
    assert fit(s, [o], (200, 200), f=None, frames=[1, 14])[1]["ok"] and s.frame_current == 5
    for a in (dict(safe=(.9, .1, .1, .9), f=None), dict(focus=None)):
        try: fit(s, [o], (200, 200), **a)
        except ValueError: continue
        raise AssertionError("accepted %s" % a)
    print("camera_fit SELFTEST PASS")

if __name__ == "__main__": selftest() if "--selftest" in sys.argv else print(__doc__)
