"""light_layers.py: change the balance of the lamps after the render, from a multilayer EXR with one light group per lamp family.

  python light_layers.py list shot.exr
  python light_layers.py share shot.exr parts.npy --part 3         which lamp makes how much of that part
  python light_layers.py mix shot.exr out.png "key=1.2,rim=0.5" [--ground 0.02]
  python light_layers.py --selftest
Reading EXR needs OpenEXR or OpenImageIO (Blender's own Python has OpenImageIO: blender -b --python-exit-code 1 -P light_layers.py -- list shot.exr).

Light adds up, so picture = sum of the groups; what no group holds stays as it is. Work on the linear values, before the view transform.
`mix` shows a plain sRGB preview for choosing gains; the final picture gets its view transform in Blender.
What it cannot do: a gain also multiplies the noise of its layer (it warns above 3), and it cannot move, resize or soften a lamp."""
import sys
import numpy as np

def groups(names):
    """channel names -> {'beauty' or group: {'R': name, ...}}"""
    out = {}
    for n in names:
        p = n.split(".")
        if len(p) >= 2 and p[-1] in "RGBA" and p[-2].startswith("Combined"): out.setdefault(p[-2][9:] or "beauty", {})[p[-1]] = n
    return out

def read(path):
    try:
        import OpenImageIO as oiio
        ch, i, sub = {}, oiio.ImageInput.open(path), 0
        if i is None: raise IOError(oiio.geterror())
        while i.seek_subimage(sub, 0):
            s = i.spec(); a = np.asarray(i.read_image(sub, 0, 0, s.nchannels, "float")).reshape(s.height, s.width, s.nchannels); sub += 1
            head = s.getattribute("name") or ""
            for k, n in enumerate(s.channelnames): ch[n if "Combined" in n else "%s.%s" % (head, n)] = a[..., k]
        i.close()
    except ImportError:
        import OpenEXR
        ch = {}
        with OpenEXR.File(path, separate_channels=True) as f:
            for p in f.parts:
                for n, c in p.channels.items(): ch[n if "Combined" in n else "%s.%s" % (p.header.get("name", ""), n)] = np.asarray(c.pixels, np.float32)
    g = groups(ch); L = {k: np.stack([ch[c[x]] for x in "RGB"], -1) for k, c in g.items() if all(x in c for x in "RGB")}
    if "beauty" not in L: raise ValueError("no Combined pass in " + path)
    return L, (ch[g["beauty"]["A"]] if "A" in g["beauty"] else None)

def mix(L, gains):
    unknown = set(gains) - set(L) | ({"beauty"} & set(gains))
    if unknown: raise KeyError("no such light group: %s (there are: %s)" % (sorted(unknown), sorted(set(L) - {"beauty"})))
    return np.clip(L["beauty"] + sum((g - 1.0) * L[k] for k, g in gains.items()), 0, None)

def share(L, mask):
    total = float(L["beauty"][mask].mean()); r = {k: float(v[mask].mean()) / total for k, v in L.items() if k != "beauty"} if total > 0 else {}
    r["not in a group"] = 1.0 - sum(r.values()); return dict(sorted(r.items(), key=lambda t: -t[1]))

def srgb(x): x = np.clip(x, 0, 1); return np.where(x < .0031308, x * 12.92, 1.055 * np.maximum(x, 1e-9) ** (1 / 2.4) - .055)

def selftest():
    assert list(groups(["ViewLayer.Combined.R", "ViewLayer.Combined_key.G", "View.Combined_rim_left.B", "ViewLayer.Depth.Z"])) == ["beauty", "key", "rim_left"]
    f = lambda v: np.full((2, 2, 3), v); L = dict(beauty=f(.5), key=f(.3), rim=f(.15))
    assert np.allclose(mix(L, {}), .5) and np.allclose(mix(L, {"key": 0}), .2) and np.allclose(mix(L, {"key": 2, "rim": 0}), .65)
    s = share(L, np.ones((2, 2), bool)); assert abs(s["key"] - .6) < 1e-9 and abs(s["not in a group"] - .1) < 1e-9 and list(s)[0] == "key"
    try: mix(L, {"kye": 2}); raise SystemExit("a misspelt group must stop the run")
    except KeyError: pass
    assert abs(float(srgb(.18)) - .4613) < 1e-3
    print("light_layers selftest PASS")

if __name__ == "__main__":
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else sys.argv[1:]
    if "--selftest" in a: selftest()
    elif len(a) < 2: print(__doc__)
    else:
        L, alpha = read(a[1])
        if a[0] == "list":
            for k, v in L.items(): print("%-16s mean %.4f  brightest 1 %% %.3f" % (k, v.mean(), np.percentile(v, 99)))
        elif a[0] == "share":
            for k, v in share(L, np.load(a[2]) == int(a[a.index("--part") + 1])).items(): print("%-16s %5.1f %%" % (k, 100 * v))
        elif a[0] == "mix":
            from PIL import Image
            g = {k: float(v) for k, v in (t.split("=") for t in a[3].split(",") if t)}; im = mix(L, g)
            for k, v in g.items():
                if v > 3: print("warning: %s x %g also multiplies its noise; check at 100 %%" % (k, v))
            if "--ground" in a and alpha is not None: im = im + float(a[a.index("--ground") + 1]) * (1 - np.clip(alpha, 0, 1))[..., None]
            Image.fromarray((srgb(im) * 255 + .5).astype(np.uint8)).save(a[2]); print(a[2])
        else: sys.exit(__doc__)
