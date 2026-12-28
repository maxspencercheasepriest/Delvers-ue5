"""Puts down what places_kit.py makes: by hand here, and from sets.tsv, which sets.py writes: the solid things that break up the open floors, and what hangs from the ceilings.
lantern_row.py calls lay() before anything is traced on to the map, so that litter and paper fit round it all."""
import math, os, random
SETS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sets.tsv")


def lay(P):
    import lowgate as LG, exchange as EX, terraces as TE, infirmary as IN, gardens as GA, docks as DO, gaol as GO, theatre as TH
    r = random.Random(61)
    def by(fn, L, *a, **kw): fn(*a, **kw); P.append(L.pop())   # through a district's own put(), in its own axes
    def put(m, *a, **kw): by(m.put, m.P, *a, **kw)
    def line(m, *a, **kw): by(m.tput, m.P, *a, **kw)
    # --- the railway: the wires and rods beside the rails, a shunting signal at each end, and what the gangs left
    for m, n, free in ((LG, LG.PIECES, (9, 13)), (EX, EX.N, ()), (TE, TE.N, ()), (IN, IN.N, ()), (GA, GA.N, ()), (DO, DO.N, ()), (GO, GO.N, ()), (TH, TH.N, ())):
        for k in range(1, n - 1):
            if k not in free: line(m, "Trace_Points", k, -3.0, 0, LG.BED + .02)
        for k in range(2, n - 1, 5): line(m, "Trace_Dummy", k, .1, 2.6, LG.BED + .05, 90 if k % 2 else -90)
        for k in range(3, n - 1, 6): line(m, "Trace_LineHut", k, 2.95, -2.6, LG.BED + .03, 0)
    for u in (12, 20, 28, 36, 44, 52, 60): put(LG, "Trace_Points", u, -11.2, LG.BED + .02); put(LG, "Trace_Points", u, 4.75, LG.BED + .02) if u > 30 else None
    for u, v, a in ((3.4, -8, 90), (68.4, -8, -90), (4.2, 8, 90), (63.0, 5.6, 90)): put(LG, "Trace_Dummy", u, v, LG.BED + .05, a)
    put(LG, "Trace_LineHut", 25.0, -8.0, LG.BED + .05, 80); put(LG, "Trace_LineHut", 55.4, -10.6, LG.BED + .03, 170)
    # --- the Theatre
    F = TH.FRONT; put(TH, "Set_PayBox", -9.3, F - 1.15); put(TH, "Set_PayBox", 9.3, F - 1.15); put(TH, "Trace_Letters", 5.6, F - 4.4)
    # --- the Gaol, the Docks
    put(GO, "Trace_Cells"); put(DO, "Trace_Moorings")
    # --- the Gardens: a name for everything, whether or not it is what is growing there now
    n = 0
    def plaque(x, y, z=0., a=0.):
        nonlocal n
        put(GA, f"Trace_Plaque_{n % 16}", x, y, z, a + r.uniform(-9, 9), 1.45); n += 1
    for i, (x, y) in enumerate(GA.BEDS): q = 1 if y < GA.MID else -1; [plaque(x + dx, y + q * .62, GA.UP + .46, 180 if q > 0 else 0) for dx in (-1.25, .55)]; put(GA, "Trace_DeadBed", x + r.uniform(-.3, .3), y - q * .1, GA.UP + .44, r.uniform(0, 360), .75)
    for i in range(6): t = 2 * math.pi * i / 6; plaque(3.25 * math.cos(t), GA.MID + 3.25 * math.sin(t), GA.UP + .48, math.degrees(t) + 90)
    for x, y in ((-9.6, 12.8), (-31, 17), (-36.6, 30), (10.4, 11.2), (-13.4, 34.8), (42, 30), (11.0, 37.2)): plaque(x + 1.3 * (1 if x < 0 else -1), y - 1.0, 0, 30 if x < 0 else -30)
    for x, y in ((24, 80), (-32, 74)): plaque(x - .8, y - 1.3, GA.UP)
    for i, (x, y, a) in enumerate(((-5.2, 47.9, 0), (6.4, 48.6, 0), (-28.6, 48.6, 0), (28.4, 48.7, 0), (-7.6, 53.0, 0), (7.6, 53.0, 0), (10.4, 76.2, 0), (14.6, 76.3, 0), (-4.4, 79.6, 0), (4.6, 79.6, 0), (-26.0, 52.9, 0), (-12.6, 52.9, 0))): put(GA, "Trace_DeadPots_" + "AB"[i % 2], x, y, GA.UP, r.uniform(0, 360))
    for x, y in ((-7.2, 21.4), (-34, 25), (-27, 19.4), (8.6, 30.6), (-15.6, 30.8), (40, 25), (-40, 31), (7.6, 15.6), (-6.6, 35.6), (38, 35.6)): put(GA, "Trace_DeadBed", x, y, 0, r.uniform(0, 360))
    for x, y in ((-16.4, GA.MID), (-11.4, GA.MID + .4), (12, GA.MID - .3), (22.6, GA.MID + .3), (5.6, GA.MID - 5.2), (-5.2, GA.MID + 5.4), (0, GA.MID - 7.4)): put(GA, "Trace_Shards", x, y, GA.F + .002, r.uniform(0, 360))
    for x, y in ((-18, 52.6), (17.6, 52.7), (2.0, 52.2), (27.4, 70.6)): put(GA, "Trace_Shards", x, y, GA.UP + .004, r.uniform(0, 360))
    # --- the Infirmary: curtains round every second bed in the wards, and a tray on the lockers of the others
    beds = [q for q in IN.P if q[0] == "Bed_Iron" and abs(q[3] - IN.BED - IN.F) < .01 and 0 < IN.local(q[1], q[2])[1] < 10]
    for i, (_, x, y, z, a, s) in enumerate(beds):
        if i % 2 == 0 and round(a - IN.HH) % 180 == 0: P.append(("Trace_Curtain_" + "AB"[i // 2 % 2], x, y, z + 2.12, a, 1))
    for i, q in enumerate([q for q in IN.P if q[0] in ("In_Locker", "In_Trolley")]):
        if q[0] == "In_Trolley": P.append(("Trace_Tray", q[1], q[2], q[3] + TROLLEY, q[4] + r.uniform(-20, 20), 1))
    # --- what sets.py found room for
    if os.path.exists(SETS):
        for l in open(SETS):
            if l[0] != "#" and l.strip(): n_, x, y, z, a = l.split("\t")[:5]; P.append((n_, float(x), float(y), float(z), float(a), 1))
TROLLEY = .86   # how high the top of In_Trolley is
