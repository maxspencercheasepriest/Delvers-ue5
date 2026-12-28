"""The Baker's bones as Unreal has them, each made some way of its own, for the tests of your own body."""
import math, random, os, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "Content", "Python"))
import stride as ST
P = {"pelvis": (0, 0, 89.5), "spine": (0, -.2, 101.5), "spine1": (0, -.9, 116.8), "spine2": (0, -2, 132.1), "neck": (0, -1.2, 152.1), "head": (0, .8, 158.7)}   # the Baker's, as Unreal has them
for s, q in ((1, "_l"), (-1, "_r")): P.update({k + q: (s * x, y, z) for k, (x, y, z) in dict(clavicle=(7.3, -2.4, 145.9), upperarm=(21, -2.5, 142.8), forearm=(41.6, -1.9, 123), hand=(58.8, 8.1, 104.6), thigh=(8.8, 0, 89.5), calf=(10.9, 1.6, 49.7), foot=(11.7, -1.5, 10.2), toe0=(15.1, 11.9, .2)).items()})
r = random.Random(4); spin = lambda: ST.unit4(r) if hasattr(ST, "unit4") else (lambda q: tuple(c / math.sqrt(sum(c * c for c in q)) for c in q))([r.gauss(0, 1) for _ in range(4)])
REST = {k: (tuple(map(float, v)), spin()) for k, v in P.items()}                                              # whichever way each bone was made, it has to come out the same
