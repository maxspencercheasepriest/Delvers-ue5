"""Upscaling that looks after itself, the upscalers that may or may not be there, and fog.  python3 Scripts/test_ease.py"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import ease
import tuning as T

bad = 0


def ok(what, good, more=""):
    global bad
    bad += not good
    print(("ok    " if good else "WRONG ") + what + (": " + str(more) if more != "" else ""))


def play(s, rate, seconds=120., high=1080, e=None, name="a"):
    """rate: frames a second, for how much of each line is drawn."""
    e, t, said, seen = e or ease.Ease(), 0., [], [s.eased]
    while t < seconds:
        pc = s.commands(high)["r.ScreenPercentage"]
        dt = 1. / rate((pc or 100) / 100.)
        r = e.tick(dt, name, s, high, False)
        said += [r] if r else []
        seen += [s.eased] if s.eased != seen[-1] else []
        t += dt
    return e, said, seen


card = lambda full: lambda k: 1. / (.004 + (1. / full - .004) * k * k)  # a graphics card that gets `full` frames a second with every dot drawn
s = T.Settings()
_, said, seen = play(s, card(60))
ok("left alone when it runs well", seen == [1.] and not said)
s = T.Settings()
_, said, seen = play(s, card(36))
ok("a slow card gets fewer dots until it is quick enough", seen == [1., .77] and card(36)(.77) >= ease.SLOW and not said, seen)
s = T.Settings()
_, said, seen = play(s, card(12))
ok("never fewer than %d lines, and then it says so once" % ease.FEWEST, seen[-1] == .67 and said == ["slow"], seen)
s = T.Settings()
_, said, seen = play(s, lambda k: 35.)
ok("a busy processor isn't blamed on the picture", seen == [1., .77, 1.] and not said, seen)
s = T.Settings()
_, _, seen = play(s, card(15), high=2160)
ok("at 4K it goes on from where it starts", s.commands(2160)["r.ScreenPercentage"] == 50, seen)
s = T.Settings()
s.nudge("upscale", 1)
_, _, seen = play(s, card(12))
ok("and it does nothing if you chose for yourself", seen == [1.])
s = T.Settings()
s.nudge("limit", 1)
_, _, seen = play(s, lambda k: 30.)
ok("a limit of 30 is not running slowly", seen == [1.])
s = T.Settings()
e, _, _ = play(s, card(36))
s.nudge("Shadow", 1)
ok("changing a setting starts it afresh", s.eased == 1.)

s = T.Settings()
s.fit(lambda n: 0.)
s.nudge("filler", 1)
ok("upscalers that aren't here can't be chosen", s.picks["filler"] == 0 and not any("FSR" in k or "XeSS" in k or "DLSS" in k for k in s.commands(1080)))
s.fit(lambda n: 2. if "XeSS" in n or "FSR" in n else 0.)
s.nudge("filler", 1)
t = T.Settings(); t.nudge("quality", 4) if t.picks["quality"] != 4 else None
fine = lambda h: t.commands(h)["r.TSR.History.ScreenPercentage"]
ok("what it remembers of the last pictures is finer at 1440 lines and under, but not at 4K", (fine(1080), fine(1440), fine(2160)) == (200, 200, None), (fine(1080), fine(1440), fine(2160)))
t.nudge("AntiAliasing", 1); ok("nor with Smooth edges on Low", fine(1080) is None)
q = s.commands(2160)
ok("FSR at 4K, on its own Balanced", q["r.FidelityFX.FSR.Enabled"] == 1 and q["r.XeSS.Enabled"] == 0 and q["r.FidelityFX.FSR.QualityMode"] == 2 and "r.NGX.DLSS.Enable" not in q, q)
s.nudge("filler", 1)
s.nudge("filler", 1)
s.nudge("upscale", 2)
q = s.commands(1080)
ok("XeSS next, and DLSS is passed over", s.picks["filler"] == 2 and q["r.XeSS.Enabled"] == 1 and q["r.XeSS.Quality"] == 4 and q["r.FidelityFX.FSR.Enabled"] == 0 and q["r.ScreenPercentage"] == 67)
s.nudge("filler", -2)
ok("and back to Unreal's own", s.picks["filler"] == 0 and s.commands(1080)["r.XeSS.Enabled"] == 0)
s = T.Settings()
s.nudge("quality", 4)
s.nudge("Fog", 1)
q = s.commands(1080)
ok("fog goes its own way", q["r.VolumetricFog.GridPixelSize"] == 32 and q["sg.ShadowQuality"] == 3)
s.nudge("quality", -1)
ok("and follows the overall one again", s.commands(1080)["r.VolumetricFog.GridSizeZ"] == 64)
sys.exit(bool(bad))
