"""Smoke, mist, ash and ooze for the underground: what makes it feel like a city built inside something alive. World axes, metres.
lantern_row.py adds it to the map. How it moves is in Content/Python/cave_life.py."""
P, L = [], []
def put(n, x, y=0, z=0, yaw=0, s=1): P.append((n, x, y, z, yaw, s))
put("Fx_Ceiling", 0); put("Cave_Ooze", 0); put("Ooze_City", 0); put("Fx_Drips", 0)
# chimneys: somebody, or something, still keeps the fires in
for x, y, z in ((11.4, 8, 16), (.4, 8, 16), (16, 8, 20), (47.6, -16, 14), (70, 33, 14), (-38, -10, 20), (-52, 8, 20), (30, -17, 21)): put("Fx_Plume", x, y, z, (x * 37) % 90, .9 + (x % 3) * .15)
# steam from gratings, boilers, pumps and broken pipes
for x, y, z in ((6.4, -3.6, 0), (28.6, .9, 0), (39.2, 3.2, 0), (20.0, -10.8, 0), (-33.4, 3.4, 2.4), (-39.6, 3.4, 2.4), (-45.2, 3.4, 2.4), (-58.2, -6.4, 0), (-70.4, 7.2, -8), (52.6, -4.2, 0), (68.6, 9.8, 0), (7, 26.2, -8), (3, 26.2, -8), (-20.4, -8, -8), (40.6, -12, -8), (-112.6, 2.4, -8)): put("Fx_Steam", x, y, z, (x * 53) % 180)
# mist lying on the river, in the streets and all along the sewers
for k, (x, y, z) in enumerate([(60, y, -1.0) for y in range(-22, 30, 8)] + [(0, 1, 0), (14, -2, 0), (26, 2, 0), (38, 0, 0), (4, -11, 0), (24, -11, 0), (40, -11, 0), (51, -14, 0), (51, 4, 0), (70, -8, 0), (70, 20, 0), (112, -15.4, 5), (100, -15.6, 5), (126, 23, 5), (104, 24, 5), (-20, -2, 0), (-68, -8, -8), (-82, 2, -8), (-74, 6, -8)]
    + [(x, -10, -8) for x in (-54, -34, -20, 16, 40)] + [(-5, -13, -8), (4, -1, -8), (-9, 1, -8), (4, 23, -8), (29, 19, -8), (51, -9, -8), (-112, -2, -8), (-106, 42, -12), (-124, -30, -16), (-106, -52, -25), (-90, -46, -25), (-98, -60, -25)]): put("Fx_Mist", x, y, z, (k * 47) % 180, .9 if z > -7 or k % 2 else .75)
# ash coming down out of the dark, and sparks going up from fires
for x, y, z in ((4, 0, 0), (32, 0, 0), (54, 0, 0), (72, 12, 0), (76, -14, 0), (118, -22, 5), (112, 30, 5), (-75, -2, 0), (-98, -50, -25)): put("Fx_Ash", x, y, z)
for x, y, z in ((-33, 3.7, 1), (-39, 3.7, 1), (-45, 3.7, 1), (20, -8.8, .4), (-98, -45.6, -25), (-103.5, -53, -25)): put("Fx_Ember", x, y, z)
# heavy drops from the roof, and where they land
for x, y, z in ((14, 2, 0), (62, 2, 0), (112, 34, 5)): put("Fx_Drip40", x, y, z)
for x, y, z, s in ((9.4, 2.9, .02, .8), (25.2, -2.6, .02, 1.1), (36.2, 2.2, .02, .7), (52.4, -7.2, .02, 1.2), (68.4, 4.2, .02, .9), (-79.6, 4.6, -7.98, 1.1), (-50, -8.0, -7.98, .6), (-8, -8.2, -7.98, .7), (4.2, 21.6, -7.98, .9), (-109.4, -4.8, -7.96, 1), (-92.6, -55.4, -24.96, 1.3), (-104.8, -47.2, -24.96, 1.1)): put("Ooze_Pool", x, y, z, (x * 31) % 360, s)
