"""Where the ways out of the south stand (exits_kit.py): name, x, y, how high above the railway, which way they face. Where you stand in each is in Content/Data/exits.tsv."""
import math
BED = -8.; WARM, FIRE, COLD = (1, .47, .17), (1, .38, .11), (.42, .58, .72)
P, L = [], []
WHERE = {"Out_Room": (533.2, -320.5, 0., -115.), "Out_Hoist": (540., -471., 0., -90.), "Out_Trap": (378.4, -483.8, 0., 54.34), "Out_Stack": (396., -255., 0., 90.)}
def at(n, x, y): X, Y, z, t = WHERE[n]; t = math.radians(t); return X + x * math.cos(t) - y * math.sin(t), Y + x * math.sin(t) + y * math.cos(t)
def put(n, m, x, y, z=0., yaw=0., s=1): P.append((m, *at(n, x, y), BED + WHERE[n][2] + z, WHERE[n][3] + yaw, s))
def light(n, x, y, z, c, w, r=.1, kind="Lamp"): L.append((*at(n, x, y), BED + WHERE[n][2] + z, c, w, r, kind))
for n in WHERE: put(n, n, 0, 0)
put("Out_Room", "IchorLamp_Post", -4.6, -3.6); light("Out_Room", -4.6, -3.6, 3.3, WARM, 260); light("Out_Room", 0, -2.6, 3.0, WARM, 150, .2, "Inside"); put("Out_Room", "Bench", 4.9, -2.2, 0, 90)
put("Out_Hoist", "IchorLamp_Post", 2.7, -3.0); light("Out_Hoist", 2.7, -3.0, 3.3, WARM, 260); put("Out_Hoist", "Rubble", 3.6, 2.2, 0, 30, .8); put("Out_Hoist", "Crate", -2.9, -1.9, 0, 12)
light("Out_Trap", 0, -.4, 5.2, WARM, 200, .2, "Inside")
SHAFT = {"Out_Hoist": ("Out_Shaft_Hoist", 24.6, 2.05), "Out_Trap": ("Out_Shaft_Trap", 30.6, 2.05), "Out_Room": ("Out_Shaft_Room", 37.6, 2.25), "Lift": ("Out_Shaft_Lift", 41.7, 1.6)}   # over each lift: the piece, how high it starts, how far out its lamps hang
WHERE["Lift"] = (-82., -8., 0., 90.)
for n, (m, z0, out) in SHAFT.items():
    put(n, m, 0, 0)
    for i in range(4): a = math.radians(-50 + 180 * i); x, y = out * math.cos(a), out * math.sin(a); put(n, "Mine_Lamp", x, y, z0 + 4.4 + i * 7); light(n, x * .94, y * .94, z0 + 4.0 + i * 7, WARM if i < 3 else FIRE, (120, 90, 60, 40)[i], .08, "Inside")
light("Out_Stack", 0, 1.7, 3.2, WARM, 70, .1, "Inside"); put("Out_Stack", "IchorLamp_Wall", 1.45, 0, 2.3, 0); light("Out_Stack", 1.45, -.8, 2.35, WARM, 190); put("Out_Stack", "Ga_Barrow", -2.6, -1.6, 0, 30)
HOW = {"Out_Room": ("room", 0, 0, 3.2), "Out_Hoist": ("hoist", 0, 0, 3.), "Out_Trap": ("trap", 0, 0, 2.8), "Out_Stack": ("tunnel", 0, 1.6, 1.3)}
PLACES = {f"way out: {how}, {n[4:].lower()}": (*at(n, x, y), BED + WHERE[n][2]) for n, (how, x, y, _) in HOW.items()}
def cam(n, a, b, lens): return ((*at(n, *a[:2]), BED + WHERE[n][2] + a[2]), (*at(n, *b[:2]), BED + WHERE[n][2] + b[2]), lens)
CAMS = {"o_room": cam("Out_Room", (-6., -13., 1.7), (0, 0, 9.), 13), "o_hoist": cam("Out_Hoist", (4.2, -8.6, 1.7), (-.4, 0, 4.4), 16), "o_trap": cam("Out_Trap", (-2.6, -6., 1.7), (.2, 0, 2.6), 15), "o_stack": cam("Out_Stack", (-4., -8.6, 1.7), (.2, 1, 4.2), 16)}
if __name__ == "__main__":  # the lines for Content/Data/exits.tsv
    for n, (how, x, y, near) in HOW.items(): print(how, *("%.2f" % c for c in at(n, x, y)), "%g" % (BED + WHERE[n][2]), near, *(["%g" % WHERE[n][3]] if n in SHAFT else []))
