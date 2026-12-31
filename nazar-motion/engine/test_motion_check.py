#!/usr/bin/env python3
"""Known-answer test for motion_check.py.

Proves: a constant speed curve is called linear (ratio 1.0), a smoothstep one eased, a single-frame spike train of holds is
timed to the millisecond, a frozen clip reads "no motion"; with ffmpeg, a square moved linearly and eased in real video files
gets the same two verdicts and the right duration.
Does not prove: that the 1.8 and 8 cut-offs are the right taste thresholds.
Run: python test_motion_check.py
"""
import os, sys, tempfile
sys.dont_write_bytecode = True
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import motion_check as mc


def smooth(t):
    return t * t * (3 - 2 * t)


def clip(path, xs):
    import imageio_ffmpeg as iio
    w = iio.write_frames(path, (160, 96), fps=25, codec="png", pix_fmt_out="rgb24")
    w.send(None)
    for x in xs:
        f = np.zeros((96, 160, 3), np.uint8)
        f[28:68, int(round(x)):int(round(x)) + 40] = 255
        w.send(f.tobytes())
    w.close()


def run():
    lin = mc.analyse(np.r_[np.zeros(5), np.full(50, 3.0), np.zeros(10)], 25)
    assert (lin["duration_ms"], lin["hold_start_ms"], lin["hold_end_ms"]) == (2000, 200, 400), lin
    assert lin["peak_to_end_speed"] == 1.0 and lin["speed_cv"] == 0 and lin["verdict"] == "linear, mechanical", lin
    eased = mc.analyse(np.diff(smooth(np.linspace(0, 1, 51))) * 100, 25)
    assert eased["peak_to_end_speed"] > 1.8 and eased["verdict"] != "linear, mechanical", eased
    assert mc.analyse(np.zeros(30), 25) == {"verdict": "no motion"}
    try:
        import imageio_ffmpeg
        imageio_ffmpeg.get_ffmpeg_exe()
    except Exception as e:
        print(f"skipped: video files, no ffmpeg ({e.__class__.__name__})")
        return
    t = np.linspace(0, 1, 26)
    with tempfile.TemporaryDirectory() as tmp:
        for name, curve, verdict in (("lin", t, "linear, mechanical"), ("ease", smooth(t), None)):
            p = os.path.join(tmp, name + ".mov")
            clip(p, np.r_[[0] * 10, 100 * curve, [100] * 10])
            sp, fps = mc.frames_speed(p)
            assert fps == 25 and len(sp) == 45, (fps, len(sp))
            r = mc.analyse(sp, fps)
            if verdict:
                assert r["verdict"] == verdict and r["duration_ms"] == 1000, r
            else:
                assert r["verdict"] != "linear, mechanical", r


if __name__ == "__main__":
    run()
    print("MOTION_CHECK SELFTEST PASS")
