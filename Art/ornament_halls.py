"""Trimmings made for one building each: the Theatre, the Infirmary, the Gaol, the Docks, the Terraces and the ends of the Exchange's shops.
Every piece here shares the origin of the building it is fixed to (HOSTS says which), so it is laid exactly where that building is laid. Reached through ornament_kit.py."""
import math
from math import sin, cos, pi

HOSTS = {"Th_Front": ("Or_Theatre", "Roof_Theatre"), "In_Upper": ("Or_Infirmary", "Roof_Infirmary"), "Go_Gate": ("Or_GaolGate", "Or_GaolWall"), "Go_Block": ("Or_GaolBlock",),
         "Do_Store": ("Or_Warehouse", "Roof_Gable_Stepped"), "Warehouse": ("Or_Warehouse", "Roof_Gable_Stepped"), "Warehouse_Shut": ("Or_Warehouse", "Roof_Gable_Stepped"), "Do_Customs": ("Or_Customs", "Roof_Customs"), "Ex_End": ("Or_ShopEnd",),
         "Te_House_Through": ("Or_Terrace",), "Te_House_ThroughB": ("Or_Terrace",), "Te_House_OpenB": ("Or_Terrace",), "Te_House_ShutB": ("Or_Terrace",), "Te_House_Open": ("Or_Terrace_Jetty",), "Te_House_Shut": ("Or_Terrace_Jetty",), "Te_House_Lit": ("Or_Terrace_Jetty",),
         "Te_House_Tall": ("Or_Terrace_TallJetty",), "Te_House_TallLit": ("Or_Terrace_Tall",)}
def lay(P):
    """What goes on the buildings of a layout: the same place, turn and size as the building."""
    return [(t, *q[1:]) for q in P for t in HOSTS.get(q[0], ())]


def add(k):
    piece, V, b = k.piece, k.V, k.built; cut, run, ogee, console, rosette, swag, mask, urn, baluster, capital, sill, surround, pots, scroll = (b["or_" + n] for n in "cut run ogee console rosette swag mask urn baluster capital sill surround pots scroll".split())
    def at(p, x, y, z, fn, turn=0.): k.turned(p, fn, turn, (x, y, z))
    def balustrade(p, x0, x1, y, z, posts=(), h=.62):
        """Balusters between a plinth and a rail along X, with posts where asked."""
        for lo, hi, w in ((0, .12, .30), (h, h + .13, .34)): p.box(((x0 + x1) / 2, y, z + (lo + hi) / 2), (x1 - x0, w, hi - lo), "Stone", bev=.025, shade=1)
        for x in posts: p.box((x, y, z + h / 2 + .08), (.34, .38, h + .16), "Stone", bev=.02, shade=1); p.box((x, y, z + h + .19), (.44, .48, .08), "Stone", bev=.02, shade=1.05)
        n = round((x1 - x0) / .36); [baluster(p, x0 + (i + .5) * (x1 - x0) / n, y, z + .12, h - .12) for i in range(n) if all(abs(x0 + (i + .5) * (x1 - x0) / n - x) > .24 for x in posts)]
    def cresting(p, x0, x1, y, z, h=.42, along="x"):
        """Cast iron leaves along an edge."""
        n = max(1, round((x1 - x0) / .5)); w = (x1 - x0) / n; f = (lambda u, e: (u, y, z + e)) if along == "x" else (lambda u, e: (y, u, z + e)); p.tube([f(x0, .04), f(x1, .04)], .022, "Iron", 5); p.tube([f(x0, .20), f(x1, .20)], .012, "Iron", 5)
        for i in range(n + 1): u = x0 + i * w; p.tube([f(u, 0), f(u, h * .75), f(u, h)], [.018, .015, .003], "Iron", 5); p.lathe(f(u, h * .62), [(0, 0), (.035, .03), (0, .07)], "Iron", 6)
        for i in range(n):
            for q in (-1, 1): p.tube([f(x0 + (i + .5) * w + q * w * .5 * cos(t * pi / 10), .20 + h * .42 * sin(t * pi / 10)) for t in range(6)], .011, "Iron", 5)
    def pier(p, x, y, z0, z1, w=.5, d=.2, mat="Stone", foot=True):
        """A flat pillar with a foot and a carved head, against a wall at y."""
        p.box((x, y - d / 2, (z0 + z1) / 2), (w, d, z1 - z0), mat, bev=.02, shade=1); [p.box((x + e * w * .26, y - d - .008, (z0 + z1) / 2), (w * .12, .03, z1 - z0 - 1.3), mat, bev=.008, shade=.75) for e in (-1, 0, 1)]
        if foot: p.box((x, y - d / 2 - .03, z0 + .16), (w + .16, d + .10, .32), "Stone", bev=.025); p.box((x, y - d / 2 - .02, z0 + .38), (w + .08, d + .06, .10), "Stone", bev=.03)
        capital(p, x, y - d + .02, z1 - .52, w)
    def quoins(p, x, y, z0, z1, big=.9, small=.6, side=0): n = max(1, round((z1 - z0) / .42)); h = (z1 - z0) / n; [p.box((x - side * w / 2, y - .03, z0 + (i + .5) * h), (w, .12, h - .03), "Stone", bev=.03, shade=1) for i in range(n) for w in ((big if i % 2 else small),)]
    def hood(p, x, y, half, z, kind=0, d=.30):
        """Over a window whose head is at z: a flat, pointed or rounded hood on two brackets. .3 to .75 high."""
        at(p, x, y, 0, lambda: run(p, -half - .28, half + .28, ogee(.02, z + .28, d, .16))); [console(p, x + q * (half + .10), y + .02, z + .28, .14, d * .75, .34) for q in (-1, 1)]; p.box((x, y - .03, z + .14), (2 * half + .1, .10, .26), "Stone", bev=.015, shade=1)
        if kind == 1: at(p, x, y, 0, lambda: cut(p, [(-half - .2, z + .44), (half + .2, z + .44), (0, z + .82)], -.14, .02)); [p.beam((x + q * (half + .30), y - d * .5, z + .45), (x, y - d * .5, z + .87), d, "Stone", .09, bev=.02, shade=1.05) for q in (-1, 1)]; rosette(p, x, y - .14, z + .58, .09)
        if kind == 2: arc = [((half + .24) * cos(t * pi / 10), z + .44 + .42 * sin(t * pi / 10)) for t in range(11)]; at(p, x, y, 0, lambda: cut(p, arc, -.14, .02)); [p.beam((x + a[0], y - d * .5, a[1]), (x + c[0], y - d * .5, c[1]), d, "Stone", .09, bev=.015, shade=1.05) for a, c in zip(arc, arc[1:])]; mask(p, x, y - .12, z + .62, .55)
    def under(p, x, y, half, z): at(p, x, y, 0, lambda: sill(p, 0, 2 * half + .5, z))
    def corbels(p, x0, x1, y, z, step=.55, out=.30, h=.45):
        """A row of brackets with their tops at z, against a wall at y."""
        n = max(1, round((x1 - x0) / step)); [console(p, x0 + (i + .5) * (x1 - x0) / n, y + .02, z, .16, out, h) for i in range(n)]

    # ---------------------------------------------------------------- the Palace of Varieties: its wall is at y = 14, 24.4 m wide, with the string courses at 4, 7.6 and 11.1
    @piece
    def Or_Theatre(p):
        """Pillars with carved heads between the windows, faces over them, garlands under the cornice and iron leaves round the canopy. Keeps off the name and its lamps."""
        F = 14.; up = (-9, -5.4, -1.8, 1.8, 5.4, 9)
        for i, x in enumerate(up):
            at(p, x, F, 0, lambda: surround(p, 0, .7, 4.9, 7.42)); under(p, x, F, .7, 4.9); [console(p, x + q * .80, F, 7.45, .15, .26, .42) for q in (-1, 1)]; mask(p, x, F - .30, 7.62, 1.15)
            n = 5; [baluster(p, x - .56 + j * 1.12 / (n - 1), F - .06, 4.18, .42) for j in range(n)]
        for x in (-10.8, -7.2, -3.6, 0, 3.6, 7.2, 10.8): capital(p, x, F - .17, 6.94, .52); p.box((x, F - .12, 4.32), (.66, .30, .30), "Stone", bev=.03); [p.box((x + e * .13, F - .18, 5.75), (.05, .03, 2.0), "Ashlar", bev=.01, shade=.7) for e in (-1, 0, 1)]
        for q in (-1, 1):
            quoins(p, q * 12.2, F, .2, 3.8, side=q); quoins(p, q * 12.2, F, 4.2, 7.4, side=q); quoins(p, q * 12.2, F, 7.8, 10.9, side=q)
            at(p, q * 9, F, 0, lambda: surround(p, 0, .6, 1.2, 2.7)); under(p, q * 9, F, .6, 1.2); hood(p, q * 9, F, .6, 2.7, 1)
            for i in range(20): t = 2 * pi * i / 20; p.box((q * 10.1 + .78 * cos(t), F - .05, 9.25 + .78 * sin(t)), (.245, .18, .17), "Stone", (0, 90 - math.degrees(t), 0), .02, shade=1.05)   # a blind round window at each end, with a face in it
            p.tube([(q * 10.1, F + .02, 9.25), (q * 10.1, F - .02, 9.25)], .72, "Panel", 24, .5); mask(p, q * 10.1, F - .04, 9.22, 2.3); swag(p, q * 10.1, F - .06, 10.42, 1.7, .22)
        corbels(p, -12.0, 12.0, F, 10.95, .60, .30, .48); xs = [-7.2 + 2.4 * i for i in range(7)]
        for i, x in enumerate(xs): swag(p, x, F - .03, 10.22, 1.9, .42); rosette(p, x + 1.2, F, 10.02, .17) if i < 6 else None
        for x in (-5.2, -1.7, 1.7, 5.2):
            y = F - 1.9; p.lathe((x, y, 3.02), [(.27, 0), (.31, .03), (.27, .06), (.29, .12), (.36, .34), (.40, .44)], "Stone", 16, 1.05); [p.box((x + .33 * cos(a), y + .33 * sin(a), 3.24), (.07, .14, .26), "Stone", (0, 14, math.degrees(a)), .02, shade=1.1) for a in (i * pi / 4 for i in range(8))]
            for z in (.55, .72, 1.25): p.lathe((x, y, z), [(.29, 0), (.33, .03), (.29, .06)], "Gilt", 16, .9)
        cresting(p, -6.2, 6.2, F - 2.26, 3.83); [cresting(p, F - 2.26, F - .3, q * 6.18, 3.83, along="y") for q in (-1, 1)]
    @piece
    def Roof_Theatre(p):
        """What stands against the sky: a balustrade with vases to each side of the arched gable, two great masks on the gable, and a lyre on top."""
        F = 14.; T = 11.25
        for q in (-1, 1):
            x0, x1 = sorted((q * 5.9, q * 12.15)); posts = (q * 6.05, q * 9.0, q * 12.0); balustrade(p, x0, x1, F - .02, T, posts); [urn(p, x, F - .02, T + .85, 1.5) for x in posts[1:]]
            p.box((q * 5.35, F - .02, T + .75), (.95, .55, 1.5), "Stone", bev=.03, shade=1); p.box((q * 5.35, F - .02, T + 1.55), (1.12, .72, .14), "Stone", bev=.03, shade=1.05); rosette(p, q * 5.35, F - .29, T + .85, .26); urn(p, q * 5.35, F - .02, T + 1.6, 1.9)
            mask(p, q * 1.35, F - .04, T + 1.12, 3.0, "Gilt");
            p.tube([(q * (.5 + .22 * i), F - .08, T + .30 + .10 * sin(i * 1.4)) for i in range(17)], .035, "Gilt", 6)   # a ribbon under the masks
            p.box((q * 1.35, F - .24, T + .74), (.62, .05, .10), "Dark", (0, 0, 0), .03); p.beam((q * 1.35 - .28, F - .25, T + .74 - q * -.0), (q * 1.35 - .40, F - .25, T + .74 + q * .16), .06, "Dark"); p.beam((q * 1.35 + .28, F - .25, T + .74), (q * 1.35 + .40, F - .25, T + .74 + q * .16), .06, "Dark")   # one laughs, the other does not
        swag(p, 0, F - .03, T + 2.18, 1.7, .32, "Gilt"); z = T + 2.72
        p.box((0, F, z + .14), (1.0, .6, .36), "Stone", bev=.04, shade=1.05); p.box((0, F, z + .42), (.62, .42, .22), "Stone", bev=.04)
        for q in (-1, 1): p.tube([(q * x, F, z + .5 + h) for x, h in ((.10, .05), (.34, .14), (.46, .38), (.40, .66), (.28, .92), (.30, 1.14), (.44, 1.26))], [.075, .08, .075, .06, .05, .05, .02], "Gilt", 8)
        p.beam((-.36, F, z + 1.50), (.36, F, z + 1.50), .07, "Gilt", bev=.015); [p.tube([(x, F, z + .62), (x, F, z + 1.50)], .012, "Gilt", 5) for x in (-.15, -.05, .05, .15)]

    # ---------------------------------------------------------------- the Infirmary: its front is at y = -.2, the middle at -.8; windows every 4 m from 8.4
    @piece
    def Or_Infirmary(p):
        """Buttresses between the windows, hoods over them, and brackets under the eaves."""
        for q in (-1, 1):
            for x in (10.4, 18.4, 26.4):
                for z0, z1, d in ((0, 3.2, .62), (3.2, 6.6, .46), (6.6, 9.1, .30)): p.box((q * x, -.2 - d / 2, (z0 + z1) / 2), (.62, d, z1 - z0), "Brick", bev=.015, shade=.85); p.box((q * x, -.2 - d / 2, z1 + .02), (.76, d + .10, .16), "Stone", (-12, 0, 0), .03, shade=1)
                p.box((q * x, -.56, .3), (.84, .86, .6), "Stone", bev=.04, shade=.9)
            for i in range(6):
                x = q * (8.4 + 4 * i); at(p, x, -.2, 0, lambda: surround(p, 0, .66, 1.42, 4.06)); at(p, x, -.2, 0, lambda: surround(p, 0, .61, 6.12, 8.56))
                hood(p, x, -.32, .60, 8.62, 0, .26); p.box((x, -.24, 5.42), (1.3, .10, .52), "Stone", bev=.02, shade=.95); rosette(p, x, -.29, 5.42, .19)
            corbels(p, *sorted((q * 6.3, q * 31)), -.2, 9.52, .62, .24, .30); quoins(p, q * 31.2, -.2, 1.1, 9.3, side=q)
        for x in (-3.6, 0, 3.6): at(p, x, -.8, 0, lambda: surround(p, 0, .7, 6.4, 8.9))
        for x in (-3.8, 3.8): at(p, x, -.8, 0, lambda: surround(p, 0, .5, 11., 12.6)); hood(p, x, -.92, .5, 12.72, 1, .26)
        corbels(p, -5.6, 5.6, -.8, 14.36, .56, .32, .5); [p.box((0, -.86, z), (11, .16, .16), "Stone", bev=.03, shade=1) for z in (10.75, 13.62)]
        balustrade(p, -3.05, 3.05, -2.62, 4.05, (-2.9, 0, 2.9)); [urn(p, x, -2.62, 4.88, 1.1) for x in (-2.9, 2.9)]; mask(p, 0, -2.90, 3.74, 1.5)
        for x in (-2.6, 2.6): p.lathe((x, -2.6, 3.0), [(.24, 0), (.29, .03), (.25, .07), (.27, .14), (.34, .34), (.37, .42)], "Stone", 16, 1.05)
    @piece
    def Roof_Infirmary(p):
        """Gablets along the eaves, iron along the ridges, more chimneys, and a finial on the clock's gable."""
        T = 9.85; r = p.rnd
        for q in (-1, 1):
            for x in (10.4, 18.4, 26.4):
                x *= q; w = 1.15; h = 1.25; y0 = -.52; back = 4.4   # a window under a small roof of its own, running back into the slates
                at(p, x, 0, 0, lambda: cut(p, [(-w, T), (w, T), (w, T + h), (0, T + h + 1.2), (-w, T + h)], y0, y0 + .3, "Brick", .85)); [p.beam((x + e * (w + .2), y0 + .06, T + h - .12), (x, y0 + .06, T + h + 1.32), .46, "Stone", .13, bev=.025, shade=1.05) for e in (-1, 1)]
                for e in (-1, 1): p.face([(x + e * w, y0 + .1, T), (x + e * w, back, T), (x + e * w, back, T + h), (x + e * w, y0 + .1, T + h)], "Slate", .5, out=(x, 1, T), both=False); p.face([(x + e * (w + .15), y0 + .2, T + h - .16), (x + e * (w + .15), back + 1, T + h - .16), (x, back + 1, T + h + 1.2), (x, y0 + .2, T + h + 1.2)], "Slate", .6, out=(x, 1, T), both=False)
                p.box((x, y0 - .01, T + .92), (.92, .06, 1.25), "Dark"); p.box((x, y0 - .04, T + .92), (.07, .05, 1.25), "Planks", bev=.005); [p.box((x, y0 - .04, T + z), (.92, .05, .06), "Planks", bev=.005) for z in (.60, .92, 1.24)]; at(p, x, y0, 0, lambda: surround(p, 0, .46, T + .28, T + 1.55, .13)); p.box((x, y0 - .08, T + .22), (1.4, .26, .12), "Stone", bev=.025); p.box((x, y0 - .05, T + 1.63), (1.3, .16, .17), "Stone", bev=.025); rosette(p, x, y0, T + 1.98, .16)
                p.lathe((x, y0 + .06, T + h + 1.30), [(.13, 0), (.13, .12), (.06, .18), (.05, .38), (.13, .50), (.05, .62), (.02, .95), (0, 1.0)], "Stone", 9)
            cresting(p, *sorted((q * 6.6, q * 31.2)), 6.8, 13.38, .5)
            for x, y in ((14.4, 2.4), (25.4, 10.8)): z = 9.9 + 3.4 * min(y + .45, 14.05 - y) / 7.25; p.box((q * x, y, z + 1.2), (1.7, .72, 3.6), "Brick", bev=.015, shade=.85); [p.box((q * x, y, z + 3.0 + e * .10), (1.8 + e * .10, .82 + e * .10, .10), "Brick" if e < 2 else "Stone", bev=.02) for e in range(3)]; pots(p, [q * x + e for e in (-.60, -.20, .20, .60)], y, z + 3.24)
        for x in (-6.3, 6.3): p.box((x, -.95, 15.2), (.62, .62, 1.3), "Stone", bev=.03, shade=1); p.box((x, -.95, 15.9), (.80, .80, .14), "Stone", bev=.03); p.tube([(x, -.95, 15.95), (x, -.95, 17.5)], [.34, .02], "Stone", 8, smooth=False)
        p.box((0, -1.0, 18.35), (.5, .5, .5), "Stone", bev=.03); p.box((0, -1.0, 19.1), (.16, .16, 1.1), "Stone", bev=.02); p.box((0, -1.0, 19.2), (.72, .15, .16), "Stone", bev=.02)

    # ---------------------------------------------------------------- the Gaol: the gatehouse is 12 m wide from y = 12 to 20 and 8.8 high, the block's front is at y = 36
    def battlements(p, x0, x1, y, z, n, d=.5):
        w = (x1 - x0) / (2 * n - 1); [(p.box((x0 + (2 * i + .5) * w, y, z + .45), (w, d, .9), "GreatStone", bev=.03, shade=.8), p.box((x0 + (2 * i + .5) * w, y, z + .95), (w + .10, d + .14, .12), "Stone", bev=.03, shade=.9)) for i in range(n)]
    @piece
    def Or_GaolGate(p):
        """Battlements on brackets, a turret hung on each corner, and a carved face over the arch."""
        for y, s, turn in ((12, 0, 0), (20, 0, 180)):
            at(p, 0, y, 0, lambda: (corbels(p, -5.1, 5.1, 0, 8.72, .68, .42, .62), p.box((0, -.20, 8.82), (10.6, .62, .22), "Stone", bev=.03, shade=.9), battlements(p, -5.0, 5.0, -.16, 8.93, 6), [p.box((x, -.05, 7.0), (1.05, .18, .24), "Stone", bev=.02) for x in (-4, -1.4, 1.4, 4)] if turn == 0 else None), turn)
        for a in (-1, 1):
            at(p, a * 6, 16, 0, lambda: battlements(p, -2.6, 2.6, -.05, 9.07, 4), 90 * a)
            for y in (12, 20):
                x = a * 5.95; p.lathe((x, y, 0), [(.06, 5.9), (.22, 6.05), (.24, 6.3), (.52, 6.55), (.55, 6.8), (.86, 7.05), (.90, 7.25), (.84, 7.35), (.84, 10.0), (.98, 10.1), (1.0, 10.3), (.92, 10.36)], "GreatStone", 10, .8); p.lathe((x, y, 10.32), [(1.06, 0), (.04, 2.1), (0, 2.12)], "Slate", 10, .6); p.lathe((x, y, 12.36), [(.08, 0), (.05, .1), (.10, .2), (.02, .34), (0, .8)], "Iron", 8)
                for t in range(6): c = 2 * pi * (t + .5) / 6; p.box((x + .80 * cos(c), y + .80 * sin(c), 8.7), (.10, .13, 1.0), "Dark", (0, 0, math.degrees(c)), .004)
        for q in (-1, 1): quoins(p, q * 6, 12, .2, 5.8, 1.0, .62, q)
        p.tube([(-1.5 + 3 * i / 14, 12.1, 3.62 + 1.55 * sin(pi * i / 14)) for i in range(15)], .03, "Iron", 6); [console(p, q * 2.55, 12.0, 4.24, .28, .30, .75) for q in (-1, 1)]; mask(p, 0, 11.70, 4.02, 1.9)
    @piece
    def Or_GaolWall(p):
        """Buttresses along the outside of the wall, and iron spikes on top of it."""
        for q in (-1, 1):
            for x in (10., 15.5, 21., 26.5, 32.):
                for z0, z1, d in ((0, 2.3, .75), (2.3, 4.4, .42)): p.box((q * x, 15 - d / 2, (z0 + z1) / 2), (.9, d, z1 - z0), "GreatStone", bev=.03, shade=.75); p.box((q * x, 15 - d / 2, z1 + .03), (1.04, d + .12, .18), "Stone", (-14, 0, 0), .03, shade=.9)
            x0, x1 = sorted((q * 7.1, q * 34.8)); p.tube([(x0, 15.2, 5.62), (x1, 15.2, 5.62)], .016, "Iron", 5); n = 70
            for i in range(n + 1): x = x0 + (x1 - x0) * i / n; p.tube([(x, 15.2, 5.4), (x, 15.12 if i % 2 else 15.28, 5.86)], [.014, .003], "Iron", 4)
    @piece
    def Or_GaolBlock(p):
        """The block's front: clasping buttresses, a hood over the great window, brackets and a stepped gable to hide the slates."""
        Y = 36.; T = 9.5
        for q in (-1, 1):
            for x, w in ((8.1, 1.0), (4.6, .8)):
                for z0, z1, d in ((0, 3.4, .60), (3.4, 6.9, .42), (6.9, 9.0, .26)): p.box((q * x, Y - d / 2, (z0 + z1) / 2), (w, d, z1 - z0), "GreatStone", bev=.03, shade=.75); p.box((q * x, Y - d / 2, z1 + .03), (w + .14, d + .12, .16), "Stone", (-14, 0, 0), .03, shade=.9)
            p.box((q * 2.0, Y - .10, 6.0), (.5, .24, 4.2), "Stone", bev=.03, shade=.85); p.box((q * 6.35, Y - .06, 5.9), (1.0, .10, 2.4), "Dark"); [p.box((q * 6.35 + e * .22, Y - .13, 5.9), (.05, .05, 2.4), "Iron", bev=.005) for e in (-2, -1, 0, 1, 2)]; at(p, q * 6.35, Y, 0, lambda: surround(p, 0, .5, 4.7, 7.1)); hood(p, q * 6.35, Y, .5, 7.12, 0)
        p.box((0, Y - .14, 8.22), (4.7, .34, .30), "Stone", bev=.03, shade=.9); p.box((0, Y - .14, 3.86), (4.7, .34, .24), "Stone", bev=.03, shade=.9); mask(p, 0, Y - .28, 8.24, 1.6); corbels(p, -7.5, 7.5, Y, T - .1, .62, .30, .46); p.box((0, Y - .12, T), (17.4, .56, .24), "Stone", bev=.03, shade=.9)
        steps = [(8.6, 1.0), (6.9, 1.9), (5.2, 2.8), (3.5, 3.7), (1.8, 4.5)]; half = [(8.6, 0)]
        for (x, z), nx in zip(steps, [s[0] for s in steps[1:]] + [0]): half += [(x, z), (nx, z)]
        half = half[:-1]; line = [(x, T + .1 + z) for x, z in half] + [(-x, T + .1 + z) for x, z in half[::-1]]; at(p, 0, Y, 0, lambda: cut(p, line, -.20, .25, "GreatStone", .8, True))
        for (x, z), nx in zip(steps, [s[0] for s in steps[1:]] + [0]): [p.box((q * (x + nx) / 2, Y + .02, T + .14 + z), (x - nx + .16, .62, .15), "Stone", bev=.03, shade=.95) for q in (-1, 1)]
        for i in range(18): t = 2 * pi * i / 18; p.box((.95 * cos(t), Y - .22, T + 2.4 + .95 * sin(t)), (.33, .16, .24), "Stone", (0, 90 - math.degrees(t), 0), .02, shade=.95)
        p.tube([(0, Y - .17, T + 2.4), (0, Y - .215, T + 2.4)], .86, "Dark", 24); [p.beam((.84 * cos(a), Y - .24, T + 2.4 + .84 * sin(a)), (-.84 * cos(a), Y - .24, T + 2.4 - .84 * sin(a)), .06, "Iron", bev=.005) for a in (0, pi / 4, pi / 2, 3 * pi / 4)]; p.tube([(0, Y, T + 4.7), (0, Y, T + 6.6)], [.05, .015], "Iron", 6)

    # ---------------------------------------------------------------- warehouses, 8 m wide and 12 high; loading doors in the middle on two floors, windows at -2.7 and 2.7
    @piece
    def Or_Warehouse(p):
        """Iron shutters folded back, hoods, the ends of the tie rods that hold the walls in, and a hood over the hoist."""
        for z in (4.2, 8.1):
            for q in (-1, 1):
                hood(p, q * 2.7, -.05, .42, z + 2.42, 0, .24)
                for e in (-1, 1): x = q * 2.7 + e * .62; p.box((x, -.06, z + 1.5), (.40, .05, 1.42), "Plate", (0, 0, -e * 7), .008, shade=.7); [p.box((x, -.09, z + h), (.38, .02, .06), "Iron", (0, 0, -e * 7), .004) for h in (1.05, 1.95)]
                if z > 5:
                    for a in (pi / 4, -pi / 4): p.beam((q * 1.35 - .34 * cos(a), -.05, z - .35 - .34 * sin(a)), (q * 1.35 + .34 * cos(a), -.05, z - .35 + .34 * sin(a)), .09, "Iron", .05, bev=.01)
                    p.tube([(q * 1.35, 0, z - .35), (q * 1.35, -.13, z - .35)], .06, "Iron", 6)
        for q in (-1, 1): p.box((q * 2.75, -.03, 1.5), (1.3, .08, 1.5), "Brick", bev=.01, shade=.7); at(p, q * 2.75, -.02, 0, lambda: surround(p, 0, .6, .8, 2.3)); hood(p, q * 2.75, -.05, .6, 2.34, 0, .24); under(p, q * 2.75, -.04, .6, .8); console(p, q * 1.86, -.04, 3.22, .24, .34, .62); quoins(p, q * 4.0, -.2, .1, 11.5, .62, .42, q)
        at(p, 0, 0, 0, lambda: run(p, -2.15, 2.15, ogee(-.18, 3.22, .26, .20))); mask(p, 0, -.20, 3.02, 1.1)
        for q in (-1, 1): p.beam((q * 1.05, -.05, 10.45), (q * 1.05, -1.25, 11.25), .08, "Iron", .08)
        p.face([(-1.35, -.02, 12.3), (1.35, -.02, 12.3), (1.35, -2.25, 11.95), (-1.35, -2.25, 11.95)], "Plate", .7, both=True); [p.beam((q * 1.35, -.02, 12.26), (q * 1.35, -2.25, 11.91), .08, "Planks", .16) for q in (-1, 1)]; p.beam((-1.4, -2.25, 11.92), (1.4, -2.25, 11.92), .06, "Planks", .18); [p.box((x, -2.27, 11.74), (.10, .02, .24), "Planks", bev=.004) for x in (-1.2, -.9, -.6, -.3, 0, .3, .6, .9, 1.2)]
        corbels(p, -3.6, -1.5, -.06, 11.68, .5, .24, .36); corbels(p, 1.5, 3.6, -.06, 11.68, .5, .24, .36)
    @piece
    def Roof_Gable_Stepped(p):
        """The stepped gable of a warehouse, on the cornice at 12 m, with a round window and a stack at one end."""
        T = 12.0; steps = [(3.95, .8), (3.15, 1.5), (2.35, 2.2), (1.55, 2.9), (.75, 3.5)]; nxt = [s[0] for s in steps[1:]] + [0]; half = [(3.95, 0)]
        for (x, z), nx in zip(steps, nxt): half += [(x, z), (nx, z)]
        half = half[:-1]; cut(p, [(x, T + z) for x, z in half] + [(-x, T + z) for x, z in half[::-1]], -.12, .28, "Brick", .9, True)
        for (x, z), nx in zip(steps, nxt): [p.box((q * (x + nx) / 2, .08, T + z + .05), (x - nx + .14, .58, .14), "Stone", bev=.025, shade=1.05) for q in ((-1, 1) if nx else (0,))] if nx else p.box((0, .08, T + z + .05), (2 * x + .14, .58, .14), "Stone", bev=.025, shade=1.05)
        for i in range(16): t = 2 * pi * i / 16; p.box((.56 * cos(t), -.14, T + 1.75 + .56 * sin(t)), (.225, .14, .17), "Stone", (0, 90 - math.degrees(t), 0), .015, shade=1.05)
        p.tube([(0, -.10, T + 1.75), (0, -.135, T + 1.75)], .50, "Glass", 20); [p.beam((.48 * cos(a), -.15, T + 1.75 + .48 * sin(a)), (-.48 * cos(a), -.15, T + 1.75 - .48 * sin(a)), .035, "Iron", bev=.003) for a in (0, pi / 2)]; p.lathe((0, .08, T + 3.6), [(.16, 0), (.16, .10), (.07, .16), (.16, .34), (.16, .44), (.05, .60), (0, .66)], "Stone", 10)
        p.box((3.3, 3.4, T + 1.4), (.72, 1.5, 3.2), "Brick", bev=.012, shade=.9); [p.box((3.3, 3.4, T + 2.8 + e * .1), (.80 + e * .1, 1.58 + e * .1, .10), "Brick" if e < 2 else "Stone", bev=.02) for e in range(3)]; pots(p, (3.3,), 2.95, T + 3.05); pots(p, (3.3,), 3.85, T + 3.05)
    @piece
    def Or_Customs(p):
        """The Custom House: pillars on two floors, hoods, a doorcase and garlands."""
        for x in (-6.15, -3.45, -1.15, 1.15, 3.45, 6.15): pier(p, x, 0, 4.0, 7.36, .36, .14, foot=False)
        for x in (-6.15, -3.6, 3.6, 6.15): pier(p, x, 0, .05, 3.76, .36, .16)
        for x in (-4.6, -2.6, 2.6, 4.6): hood(p, x, -.10, .56, 2.92, 0, .22)
        for x in (-4.6, -2.3, 0, 2.3, 4.6): at(p, x, 0, 0, lambda: surround(p, 0, .60, 4.8, 6.6, .13)); [console(p, x + q * .62, 0, 7.38, .12, .22, .30) for q in (-1, 1)]; swag(p, x, -.10, 7.12, .85, .16)
        for q in (-1, 1): pier(p, q * 1.08, 0, .12, 2.95, .32, .26); rosette(p, q * 2.05, -.12, 3.24, .13)
        mask(p, 0, -.14, 2.80, 1.0)
    @piece
    def Roof_Customs(p):
        """A balustrade all along the front, vases, and the arms of the Customs in a curved gable."""
        T = 7.65; [balustrade(p, *sorted((q * 1.75, q * 6.7)), -.10, T, (q * 1.95, q * 4.3, q * 6.5)) for q in (-1, 1)]; [urn(p, x, -.10, T + .84, 1.15) for x in (-6.5, -4.3, 4.3, 6.5)]
        arc = [(1.6, T)] + [(1.6 * cos(t * pi / 12), T + .7 + .95 * sin(t * pi / 12)) for t in range(13)] + [(-1.6, T)]; cut(p, arc, -.26, .06, "Stone", .95, True); [p.beam((a[0], -.12, a[1]), (c[0], -.12, c[1]), .50, "Stone", .11, bev=.02, shade=1.05) for a, c in zip(arc[1:], arc[2:-1])]
        cut(p, [(-.42, T + 1.22), (.42, T + 1.22), (.42, T + .66), (.22, T + .34), (0, T + .22), (-.22, T + .34), (-.42, T + .66)], -.36, -.24, "Stone", 1.1); p.box((0, -.38, T + .76), (.80, .03, .08), "Gilt", bev=.01); p.box((0, -.38, T + .74), (.08, .03, .84), "Gilt", bev=.01); swag(p, 0, -.28, T + 1.44, .9, .12)
        [scroll(p, q * .92, -.28, T + .55, .26, q, "Stone", .045) for q in (-1, 1)]; urn(p, 0, -.12, T + 1.70, 1.2)

    # ---------------------------------------------------------------- the end of a row of shops in the Exchange: 4.6 m of wall, 9 high, one arched window
    @piece
    def Or_ShopEnd(p):
        for i in range(9): t = pi * i / 8; p.box((1.12 * cos(t), .06, 3.0 + 1.12 * sin(t)), (.42, .26, .34), "Stone", (0, 90 - math.degrees(t), 0), .025, shade=1.05)
        at(p, 0, 0, 0, lambda: surround(p, 0, .85, 1.0, 2.9)); mask(p, 0, -.10, 4.16, 1.0); at(p, 0, .06, 0, lambda: sill(p, 0, 2.3, .92)); at(p, 0, 0, 0, lambda: run(p, -1.5, 1.5, ogee(.02, 7.50, .26, .18))); [console(p, q * 1.32, 0, 7.50, .16, .22, .50) for q in (-1, 1)]
        for q in (-1, 1): capital(p, q * 2.1, -.10, 8.16, .42); capital(p, q * 2.1, -.10, 3.72, .42); p.box((q * 2.1, -.06, .35), (.56, .34, .70), "Stone", bev=.03)
        [rosette(p, x, .02, 8.10, .20) for x in (-1.05, 0, 1.05)]; [swag(p, x, .0, 8.36, .8, .2) for x in (-.52, .52)]; balustrade(p, -2.3, 2.3, .10, 9.0, (-2.12, 2.12)); [urn(p, x, .10, 9.84, 1.1) for x in (-2.12, 2.12)]

    # ---------------------------------------------------------------- the Terraces' houses: poor, so only what a landlord could not do without. 5 m wide, storeys of 3 m; the upper ones may hang over the lane
    def cottage(p, jetty, third):
        r = p.rnd; W, D, H = 5., 6.4, 3.; tone = .75
        for a, b_, lo, hi, y in ((-1.7, -.6, .95, 2.15, 0), (-1.75, -.85, H + .85, H + 2.1, -jetty), (.7, 1.6, H + .85, H + 2.1, -jetty)) + (((-1.5, -.6, 2 * H + .8, 2 * H + 1.95, -jetty - .5), (.3, 1.2, 2 * H + .8, 2 * H + 1.95, -jetty - .5)) if third else ()):
            m = (a + b_) / 2; w = b_ - a; p.box((m, y - .10, lo - .10), (w + .34, .26, .12), "Stone", bev=.02, shade=tone); p.box((m, y - .05, hi + .13), (w + .30, .14, .22), "Stone" if not y else "Planks", bev=.02, shade=tone); p.box((m, y - .10, hi + .27), (w + .44, .24, .06), "Slate" if y else "Stone", (8, 0, 0), .012, shade=tone)
        a, b_ = .35, 1.65; m = (a + b_) / 2; p.face([(a - .22, -.02, 2.72), (b_ + .22, -.02, 2.72), (b_ + .22, -.62, 2.46), (a - .22, -.62, 2.46)], "Slate", tone, both=True); [p.beam((x, -.03, 2.12), (x, -.50, 2.46), .07, "Planks", .09) for x in (a - .12, b_ + .12)]; p.beam((a - .24, -.62, 2.44), (b_ + .24, -.62, 2.44), .05, "Planks", .10)   # a porch roof over the door
        top = H * (3 if third else 2); mid = D / 2; rise = 1.7; o = .38 + jetty; e = .15 + (.1 if third else 0)
        for x in (-W / 2 - e, W / 2 + e):
            for q in (-1, 1):
                y0 = mid + q * (mid + o); z0 = top - (o / mid) * rise * .8; p.beam((x, y0, z0 - .06), (x, mid, top + rise - .04), .05, "Planks", .24, bev=.01, shade=.7)   # boards along the edge of the roof
                for i in range(1, 7): t = i / 7; p.box((x, y0 + (mid - y0) * t, z0 + (top + rise - z0) * t - .24), (.045, .16, .16), "Planks", (45, 0, 0), .006, shade=.7)
            p.beam((x, mid, top + rise - .5), (x, mid, top + rise + .55), .08, "Planks", bev=.012); p.lathe((x, mid, top + rise + .5), [(.07, 0), (.03, .08), (.06, .16), (0, .30)], "Planks", 7)
        x = -W / 2 + .5; y = 2.1; z = top + rise * (y / mid); p.box((x, y, z + .55), (.60, .92, 2.3), "Brick", (0, r.uniform(-2, 2), 0), .015, shade=.75); [p.box((x, y, z + 1.55 + i * .09), (.66 + i * .07, .98 + i * .07, .09), "Brick", bev=.015, shade=.7) for i in range(3)]; pots(p, (x,), y - .24, z + 1.72); pots(p, (x,), y + .24, z + 1.72)
        b["or_grate"](p, 2.12, -.01, .42, .42, .30)
    @piece
    def Or_Terrace(p): cottage(p, 0., False)
    @piece
    def Or_Terrace_Jetty(p): cottage(p, .52, False)
    @piece
    def Or_Terrace_Tall(p): cottage(p, 0., True)
    @piece
    def Or_Terrace_TallJetty(p): cottage(p, .45, True)
