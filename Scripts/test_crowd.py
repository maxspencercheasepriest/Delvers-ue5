"""Who casts a shadow in the square.  python3 Scripts/test_crowd.py"""
import os, sys, types
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import crowd
n = [0, 0]
def ok(name, good): n[0] += 1; n[1] += not good; print(("ok    " if good else "FAIL  ") + name)
class Body:
    def __init__(s): s.said = []
    def set_cast_shadow(s, on): s.said.append(on)
def person(x): return types.SimpleNamespace(skeletal_mesh_component=Body(), get_actor_location=lambda: types.SimpleNamespace(x=x * 100., y=0., z=0.))
near, far, post = person(3.), person(30.), types.SimpleNamespace(get_actor_location=None)
U = types.SimpleNamespace(GameplayStatics=types.SimpleNamespace(get_all_actors_with_tag=lambda w, t: {"People": [near, post], "Keepers": [far]}.get(t, [])))
c = crowd.Crowd(None, U); a, b = near.skeletal_mesh_component, far.skeletal_mesh_component
c.tick(.03, (0., 0., 0.)); ok("somebody near keeps their shadow", a.said == []); ok("somebody far off loses it", b.said == [False])
for _ in range(50): c.tick(.03, (0., 0., 0.))
ok("and is told only once", b.said == [False])
for _ in range(50): c.tick(.03, (18., 0., 0.))
ok("in between, nothing changes", a.said == [False] and b.said == [False])
for x in (20., 18.5, 20., 18.5):
    for _ in range(10): c.tick(.03, (x, 0., 0.))
ok("walking to and fro doesn't make it flicker", b.said == [False, True]); on = True; seen = []
for x in (20., 33., 35., 37., 35., 33., 31., 35.): on = crowd.casts(on, x, *crowd.HUNTER); seen.append(on)
ok("one of the Hollowed keeps its shadow to 36 m and gets it back at 32", seen == [True, True, True, False, False, False, True, True])
print(n[0], "checks,", n[1], "failed"); sys.exit(n[1] > 0)
