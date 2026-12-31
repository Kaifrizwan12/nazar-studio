"""render_numbers.py: the arithmetic of a product render, before anything is rendered. Plain Python.

  python render_numbers.py circle --radius 30 --px-per-mm 40          segments so a round edge shows no corners
  python render_numbers.py lens --focal 100 --f 11 --distance 400 [--unit-mm 1]   sharp zone, and the f-stop to type into Blender
  python render_numbers.py slab --thickness 2 --index 1.52 --angle 35 --px-per-mm 40   how far a clear flat cover shifts what is under it
  python render_numbers.py edge --thickness 0.4                       largest edge radius for a thin part
  python render_numbers.py macro --focal 100 --f 11 --distance 400 [--unit-mm 1]  the focal length and f-stop that make Blender blur like the real close-up lens
  python render_numbers.py time --seconds 40,130 --at 32,128 --samples 512 [--test-px 600x480 --px 3000x2400]   from two test renders
  python render_numbers.py --selftest

What it cannot do: `lens` is the thin-lens model (no diffraction, and a real macro lens may shorten its focal length when it focuses close); `slab` is one flat, parallel cover, not a dome or a
lens; `time` is an upper bound with
adaptive sampling on, and memory swapping is not in it. Scaled over pixels, the fixed part (loading) is counted too high."""
import math, sys

def circle_segments(radius, px_per_mm, tolerance_px=0.25):
    """The gap between a circle and its polygon (sagitta) is r(1 - cos(pi/n)); keep it under tolerance_px."""
    s = tolerance_px / px_per_mm / radius
    return 3 if s >= 0.5 else math.ceil(math.pi / math.acos(1 - s))

def lens(focal, f, distance, coc=0.03):
    """near limit, far limit, depth in mm for a lens focused at `distance` mm; coc = circle of confusion on the sensor in mm"""
    h = focal * focal / (f * coc) + focal
    near = distance * (h - focal) / (h + distance - 2 * focal)
    far = math.inf if distance >= h else distance * (h - focal) / (h - distance)
    return near, far, far - near

def blender_fstop(f, unit_mm=1000.0):
    """Cycles takes the aperture as focal length (mm) x 0.001 / (2 f) in SCENE UNITS. True only when 1 unit = 1 m (unit_mm = 1000).
    In a scene with 1 unit = 1 mm the opening is 1000 times too small, everything is sharp, and the f-stop must be f x 0.001."""
    return f * unit_mm / 1000.0

def macro(focal, f, distance):
    """A real lens moves away from the sensor to focus close; Blender's does not. So Blender shows less blur and a wider view than the photo:
    by 1 - focal / distance (measured in proofs.py: at 400 mm with a 100 mm lens a quarter of the blur is missing).
    Type in the image distance and the effective f-number instead, and size and blur both match."""
    if distance <= focal: raise ValueError("nothing is sharp nearer than the focal length")
    k = distance / (distance - focal); return focal * k, f * k

def slab_shift(thickness, index, angle_deg):
    """Sideways shift, measured along the cover, of a point seen through a flat clear cover at `angle_deg` off its normal (Snell)."""
    a = math.radians(angle_deg); b = math.asin(math.sin(a) / index)
    return thickness * (math.tan(a) - math.tan(b))

def edge_radius_max(thickness): return thickness / 2.0

def time_estimate(seconds, at, samples, test_px=(1, 1), px=(1, 1)):
    """fixed part + rate x samples, from two tests. One test times the samples counts the loading again and again: it was 5 and 12 times too high on two pictures."""
    (t1, t2), (n1, n2) = seconds, at
    if n1 == n2 or (t2 - t1) / (n2 - n1) <= 0: raise ValueError("two different sample counts, and the larger one must take longer: raise both")
    rate = (t2 - t1) / (n2 - n1); return (max(0, t1 - rate * n1) + rate * samples) * (px[0] * px[1]) / (test_px[0] * test_px[1])

def selftest():
    n = circle_segments(30, 40); gap = lambda k: 30 * (1 - math.cos(math.pi / k)) * 40
    assert gap(n) <= 0.25 < gap(n - 1), n
    near, far, _ = lens(50, 8, 2000, 0.03)                          # hyperfocal 10466.7 mm
    assert abs(near - 1684.64) < .01 and abs(far - 2460.63) < .01, (near, far)   # H - f = 10416.67; 2000 x 10416.67 / 12366.67 and / 8466.67
    assert lens(50, 8, 20000)[1] == math.inf
    assert blender_fstop(8) == 8 and abs(blender_fstop(8, 1) - 0.008) < 1e-12
    assert slab_shift(2, 1.5, 0) == 0 and abs(slab_shift(10, 1.5, 45) - 4.655) < 0.01   # sin b = .4714, tan b = .5345
    assert abs(slab_shift(5, 1.0, 60)) < 1e-9                       # a cover made of air shifts nothing
    assert time_estimate((40, 130), (10, 100), 1000) == 1030          # 30 s loading, 1 s a sample; "40 s x 100" would say 4000
    assert time_estimate((40, 130), (10, 100), 1000, (100, 100), (200, 200)) == 4120
    F, N = macro(100, 4, 400); assert abs(F - 133.3333) < 1e-3 and abs(N - 5.33333) < 1e-4
    c = lambda F, N, d, b: F / N * (b - d) / b * F / d                  # Blender's blur disc: opening x (b - d) / b x F / d
    assert abs(c(F, N, 400, 500) - 100 ** 2 / 4 * 100 / (500 * 300)) < 1e-9   # the textbook disc f^2 (b - d) / (N b (d - f))
    print("render_numbers selftest PASS")

def main(a):
    g = lambda k, d=None: float(a[a.index("--" + k) + 1]) if "--" + k in a else d
    size = lambda k: tuple(int(v) for v in a[a.index("--" + k) + 1].split("x"))
    if a[0] == "circle": print(circle_segments(g("radius"), g("px-per-mm"), g("tolerance", 0.25)), "segments")
    elif a[0] == "lens":
        n, f, d = lens(g("focal"), g("f"), g("distance"), g("coc", 0.03)); u = g("unit-mm", 1000)
        print("sharp from %.2f to %.2f mm, depth %.2f mm; Blender f-stop %.5g (1 unit = %g mm)" % (n, f, d, blender_fstop(g("f"), u), u))
    elif a[0] == "macro":
        F, N = macro(g("focal"), g("f"), g("distance")); print("focal length %.2f mm, f-stop %.5g" % (F, blender_fstop(N, g("unit-mm", 1000))))
    elif a[0] == "slab":
        s = slab_shift(g("thickness"), g("index", 1.5), g("angle")); print("%.3f mm = %.1f px" % (s, s * g("px-per-mm", 1)))
    elif a[0] == "edge": print("radius at most %.3g mm" % edge_radius_max(g("thickness")))
    elif a[0] == "time":
        two = lambda k: tuple(float(v) for v in a[a.index("--" + k) + 1].split(","))
        t = time_estimate(two("seconds"), two("at"), g("samples"), *((size("test-px"), size("px")) if "--px" in a else ())); print("about %.0f s = %.1f h" % (t, t / 3600))
    else: sys.exit(__doc__)

if __name__ == "__main__":
    selftest() if "--selftest" in sys.argv else main(sys.argv[1:]) if len(sys.argv) > 1 else print(__doc__)
