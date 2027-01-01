"""Things that are somewhere else on every trip: safes, medicine cabinets, pumps and bodies to search, and what gives you
away: broken glass, hanging chains, floors that creak and crows. build_lantern_row.py parks the models out of sight; this puts them about. Metres and seconds."""
import math
import random

import belt
import boss
import loot
import quests
import sound_map as SM

I = loot.NAMES.index
KEY, MED, TONIC = belt.FIRST + belt.KEY, belt.FIRST + belt.MEDKIT, belt.FIRST + belt.TONIC
ON_THEM = [I("Dead delver's tag"), I("Dead delver's tag"), I("Box of cartridges"), I("Pocket watch"), I("Wedding ring"), I("Bundle of letters"), loot.BANDAGE, KEY, KEY, I("Gold sovereign")]   # what a dead Delver still has (Art/bones.py makes the three of them, from Flick's skeleton)
#            model, how many, what you would call it, seconds to go through, how far that is heard, where, how far its back is from its middle (None: lies on the floor), how many things, and what they are
SEARCHED = [("Safe", 6 + bin(loot.ringed("safes")).count("1"), "safe", 3.2, 8., loot.HOMES | loot.PUB | loot.SHOPS | loot.WORKS | loot.STATION | loot.EXCHANGE | loot.ringed("safes"), .33, (2, 3), [I("String of pearls"), I("Relic"), I("Gold sovereign"), I("Gold sovereign"), I("Engine drawings"), I("Surveyor's map"), I("Pocket watch"), I("Mourning brooch")]),
            ("Medicine_Cabinet", 6 + 2 * bin(loot.ringed("cabinets")).count("1"), "medicine cabinet", 2., 6., loot.HOMES | loot.SHOPS | loot.CATHEDRAL | loot.WORKS | loot.STATION | loot.EXCHANGE | loot.ringed("cabinets"), .20, (2, 3), [loot.BANDAGE, loot.BANDAGE, loot.BANDAGE, I("Bottle of laudanum"), I("Bottle of laudanum"), I("Surgeon's case"), MED, TONIC]),
            ("Steam_Pump", 3, "steam pump", 2.6, 12., loot.WORKS | loot.PIT | loot.TUNNELS, .40, (1, 2), [I("Pressure gauge"), I("Flask of ichor"), I("Lathe tool"), I("Coil of good rope"), belt.FIRST + belt.DYNAMITE]),
            ("Bones_Lying", 4 + len(loot.RING) - len(loot.RING) // 3, "body", 2.4, 4., ~0, None, (1, 3), ON_THEM),
            ("Bones_Scattered", 2 + len(loot.RING) - len(loot.RING) // 3, "body", 2.4, 4., ~0, None, (1, 3), ON_THEM),
            ("Bones_Sitting", 3 + 2 * (len(loot.RING) // 3), "body", 2.4, 4., ~0, .22, (1, 3), ON_THEM)]
SOLID = ("Safe", "Medicine_Cabinet", "Steam_Pump")
GLASS, SHOPFRONTS, CHAINS, FLOCKS, CROWS = 14 + 3 * len(loot.RING), 8, 8 + len(loot.RING), 5 + len(loot.RING), 3                 # patches of glass, more of them for the Exchange, bunches of chain, and how many crows sit together
#         every model there has to be, and how many
MODELS = [(q[0], q[1]) for q in SEARCHED] + [("Glass_Broken", GLASS + SHOPFRONTS), ("Chain_Loose", CHAINS), ("Crow", FLOCKS * CROWS)]
CHAIN = 2.8                                                            # how long the chains are
CREAKY = .10                                                           # how much of the wooden floor creaks
#         how far each is heard when you are still, creep, walk and run
CARRY = {"glass": (0., 7., 24., 32.), "chain": (0., 9., 24., 30.), "creak": (0., 0., 17., 24.)}
SHY = (0., 1.8, 5., 8.)                                                # how near crows let you come
CAW = 45.
FLIGHT = 5.


class Loose:
    def __init__(self, loop, actors):
        """actors: {"Safe": [actors], ...}, hidden to begin with."""
        self.loop, self.actors = loop, actors
        self.glass, self.chains, self.flocks, self.creaky = [], [], [], set()
        self.quiet, self.crunch = 0., 0.                               # how long until a floor can creak again, and glass
        self.meshes = None

    # ---- finding somewhere to put them
    def clear(self, at, ahead, far):
        a = (at[0], at[1], at[2] + .6)
        return self.loop.line_to(a, (a[0] + ahead[0] * far, a[1] + ahead[1] * far, a[2])) is None

    def wall(self, at, back):
        """Against the nearest wall: (place, which way it faces), or None if there is no flat bit of wall here or it would block the way past."""
        best = None
        for d in ((1., 0.), (-1., 0.), (0., 1.), (0., -1.)):
            side, far = (-d[1], d[0]), []
            for s, z in ((0., .5), (0., 1.6), (.5, .5), (-.5, .5), (.5, 1.6), (-.5, 1.6)):
                a = (at[0] + side[0] * s, at[1] + side[1] * s, at[2] + z)
                h = self.loop.line_to(a, (a[0] + d[0] * 1.8, a[1] + d[1] * 1.8, a[2]))
                if not h:
                    break
                far.append((h[5].x / 100. - at[0]) * d[0] + (h[5].y / 100. - at[1]) * d[1])
            if len(far) == 6 and max(far) - min(far) < .06 and far[0] > .35 and (best is None or far[0] < best[0]) and self.clear(at, (-d[0], -d[1]), max(.6, 1.9 - far[0] + 2 * back)):
                best = (far[0], d)
        if not best:
            return None
        far, d = best
        k = far - back - .02
        x, y = at[0] + d[0] * k, at[1] + d[1] * k
        z = self.loop.floor(x, y, at[2])
        return ((x, y, z), math.degrees(math.atan2(-d[1], -d[0]))) if z is not None and abs(z - at[2]) < .06 else None

    def put(self, name, i, at, yaw=0.):
        import unreal
        if i >= len(self.actors.get(name, ())):
            return False
        a = self.actors[name][i]
        a.set_actor_location_and_rotation(unreal.Vector(*[c * 100. for c in at]), unreal.Rotator(roll=0., pitch=0., yaw=yaw), False, True)
        a.set_actor_hidden_in_game(False)
        return True

    def place(self, m, seed=None):
        """A generator, so the level doesn't freeze. seed: everybody in a match gets the same out of the same one."""
        l, r = self.loop, self.loop.r if seed is None else random.Random(seed)
        homes = yield from loot.parts(m)
        yield
        taken = [w.at for w in l.ways] + [b.lair for b in boss.ALL] + (list(l.goods.values()) + [l.feet()] if seed is None else [])
        room = lambda p, far: all(math.dist(p, q) > far for q in taken)
        def look(where, tries, far=3.):
            """Flat bits of floor with nothing else near, one after another."""
            able = [n for k, v in homes.items() if k & where for n in v]
            for _ in range(tries if able else 0):
                n = r.choice(able)
                if room(m.at[n], far) and quests.level(m, n) and all(math.dist(s.at, m.at[n]) > 1.4 for s in l.spots):
                    yield n
        for name, many, kind, seconds, loud, where, back, holds, things in SEARCHED:
            for i in range(many):
                if seed is not None:                                   # (so that if one comes out differently on somebody's computer, the rest don't)
                    r.seed("%d %s %d" % (seed, name, i))
                for k, n in enumerate(look(where, 60)):
                    yield
                    spot = self.wall(m.at[n], back) if back else (m.at[n], r.uniform(0., 360.))
                    if not spot and name == "Bones_Sitting" and k >= 40:   # no wall to be had: they sit up by themselves too
                        spot = m.at[n], r.uniform(0., 360.)
                    if spot and self.put(name, i, *spot):
                        s = loot.Spot(kind, spot[0], loot.place(*m.at[n]), seconds, loud, [r.choice(things) for _ in range(r.randint(*holds))])
                        s.locked, s.most = kind in belt.LOCKED, holds[1]
                        l.spots.append(s)
                        taken.append(spot[0])
                        break
        for i in range(GLASS + SHOPFRONTS):
            for n in look(~(loot.CANAL | loot.TUNNELS) if i < GLASS else loot.EXCHANGE, 20, 5.):
                if self.put("Glass_Broken", i, m.at[n], r.uniform(0., 360.)):
                    self.glass.append(m.at[n])
                    taken.append(m.at[n])
                    break
            yield
        for i in range(CHAINS):
            for n in look(~0, 200, 5.):                                # (few ceilings are low enough)
                yield
                x, y, z = m.at[n]
                h = l.line_to((x, y, z + .8), (x, y, z + 5.))
                if h and CHAIN + .1 < h[5].z / 100. - z < CHAIN + 1.5 and self.put("Chain_Loose", i, (x, y, h[5].z / 100.)):
                    self.chains.append([(x, y, z), h[5].z / 100., 0., i])   # where, how high it hangs, how much longer it swings, which
                    taken.append((x, y, z))
                    break
        for i in range(FLOCKS):
            for n in look(loot.GRAVEYARD | loot.HOMES | loot.PIT | loot.SHOPS | loot.ringed("crows"), 60, 9.):
                yield
                x, y, z = m.at[n]
                if l.line_to((x, y, z + .8), (x, y, z + 6.)):          # they like the open
                    continue
                birds = []
                for j in range(CROWS):
                    a, d = r.uniform(0., 6.28), .35 + .35 * j
                    at = (x + d * math.cos(a), y + d * math.sin(a), z)
                    self.put("Crow", i * CROWS + j, at, r.uniform(0., 360.))
                    birds.append([i * CROWS + j, at, r.uniform(0., 6.28), r.uniform(.8, 1.2)])   # which, where, which way it will go, how fast
                self.flocks.append([(x, y, z), birds, None])           # and how long since they took off
                taken.append((x, y, z))
                break
        wood = [n for n in m.main_list if m.under[n] == SM.WOOD]
        self.creaky = set(r.sample(wood, int(len(wood) * CREAKY)))

    # ---- giving you away
    def step(self, prey, under):
        """You put a foot down. Returns True if the floor gave you away."""
        l, gait = self.loop, prey.gait
        if under in self.creaky and self.quiet <= 0. and CARRY["creak"][gait]:
            self.quiet = 1.6
            self.sound("Creak_%d" % l.r.randrange(2), prey.at, "creak", gait)
            return True
        return False

    def sound(self, name, at, what, gait):
        l, far = self.loop, CARRY[what][gait]
        l.play_at(name, at, .25 + .75 * min(1., far / 24.), l.r.uniform(.92, 1.08))
        l.hunt.noise(at, far)

    def tick(self, dt, prey):
        import unreal
        self.quiet, self.crunch = max(0., self.quiet - dt), max(0., self.crunch - dt)
        if prey.moving and self.crunch <= 0. and any(math.hypot(g[0] - prey.at[0], g[1] - prey.at[1]) < .85 and abs(g[2] - prey.at[2]) < .5 for g in self.glass):
            self.crunch = .3 if prey.gait == SM.SPRINT else .45
            self.sound("Glass_%d" % self.loop.r.randrange(2), prey.at, "glass", prey.gait)
        for c in self.chains:
            (x, y, z), top, left, i = c
            by = math.hypot(x - prey.at[0], y - prey.at[1]) < .55 and abs(z - prey.at[2]) < 1.
            if by and prey.moving and left < 1.4:
                c[2] = left = 2.6
                self.sound("Chain", prey.at, "chain", prey.gait)
            if left > 0.:
                c[2] = max(0., left - dt)
                k = 9. * c[2] / 2.6
                self.actors["Chain_Loose"][i].set_actor_rotation(unreal.Rotator(roll=k * math.sin(c[2] * 6.), pitch=k * math.cos(c[2] * 5.), yaw=0.), True)
        for f in self.flocks:
            at, birds, gone = f
            if gone is None:
                near = math.dist(at, prey.at) < SHY[prey.gait]
                if near or any(h.alive and h.pace > .3 and math.dist(h.at, at) < 3. for h in self.loop.hunt.all):   # one of them walking by does it too, which is worth listening for
                    self.scare(f)
            elif gone < FLIGHT:
                f[2] = gone = gone + dt
                for i, (x, y, z), way, fast in birds:
                    a = self.actors["Crow"][i]
                    if gone >= FLIGHT:
                        a.set_actor_hidden_in_game(True)
                        continue
                    d, up = 4.5 * fast * gone, 2.6 * fast * gone + .25 * gone * gone
                    a.set_actor_location_and_rotation(unreal.Vector((x + d * math.cos(way)) * 100., (y + d * math.sin(way)) * 100., (z + up) * 100.), unreal.Rotator(roll=0., pitch=22., yaw=math.degrees(way)), False, True)
                    self.flap(a, int(gone * 9. * fast + i) % 2)

    def flap(self, a, up):
        import unreal
        if self.meshes is None:
            self.meshes = [unreal.load_asset("/Game/Kit/Meshes/SM_Crow_" + n) for n in ("Down", "Up")]
        if self.meshes[up]:
            a.static_mesh_component.set_static_mesh(self.meshes[up])

    def scare(self, flock):
        flock[2] = 0.
        self.loop.play_at("Crows", flock[0], 1.)
        self.loop.hunt.noise(flock[0], CAW)

    def loud(self, at, far):
        """A bang: everything with wings within a third of how far it carries goes up."""
        for f in self.flocks:
            if f[2] is None and math.dist(f[0], at) < far / 3.:
                self.scare(f)
