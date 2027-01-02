"""The game itself, while you play in the editor: what hunts you, what you can search, the ways out, and what it was worth.
The rules are in hollowed.py, loot.py and trip.py; this joins them to Unreal. build_lantern_row.py puts the bodies in the level, hidden."""
import json
import math
import os
import random
import time

import unreal

import arrivals
import belt as B
import boss as BO
import bounty as BT
import carry
import contracts
import crowd
import dark
import factions as FA
import finds
import flock
import guns as G
import haul_screen
import hollowed as H
import hud_layout as HL
import kept
import lifts
import limp
import loop_layout as LL
import loot as L
import net
import loose
import perks as P
import quests as Q
import refill
import share
import things
import tuning as settings
import sound_map as SM
import stairs as ST
import trip as T
import versus
import words as WO

S, V, R, ML = unreal.GameplayStatics, unreal.Vector, unreal.Rotator, unreal.MathLibrary
ROOT = unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir())
MENU = kept.file(ROOT, "Menu.json")
UNDER = "LanternRow"
LOUD = {"Harpoon": 9., "Broomhandle": 65., "Harmonica": 65., "Revolver": 70., "Crank": 75., "Shotgun": 85., "Turret": 90., "Rifle": 95., "Volley": 120., "Musket": 110., "Derringer": 55., "Flintlock": 70., "Triple": 65., "Krag": 92., "Clockwork": 88.}   # how far each gun is heard, m
SHOPS = {"Surface": {"bandage": (.4, 16.3, .14), "pack": (25., -26.4, .14), "gun": (3.4, -12.2, .14)}}   # the counters at the apothecary and the outfitter
SOUNDS = ("Delver_Hurt", "Delver_Hurt_b", "Delver_Hurt_c", "Delver_Die", "Delver_Die_Far", "Shot_Far", "Blast_Far", "Hollow_Breath", "Hollow_Call", "Hollow_Hurt", "Hollow_Die", "Hollow_Strike", "Hollow_Wind", "Hollow_Roar", "Hollow_Crash", "Pad_0", "Pad_1", "Pad_2", "Thud_0", "Thud_1", "Hit_Glass", "Search_0", "Search_1", "Take", "Coins", "Bandage", "Heart", "Bell", "Winch", "Pant", "Stab", "Fuse", "Blast", "Drink", "Unlock", "Hit_Soft", "Hit_Stone", "Hit_Wood", "Hit_Metal", "Hit_Water", "Wade_In", "Trap_Set", "Trap_Snap", "Hurl", "Draw", "Clunk", "Ratchet", "Glass_0", "Glass_1", "Creak_0", "Creak_1", "Chain", "Crows",
          "Train_Lever", "Train_Whistle", "Train_Rumble", "Train_Chuff_0", "Train_Chuff_1", "Train_Brakes", "Train_Steam")
VOICES = ("Breath", "Roar", "Hurt", "Strike", "Wind", "Die", "Crash", "Keys", "Surface", "Swim", "Swell", "Burst")   # what each of the big ones can have of its own: Art/Sounds/Turnkey_Keys.wav and so on
COMING = {"room": ("Bell", "Winch", "Train_Steam"), "hoist": ("Bell", "Winch", "Chain"), "trap": ("Bell", "Winch", "Creak_0")}   # what is heard while each way out is on its way
GARGLE = .6, 20.                                                     # a Hollowed dies quietly: how loud, and from how many metres off it is nothing
FELT = 2.                                                              # losing this much health at once makes you cry out
DYING = 3.
FALLING = 5.                                                           # the same when you see yourself fall
#         how many of them there are in each part on an ordinary trip, not counting the big ones (boss.py). OLD is everything round Lantern Row above the tunnels. arrivals.py puts them somewhere different every time
OLD = "old"
USUAL = {OLD: 4, L.TUNNELS: 3, L.STATION: 2, L.EXCHANGE: 4, **{L.PART[n]: q[1] for n, q in L.RING.items()}}
ALWAYS = {L.PART["Robbers Cut"]: 2}                                    # it is the back way into the strongroom, so it is never empty
NOT_OLD = {L.TUNNELS, L.STATION, L.EXCHANGE, L.VAULT, *L.PART.values()}
SPRAY = (.24, .065, .018), 4.5, .75                                    # the cloud when the Surgeon's sacs burst: its colour, how big, how thick
OPEN = 1.35                                                            # how much farther off they see you in the Gardens, where there is nothing between you
SOUND = {}                                                             # the map of how sound travels, read once and kept until Unreal closes


def taken():
    """Which of the four requests you took on."""
    try:
        with open(MENU) as f:
            t = json.load(f)["taken"]
        return [bool(v) for v in t] if len(t) == 4 else [False] * 4
    except Exception:
        return [False] * 4


def sent():
    """Who you chose to send down."""
    try:
        with open(MENU) as f:
            return str(json.load(f)["who"])
    except Exception:
        return ""


def hand_in(met):
    """Takes the notes you have dealt with off your list."""
    try:
        with open(MENU) as f:
            kept = json.load(f)
        for i in met:
            kept["taken"][i] = False
        with open(MENU, "w") as f:
            json.dump(kept, f)
    except Exception:
        pass


class Fallen:
    """You, dead: the menu's body of whoever you sent down, limp, and the menu's camera on it."""
    BACK, UP, OUT, SEE = 2.7, .75, .7, 80.                             # m behind you and above your eyes, how many seconds it takes to draw back, and how wide it sees

    def __init__(self, loop, yaw):
        self.loop, self.t, self.body = loop, 0., None
        there = {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(loop.world, "Menu")}
        who = loop.trip.who
        i = list(T.HIRE).index(who) if who in T.HIRE else 0                 # (the menu shows a Scrapper as the first of them too)
        self.man, self.cam, self.lamp = (there.get(n) for n in ("Man%d" % i, "Camera", "Key%d" % i))
        self.ok = bool(self.man and self.cam)
        if not self.ok:
            return
        self.at, self.yaw = loop.feet(), yaw
        v = loop.pawn.get_velocity()
        self.going = v.x / 100., v.y / 100., v.z / 100.
        self.eye = self.at[0], self.at[1], self.at[2] + 1.6
        self.to = self.clearest()
        self.look = self.at[0], self.at[1], self.at[2] + 1.
        self.saw = self.cam.camera_component.get_editor_property("field_of_view")
        self.man.set_actor_location_and_rotation(V(self.at[0] * 100., self.at[1] * 100., self.at[2] * 100. + 4.), R(roll=0., pitch=0., yaw=yaw - 90.), False, True)
        self.man.set_actor_hidden_in_game(False)
        if self.lamp:                                                  # your own light has gone out, and it is dark down there
            self.lamp.set_actor_location(V(*[(e + (q - e) * .6) * 100. for e, q in zip(self.eye, self.to)]), False, True)
            self.lamp.set_actor_hidden_in_game(False)
        self.cam.camera_component.set_editor_property("field_of_view", self.SEE)
        self.film()
        loop.pc.set_view_target_with_blend(self.cam, 0.)

    def clearest(self):
        """Somewhere to see it from that isn't inside a wall: behind you if there is room."""
        best = None
        for turn in (180., 140., 220., 100., 260., 50., 310., 0.):
            a = math.radians(self.yaw + turn)
            to = self.eye[0] + math.cos(a) * self.BACK, self.eye[1] + math.sin(a) * self.BACK, self.eye[2] + self.UP
            hit = self.loop.line_to(self.eye, to)
            room = hit[3] / 100. / math.dist(self.eye, to) if hit else 1.
            if best is None or room > best[0] + .1:
                best = room, to
            if room >= 1.:
                break
        k = best[0] if best[0] >= 1. else max(0., best[0] - .12)
        return tuple(e + (q - e) * k for e, q in zip(self.eye, best[1]))

    def film(self):
        k = HL.smooth(min(1., .25 + self.t / self.OUT))
        at = tuple(e + (q - e) * k for e, q in zip(self.eye, self.to))
        self.cam.set_actor_location_and_rotation(V(*[q * 100. for q in at]), ML.make_rot_from_x(V(*[p - q for p, q in zip(self.look, at)])), False, True)

    def tick(self, dt):
        self.t += dt
        if self.body is None and self.t > .04:                         # (it has to have been drawn once, or physics takes hold of it in the wrong pose)
            self.body = limp.Limp(self.man, self.at, self.going, self.loop.blow or limp.blow((-math.cos(math.radians(self.yaw)), -math.sin(math.radians(self.yaw)), 0.), **limp.SLUMP))
        if self.body:
            self.body.tick(dt)
            if self.body.failed:
                raise RuntimeError("there is no physics in it")
            now = self.body.where()
            if math.dist(now, self.at) < 12.:
                self.look = tuple(a + (b - a) * min(1., dt * 5.) for a, b in zip(self.look, now))
        self.film()

    def close(self):
        self.man.set_actor_hidden_in_game(True)
        if self.lamp:
            self.lamp.set_actor_hidden_in_game(True)
        self.cam.camera_component.set_editor_property("field_of_view", self.saw)
        self.loop.pc.set_view_target_with_blend(self.loop.pawn, 0.)


class Loop:
    def __init__(self, world, pc, pawn, held, name, trip, match=None):
        """match: versus.Match, if you are playing with others."""
        self.world, self.pc, self.pawn, self.held, self.name, self.trip = world, pc, pawn, held, name, trip
        self.under = name == UNDER
        self.match = match if match and match.ready and self.under else None   # the Delve is theirs too
        self.share = share.Share(self, self.match) if self.match else None
        self.things = things.Things(self, self.match) if self.match else None   # lamps, glass, found weapons, the ways out (things.py)
        self.refill = refill.Refill(self, self.match) if self.match else None   # brings back what has been taken, broken and killed
        self.blame, self.stuck = None, None                            # blame: whose dynamite or trap has just hurt you, and which; stuck: where a trap has you by the leg, and for how long yet
        self.dry, self.left_it = None, False                           # dry: where you last stood out of the water; left_it: is what you had on you lying there already
        self.hunt, self.spots, self.ways, self.reading, self.steps = None, [], [], None, 0.
        self.prey, self.swimming, self.tired = H.Prey(), False, 0.     # tired: how worn out the river says you are, 0 to 1
        self.line, self.said, self.bar, self.found = None, 0., None, []    # what the prompt says, for how much longer; how full the bar is; things just found
        self.spot, self.search, self.binding, self.was, self.open, self.shut = None, 0., 0., {}, False, .7
        self.haul, self.hush, self.mouse, self.drawn = None, set(), (0., 0.), {}   # haul: what you have opened (haul_screen.py); drawn: which gun each of its pictures shows
        self.sound_was = trip.health                                   # your health when you last might have cried out
        self.hurt, self.beat, self.clock, self.dying, self.rung = 0., 0., 0., 0., 0.
        self.wind, self.pant = T.Wind(), 0.
        self.fast = 1.                                                 # how fast you run, against the usual
        self.nearest = []
        self.shadeless = set()                                         # whose bodies cast no shadow because they are some way off
        self.gone = set()                                              # whose bodies are put away because they are far off
        self.bodies, self.shapes, self.own, self.doing, self.busy, self.r = {}, {}, {}, {}, {}, random.Random()
        self.boss, self.warned = None, False
        self.scent, self.smelt, self.claims, self.told = BT.Scent(self.r), False, [], False   # what carrying the proof does; whether you know; where any proof lies that you haven't got; whether you have heard who there is a price on
        self.limp, self.left, self.blow, self.end = {}, None, None, None   # limp: the dead that physics has hold of; left: what the big one left to search; blow: what last hit you; end: your own body and the camera on it (Fallen)
        self.lifts, self.lift_from = None, .9                          # the cages that go up and down, and how high in one you are
        self.line_out, self.train, self.rumble, self.chuff, self.beats, self.seat, self.whole, self.waiting = None, None, 0., 0., 0, None, 100., None   # the way out that is a train, the train, when it is next heard, where you are standing in it, how you were when it left, where they wait for it
        self.chat, self.rumour = [a for a in S.get_all_actors_with_tag(world, "Chatters")], self.r.randrange(len(LL.RUMOURS))
        self.near = unreal.load_asset("/Game/Kit/Sounds/ATT_Near")
        self.page, self.goods, self.face, self.person = None, {}, None, None   # page: "guns", or the number of the quest somebody is telling you about; goods: things you were asked for, {quest: place}
        self.props = {int(str(a.get_editor_property("tags")[1])[5:]): a for a in S.get_all_actors_with_tag(world, "Quest")}
        self.jobs = contracts.Contracts(self, {int(str(a.get_editor_property("tags")[1])[4:]): a for a in S.get_all_actors_with_tag(world, "Clue")})
        self.people = {int(str(a.get_editor_property("tags")[1])[6:]): a for a in S.get_all_actors_with_tag(world, "People")}
        self.signs = {int(str(a.get_editor_property("tags")[1])[4:]): a for a in S.get_all_actors_with_tag(world, "Signs")}
        own = ["%s_%s" % (b.kind, w) for b in BO.ALL for w in VOICES]
        self.sounds = {n: unreal.load_asset("/Game/Kit/Sounds/" + n) for n in SOUNDS + tuple(n for n in own if os.path.exists(os.path.join(ROOT, "Art", "Sounds", n + ".wav")))}
        for a in S.get_all_actors_with_tag(world, "Hollowed"):
            a.set_actor_hidden_in_game(True)
            a.set_actor_enable_collision(False)
            t = [str(q) for q in a.get_editor_property("tags")]
            self.bodies[int(t[1][8:])] = (a, [unreal.load_asset(q) if q.startswith("/") else None for q in (t[3:10] + ["none"] * 7)[:7]] + [unreal.load_asset(q[6:]) for q in t if q.startswith("climb:")])   # idle, walk, run, strike, roar, die, search, then the stairs in the order of stairs.NAMES
            self.own[int(t[1][8:])] = {q[4:].split("=")[0]: unreal.load_asset(q.split("=")[1]) for q in t if q.startswith("own:")}
            self.shapes[int(t[1][8:])] = next((H.SHAPES[q[6:]] for q in t if q.startswith("shape:") and q[6:] in H.SHAPES), None)
        held.extra, held.hits, held.bangs, held.sorting, held.looting = self.card, self.bullet, [], False, False
        self.mending, self.notes, self.bag = False, [], None           # mending: it is the medkit, not a bandage
        try:
            import kitbag
            self.bag = kitbag.Bag(self)
        except Exception as why:
            unreal.log_error("The knife and the dynamite can't be used: %s" % why)
        held.full, held.landed, held.broke = False, None, None
        held.panes.tell = self.things and self.things.glass
        self.bug = None
        try:
            import parasite_play
            self.bug = parasite_play.Handler(self)
        except Exception as why:
            unreal.log_error("The parasite can't be used: %s" % why)
        held.only, self.gallery = None, None
        if not self.under:
            try:
                import gallery
                self.gallery = gallery.Gallery(self, {int(str(a.get_editor_property("tags")[1])[6:]): a for a in S.get_all_actors_with_tag(world, "Targets")}, S.get_all_actors_with_tag(world, "RangeLamp"), self.runner(world))
            except Exception as why:
                unreal.log_error("The targets in the shooting gallery don't work: %s" % why)
        self.dark = dark.Dark(self)
        self.sore, self.wants, self.mystic = 0., None, None            # sore: how long since you were last hurt; wants: a menu screen to open
        for a in S.get_all_actors_with_tag(world, "Mystic"):
            which = str(a.get_editor_property("tags")[1])
            if which == "MysticSign":
                self.mystic = a
        found = {}
        for a in S.get_all_actors_with_tag(world, "Loose"):
            a.set_actor_hidden_in_game(True)
            found.setdefault(str(a.get_editor_property("tags")[1]).rpartition("_")[0], []).append(a)
        self.loose, lying = loose.Loose(self, found), {}
        for a in S.get_all_actors_with_tag(world, "Find"):
            a.set_actor_hidden_in_game(True)
            lying.setdefault(str(a.get_editor_property("tags")[1])[5:].rpartition("_")[0], []).append(a)
        self.finds = finds.Finds(self, lying)
        held.health = 100
        if self.under:
            trip.begin(taken(), sent())
            self.wind = T.Wind(rest=P.WIND if trip.can("wind") else 1.)
            held.steady = trip.can("steady")
        held.tell = lambda: self.say(WO.PAIR, 3.)
        held.carry(trip.carrying if self.under else trip.kept["kit"])
        if self.under:
            if trip.scrap:
                held.guns["Rifle"]["spare"] = T.SCRAP_ROUNDS
            elif "pouches" in trip.perks:
                for n, q in held.guns.items():
                    q["spare"] = min(99, int(G.GUNS[n]["carry"] * FA.POUCHES) - G.GUNS[n]["holds"])   # (the display has room for two figures)
            self.ways = T.ways()
            self.call_out()
            self.cages()
            self.reading = self.read()
            self.say("Search homes and crates, then get out alive", 7.)
        else:
            trip.down = False
            self.reading = self.fetch()
            if any(Q.next_for(i, trip.kept["quests"]) is not None for i in range(len(Q.PEOPLE))):
                self.say("People here have work for you. Follow the red mark", 9.)

    # ---- small helpers
    def runner(self, world):
        """The Delver who runs about at the back of the shooting gallery, as gallery.Delver wants him, or None."""
        him, gun = S.get_all_actors_with_tag(world, "RangeDelver"), S.get_all_actors_with_tag(world, "RangeDelverGun")
        if not him:
            return None
        t = [str(q) for q in him[0].get_editor_property("tags")]
        moves = {q.split("=")[0]: unreal.load_asset(q.split("=")[1]) for q in t if "=/" in q}
        return him[0], gun[0] if gun else None, moves, "armed" in t

    def stand_at(self, a, at, yaw, roll=0., pitch=0.):
        a.set_actor_location_and_rotation(V(at[0] * 100., at[1] * 100., at[2] * 100.), R(roll=roll, pitch=pitch, yaw=yaw), False, True)

    def fetch(self):
        """Reads the map the Hollowed walk and hear by, a little at a time. It starts while you are still in the square, so it is ready when you get down."""
        if "map" not in SOUND:
            m = SM.SoundMap()
            yield from m.load(os.path.join(ROOT, "Content", "Data", "underground_sound.tsv"))
            yield from L.parts(m)
            SOUND["map"] = m

    def get_on(self, spare):
        """Some more of the reading, for this many seconds of this frame."""
        end = time.perf_counter() + spare
        while self.reading and time.perf_counter() < end:
            try:
                next(self.reading)
            except StopIteration:
                self.reading = None

    def read(self):
        """A generator, so the level doesn't freeze while it reads the map."""
        yield from self.fetch()
        m = SOUND["map"]
        m.lit = [True] * len(m.lamps)
        yield
        self.spots = L.spots(os.path.join(ROOT, "Art", "lantern_row.tsv"), m)
        both, r = bool(self.match), self.r
        while both and (self.clock < 1. or self.match.end.silent > .5) and self.clock < 6.:
            yield                                                      # the host may have said something about it while your map loaded
        if both:                                                       # everybody makes the same one out of the same seed
            delve, r = self.match.delve, random.Random(self.match.delve.seed)
            self.trip.kept["wanted"] = delve.boss
        L.fill(self.spots, [True] * 4 if both else self.trip.taken, r)
        B.scatter(self.spots, r)
        which = BO.choose(r, self.bodies, delve.first if both else self.trip.kept["wanted"])
        if which and (not both or delve.first == delve.boss):
            self.trip.kept["wanted"] = which.kind                      # (so the journal agrees, if this map hasn't got the other)
        hoard = BO.hoard(self.spots, r, which) if which else None
        yield
        self.goods, trails = yield from Q.hide(m, self.trip.kept["quests"], self.r)
        self.goods.update(self.jobs.place(m, trails, os.path.join(ROOT, "Art", "lantern_row.tsv")))
        for i in self.goods:
            self.show(i)
        yield from self.loose.place(m, delve.seed if both else None)
        yield from self.finds.place(m, self.spots, random.Random(delve.seed + 1) if both else self.r, hoard)
        if both:
            self.share.number(self.spots)
            hunt = flock.Shared(m, self, self.r.randrange(1 << 30), self.match, self.born)
            hunt.keen = lambda p: OPEN if L.place(*p) == L.OPEN_AIR else 1.
            which = BO.KINDS[delve.boss] if which and BO.KINDS[delve.boss].body in self.bodies else which   # (by now it may be another)
            self.which, self.hunt = which, hunt
            self.held.targets, self.held.landed, self.held.broke = self.hunt.all, self.dark.shot, lambda at: self.hunt.noise(at, 14.)
            at = delve.dead.get(which.body) if which else None
            if at:                                                     # somebody has had it already
                h = hunt.body(which.body, tuple(at))
                h.health, h.dead = 0., .1
                self.relic(h)
            self.things.begin()
            return
        hunt = H.Hunt(m, self, self.r.randrange(1 << 30))              # (nobody hunts until all of them are in their places)
        hunt.keen = lambda p: OPEN if L.place(*p) == L.OPEN_AIR else 1.
        parts = yield from L.parts(m)
        parts = {OLD: [n for k, some in parts.items() if k not in NOT_OLD for n in some], **parts}
        starts = yield from arrivals.spread([i for i in self.bodies if i not in L.BIG], USUAL, parts, m.at, self.feet(), self.r, ALWAYS)
        hunt.release(starts)
        self.hunt = hunt
        if which:
            self.boss = BO.wake_up(hunt, which)
            if self.open_to_say():
                self.say(which.word, 6.)
        for h in self.hunt.all:                                        # a model of your own can say how it is built
            h.shape = self.shapes.get(h.i) or h.shape
        self.held.targets, self.held.landed, self.held.broke = self.hunt.all, self.dark.shot, lambda at: self.hunt.noise(at, 14.)

    def born(self, h):
        """One of the Hollowed, or the big one, is down here now (flock.py)."""
        h.shape = self.shapes.get(h.i) or h.shape
        if h.boss and h is not self.boss:
            self.boss = h
            if h.alive and self.match.delve.boss == h.kind and h.i not in self.match.delve.dead and self.open_to_say():
                self.say(h.word, 6.)

    usual, not_old = USUAL, NOT_OLD                                    # (for refill.py)

    def wake(self, i):
        """The body of one that died is wanted for another."""
        body = self.limp.pop(i, None)
        if body:
            body.wake()
        for q in (self.doing, self.busy):
            q.pop(i, None)
        self.gone.discard(i)
        if i in self.bodies:
            self.bodies[i][0].set_actor_hidden_in_game(True)

    def another(self, which):
        """There is a new big one somewhere, and a price on it."""
        self.which, self.warned, self.left = which, False, None
        self.trip.kept["wanted"] = which.kind

    def people_it(self):
        """Puts the Hollowed down there, for everybody: you are the one who runs them (flock.py)."""
        m, hunt = SOUND["map"], self.hunt
        parts = yield from L.parts(m)
        parts = {OLD: [n for k, some in parts.items() if k not in NOT_OLD for n in some], **parts}
        at = {n: p for n, p, _ in arrivals.places()}
        clear = [p.at for p in hunt.crowd] + [at[n] for n in self.match.starts if n in at]
        starts = yield from arrivals.spread([i for i in self.bodies if i not in L.BIG], USUAL, parts, m.at, clear, self.r, ALWAYS)
        if hunt.bare:
            if self.which and self.which.body not in self.match.delve.dead:
                b = BO.wake_up(hunt, self.which)
                if b:
                    self.born(b)
            hunt.release(starts)

    def relic(self, h):
        """What the big one leaves, the same for everybody, once."""
        if self.spots is None or any(getattr(s, "key", None) == versus.BOSS for s in self.spots):
            return
        s = BO.remains(h.at, random.Random(self.match.delve.seed + 2), type(h))
        s.key = versus.BOSS
        self.spots.append(s)
        self.left = h, s
        if s.key in self.match.delve.spots:
            self.match.changed.add(s.key)

    def leave_all(self, at=None):
        """You are dead, and what you carried is there for whoever comes by. Once."""
        t = self.trip
        if not self.share or not self.share.on or self.left_it or not t.down:
            return
        self.left_it = True
        self.close()
        inside = [i for i in t.pack.items if not Q.FIRST <= i < B.FIRST] + [L.BANDAGE] * t.bandages + [B.FIRST + k for k, n in enumerate(t.belt) for _ in range(n)]
        if inside:
            at = at or self.feet()
            s = L.Spot("body", at, L.place(*at), 1.8, 4., inside)
            self.spots.append(s)
            self.share.new(s)
        self.finds.drop_all(tuple(at or self.feet()))

    def behind(self, dt, yaw):
        """The menu is up. With others about nothing waits for you, and the Hollowed may be yours to run for all of them. Returns how you left, if a lift you stood in has taken you."""
        if self.match and self.hunt and self.dying <= 0. and not self.trip.result and self.trip.health > 0.:
            self.clock += dt
            self.get_on(.003)
            self.share.tick()
            self.things.tick()
            out = self.leave(dt, False, False)
            self.hunted(dt, yaw, False, False)
            self.cry()
            return out

    def show(self, i):
        """Puts a thing you were asked for, or what somebody missing left behind, where it is this time."""
        clue, at = self.jobs.clue(i), self.goods[i]
        for a, on in ((self.props.get(i), not clue), (self.jobs.clues.get(i), clue)):
            if a:
                if on:
                    a.set_actor_location_and_rotation(V(at[0] * 100., at[1] * 100., (at[2] + (.01 if clue else Q.QUESTS[i].lift)) * 100.), R(roll=0., pitch=0., yaw=self.r.uniform(0., 360.)), False, True)
                a.set_actor_hidden_in_game(not on)

    def open_to_say(self):
        """Is there nothing on the screen that a line about what is in front of you would cover?"""
        return not self.said or self.line in LL.OPENERS

    def feet(self):
        p = self.pawn.get_actor_location()
        return p.x / 100., p.y / 100., (p.z - self.pawn.capsule_component.get_scaled_capsule_half_height()) / 100.

    def line_to(self, a, b):
        hit = unreal.SystemLibrary.line_trace_single(self.world, V(*[c * 100. for c in a]), V(*[c * 100. for c in b]), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [self.pawn], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        return h if h and h[0] else None

    def sees(self, a, b):
        return self.line_to(a, b) is None

    def floor(self, x, y, z):
        h = self.line_to((x, y, z + .8), (x, y, z - .9))
        return h[5].z / 100. if h else None

    def say(self, text, seconds=3.):
        self.line, self.said = text, seconds

    def play(self, name, volume=1., pitch=1.):
        if self.sounds.get(name):
            S.play_sound2d(self.world, self.sounds[name], volume * settings.now.loud, pitch)

    def play_at(self, name, at, volume=1., pitch=1.):
        """From where it is, so you can tell which way."""
        if self.sounds.get(name):
            S.play_sound_at_location(self.world, self.sounds[name], V(at[0] * 100., at[1] * 100., at[2] * 100. + 140.), R(), volume * settings.now.loud, pitch, 0., self.near)

    def carried(self, name, at, volume=1., pitch=1., far=None, own=None):
        """Something loud enough to be heard all over a district (carry.py). far: what it sounds like from the next one, if that is another recording. own: the recording itself, if it isn't one of self.sounds."""
        me = self.feet()
        loud, dull = carry.heard(at, me, self.under)
        s = self.sounds.get(far) if dull and far else None
        s = s or own or self.sounds.get(name)
        if s and loud * volume > .004:
            k = min(1., 2. / max(.1, math.dist(at, me)))               # from the right side of you, but near enough that distance isn't counted twice
            p = [m + (a - m) * k for m, a in zip(me, at)]
            S.play_sound_at_location(self.world, s, V(p[0] * 100., p[1] * 100., p[2] * 100. + 140.), R(), loud * volume * settings.now.loud, pitch, 0., self.near)

    def shot_heard(self, gun, at):
        """Somebody else has fired, there. (Your own gun is held.py's.)"""
        if LOUD.get(gun, 75.) < 20.:                                   # the harpoon only thumps
            self.play_at("Clunk", at, .8)
        else:
            self.carried("Shot_Far", at, 1., self.r.uniform(.97, 1.03), "Shot_Far", self.r.choice(self.held.sounds.get(G.GUNS[gun]["shot"]) or [None]))

    def delver_hit(self, at=None):
        """A Delver has been hit: you, or somebody else there. Only heard close by."""
        name, pitch = self.r.choice(("Delver_Hurt", "Delver_Hurt_b", "Delver_Hurt_c")), self.r.uniform(.96, 1.04)
        self.play(name, .8, pitch) if at is None else self.play_at(name, at, 1., pitch)

    def delver_dies(self, at=None):
        """A Delver has died: you, or somebody else there. It carries as far as a gun does, so that everyone knows."""
        self.play("Delver_Die", 1.) if at is None else self.carried("Delver_Die", at, 1., 1., "Delver_Die_Far")

    def cry(self):
        """Once a frame: cries out if something has just hurt you. Drowning takes too little at a time to count."""
        now, was = self.trip.health, self.sound_was
        self.sound_was = now
        if 0. < now < was - FELT:
            self.delver_hit()

    def pressed(self, name, down):
        hit = down and not self.was.get(name, True)                    # (a key already down when the level opens doesn't count)
        self.was[name] = down
        return hit

    # ---- every frame
    def tick(self, dt, down, yaw, sprint, crouch):
        """Returns None, "still" if you can't move, or how you left: "lift", "barge" or "dead"."""
        real, dt = min(dt, 1.), min(dt, .1)
        self.clock += dt
        self.said = max(0., self.said - dt)
        self.hurt = max(0., self.hurt - dt * 1.4)
        self.found = [[i, t - dt] for i, t in self.found if t > dt]
        self.bar = None
        t = self.trip
        t.tally.clock += dt if self.under else 0.
        self.gear()
        if self.dying > 0.:
            self.close()
            self.held.looting = False
            return self.die(dt)
        self.hush = {k for k in self.hush if down(k)}                  # keys that did something on a screen that has closed, until you let go
        if self.steer(dt, down, yaw):                                  # your hands and feet are somebody else's for now
            down = lambda *k: False
        use, heal, sort = down("E") and "E" not in self.hush, self.pressed("heal", down("H")), down("Tab") and "Tab" not in self.hush
        tap, shut = self.pressed("use", use), self.pressed("pack", sort)
        if self.haul:                                                  # the keys and the mouse are for that, except to walk
            self.sift(dt, down, tap, shut)
            tap = use = heal = False
            down = lambda *k: False
        elif shut and not t.result and not self.swimming:              # just your pack, what you brought, and the ground
            self.look_down()
            tap = use = heal = False
            down = lambda *k: False
        self.held.looting = bool(self.haul) or "LeftMouseButton" in self.hush
        if t.result:                                                   # how it went, until you press E
            self.shut -= dt
            if self.shut <= 0. and tap:
                t.result, self.open = None, False
                self.held.sorting = False
                if self.ready():
                    self.say(LL.TAUGHT, 8.)
            else:
                self.open = self.held.sorting = True
            tap = use = False
        else:
            self.open, self.held.sorting = False, bool(self.haul)
        v = self.pawn.get_velocity()
        speed = math.hypot(v.x, v.y)
        self.wind.tick(dt, self.swimming or sprint and speed > 380., speed > 20.)
        if self.swimming:                                              # the river has its own idea of how tired you are
            self.wind.left = min(self.wind.left, max(0., 100. * (1. - self.tired)))
        self.pant -= dt
        if self.wind.blown and self.pant <= 0.:                        # they can hear you get your breath back
            self.pant = 2.2
            self.play("Pant", .5, self.r.uniform(.95, 1.05))
            if self.hunt:
                self.hunt.noise(self.feet(), 9.)
        if self.pressed("journal", down("J")) and not self.open and (self.page is None or self.page == "journal"):
            self.page = None if self.page else "journal"
            self.play("Take", .4, 1.3)
        if self.page == "journal":
            if tap or sprint:
                self.page, tap, use = None, False, False
            self.notes = self.jotted()
        if self.bag and self.dying <= 0.:
            self.bag.tick(dt, down, yaw)
        if not self.under:
            self.get_on(.002)
            if self.held.order != t.kept["kit"]:                       # you changed it in the menu
                self.held.carry(t.kept["kit"])
            if self.page != "journal":
                self.square(tap, down)
            if self.gallery:
                self.gallery.tick(dt, self.feet())
            self.tint()
            return None
        self.get_on(.005)
        if self.share:
            self.share.tick()
            self.things.tick()
            self.hold_leg(dt)
        me = self.feet()                                               # the compass shows the three nearest ways out
        self.nearest = sorted((getattr(w, "mark", w.at) for w in self.ways), key=lambda p: math.dist(p, me))[:3]
        self.held.exit = [c * 100. for c in self.nearest[0]] if self.nearest else None
        out = self.leave(real if self.match else dt, tap, use)         # (the lifts keep the same time for everybody, however slowly this computer draws)
        if out:
            return out
        if self.bug and self.under and self.bug.pick_up(tap):
            tap = use = False
        self.bind(dt, heal, sprint, self.pressed("mend", down("Mend")) and len(self.held.order) < 3 and not self.open)
        if not self.finds.tick(tap) and not self.grab(tap) and not (self.bag and self.bag.lift(tap)):
            if not (self.hunt and self.jobs.tick(dt, use)):
                self.rummage(dt, use and not self.binding)
                if self.hunt:
                    self.dark.tick(tap)
        if self.hunt:
            self.hunted(dt, yaw, sprint, crouch)
        self.mend(dt)
        self.held.health = t.health
        self.tint()
        if t.health <= 0. and t.can("notyet") and not t.spared:
            t.spared, t.health, self.hurt = True, P.LEFT, 1.
            self.say("Not yet", 3.)
            self.play("Heart", 1.)
        self.cry()
        if t.health <= 0.:
            self.dying = DYING
            self.delver_dies()
            self.leave_all()
            self.topple(yaw)
            return "still"
        return None

    steering = property(lambda self: bool(self.bug) and self.bug.steering)

    def steer(self, dt, down, yaw):
        """Something small that you have let go of (parasite_play.py). True while you are in its head."""
        if not self.bug:
            return False
        try:
            return self.bug.tick(dt, lambda *k: down(*k) and not any(q in self.hush for q in k), self.mouse, yaw)
        except Exception as why:
            unreal.log_error("The parasite stopped: %s" % why)
            self.let_be()
            self.bug = None
            return False

    def let_be(self):
        """Into your own eyes again, whatever you were doing: the menu is about to open, or you are dead."""
        if self.steering:
            try:
                self.bug.back()
            except Exception as why:
                unreal.log_error("Your own eyes: %s" % why)
                self.bug.steering, self.held.only = False, None
                self.pc.set_view_target_with_blend(self.pawn, 0.)
                self.held.draw()

    def ready(self):
        """Could whoever goes down next learn something? Looked at once a second."""
        if self.clock > getattr(self, "asked", -9.) + 1.:
            self.asked, self.could = self.clock, self.trip.unspent(sent())
        return self.could

    def mend(self, dt):
        """Slow Mending."""
        t = self.trip
        self.sore = 0. if t.health < getattr(self, "well", 100.) - .01 or self.swimming else self.sore + dt
        if t.can("mends") and self.sore > P.MENDS_AFTER and 0. < t.health < P.MENDS_TO:
            t.health = min(P.MENDS_TO, t.health + P.MENDS * dt)
        self.well = t.health

    def gear(self):
        """What the colours you wear do for you. You can change them in the menu while you are in the square."""
        has = self.trip.perks
        self.held.who = list(T.HIRE).index(self.trip.who) if self.trip.who in T.HIRE else 0   # (a Scrapper looks like the first of them)
        self.held.dress(G.finish(self.held.who if self.trip.who in T.HIRE else None))
        self.wind.RUNS = T.Wind.RUNS * (FA.LUNGS if "lungs" in has else 1.)
        self.fast = FA.FEET if "feet" in has else 1.
        self.held.drill = FA.DRILL if "drill" in has else 1.
        self.prey.shade = FA.COAT if "coat" in has else 1.
        self.soft = FA.SOLES if "soles" in has else 1.
        self.hushed = FA.RAG if "rag" in has else 1.

    def did(self, what):
        """You have done something that a job may count. what(tally) writes it down. Says so if that finishes one."""
        t = self.trip
        if not self.under:
            return
        before = t.deeds()
        what(t.tally)
        if any(Q.QUESTS[i].deed[0] not in (FA.SILENT, FA.FAST) for i in t.deeds() if i not in before):
            self.say(LL.DEED, 5.)

    def die(self, dt):
        self.dying -= dt
        self.hurt = 1. if not self.end else self.hurt
        self.tint()
        dark = max(0., min(1., (DYING - self.dying) / 1.8))
        if self.end:                                                   # you see yourself go down, and then it goes dark
            dark = max(0., min(1., 1. - self.dying / 1.4))
            for h in self.hunt.all if self.hunt else ():               # those round you stop where they are
                if h.alive:
                    h.pace = h.wind = 0.
                self.stand(h, dt)
            try:
                self.end.tick(dt)
            except Exception as why:
                unreal.log_error("Your own body could not be shown falling: %s" % why)
                self.end.close()
                self.end, self.dying = None, min(self.dying, DYING)
        S.get_player_camera_manager(self.world, 0).set_manual_camera_fade(dark, unreal.LinearColor(.01, 0., 0., 1.), False)
        if self.dying <= 0.:
            self.trip.end("dead")
            return "dead"
        return "still"

    def topple(self, yaw):
        """Your own body goes limp where you stood, and you see it from behind. Without it, it only goes dark."""
        self.let_be()
        try:
            end = Fallen(self, yaw)
        except Exception as why:
            unreal.log_error("Your own body could not be shown falling: %s" % why)
            return
        if end.ok:
            self.end, self.dying = end, FALLING
            self.held.stow()

    def drowned(self):
        self.leave_all(self.dry)                                       # it washes up where you went in
        self.trip.end("drowned")

    def hunted(self, dt, yaw, sprint, crouch):
        """Tells them where you are and what you sounded like, then does whatever they did."""
        if self.match and self.hunt.bare and not self.reading:
            self.reading = self.people_it()
        if self.refill:
            self.refill.tick(dt)
        p, v = self.prey, self.pawn.get_velocity()
        speed = math.hypot(v.x, v.y)
        p.at, p.yaw, p.moving = self.feet(), math.radians(yaw), speed > 20.
        p.gait = SM.STILL if not p.moving else SM.CROUCH if crouch else SM.SPRINT if speed > 420. else SM.WALK
        p.lantern, p.hurt, p.gone, p.swims = self.held.lit, self.trip.health < 40., self.swimming, self.swimming
        p.light = self.hunt.map.light(p.at)
        self.dry = self.dry if self.swimming else p.at
        self.steps += speed * dt
        if self.steps > (190. if speed > 420. else 150. if speed > 200. else 105.):
            self.steps = 0.
            under = self.hunt.map.nearest(p.at)
            if under is not None:
                self.loose.step(p, under)
                self.hunt.noise(p.at, SM.step_carry(p.gait, self.hunt.map.under[under]) * (self.soft if p.gait != SM.SPRINT else 1.) + (self.trip.pack.rattle if p.gait != SM.CROUCH else 0.))
        for gun in self.held.bangs:
            self.hunt.noise(p.at, LOUD.get(gun, 75.) * self.hushed)
            self.loose.loud(p.at, LOUD.get(gun, 75.) * self.hushed)
            self.trip.tally.fired += 1
        self.held.bangs = []
        for what, at, who in self.hunt.tick(dt, p):
            if what == "die" and (not self.match or self.hunt.mine(who)):
                self.trip.count[1 if who.boss else 0] += 1
            if what == "die" and self.match:
                if who.i in self.hunt.late:                            # you killed it, and have only now been told
                    self.hunt.late.discard(who.i)
                    self.held.struck(True)
                    self.did(lambda t: setattr(t, "shot", t.shot + 1))
                    self.felled(who)
                elif who.boss:
                    self.relic(who)
            if what in ("strike", "ram"):
                self.trip.health = max(0., self.trip.health - (who.ram if what == "ram" else who.harm) * self.r.uniform(.85, 1.15) * (P.THICK if self.trip.can("thick") else 1.))
                self.hurt, self.binding = 1., 0.
                self.blow = limp.blow((p.at[0] - who.at[0], p.at[1] - who.at[1], 0.), **(limp.BLAST if what == "ram" else limp.HIT))
                self.held.push -= 14. if what == "ram" else 8. if who.boss else 4.
                self.play(self.voice(who, "Strike"), 1., self.r.uniform(.94, 1.06))
            elif what == "douse":
                self.hunt.map.lit[who] = True                          # (so that putting it out does something)
                self.dark.put(who, False)
                if self.herd:
                    self.dark.tell(who)
                self.play_at("Search_1", at, .7, .8)
            else:
                if what == "roar":                                     # everything for a long way round comes to see
                    self.hunt.noise(at, 70., who)
                    if not who.mind.angry and math.dist(at, p.at) < 60.:   # (you hear it from farther off, but not what it is)
                        self.say(who.awoke, 3.)
                if what in ("surface", "splash", "swim"):              # it is in the water
                    self.held.splash_at(at, (0., 0., 1.), .35 if what == "swim" else 3.)
                    if what != "swim":
                        self.hunt.noise(at, 30., who)
                if what == "burst":                                    # what was in its sacs goes everywhere
                    self.hunt.noise(at, 45., who)
                    for k in range(4):
                        a = math.tau * k / 4. + self.r.random()
                        self.held.puff_at((at[0] + .5 * math.cos(a), at[1] + .5 * math.sin(a), at[2] + .8 + .25 * k), (math.cos(a), math.sin(a), .4), SPRAY)
                if what == "die":
                    self.fell(who, at)
                    continue
                name = self.voice(who, {"tell": "wind", "splash": "surface"}.get(what, what).capitalize())
                self.play_at(name, at, {"breath": .7, "wind": .9, "roar": 1.6, "crash": 1.4, "surface": 1.3, "swim": .6, "splash": 1.1, "burst": 1.4}.get(what, 1.), self.r.uniform(.9, 1.08) * (.62 if who.boss and name[:7] == "Hollow_" and what not in ("roar", "crash") else 1.))
        if self.scent.tick(dt, self.trip.pack.items):                  # they can smell what you took off it
            self.hunt.summon(p.at, BT.REACH, None)
            self.play("Hollow_Breath", .6, .7)
            if not self.smelt or self.open_to_say():
                self.smelt = True
                self.say(WO.SMELL, 4.)
        b = self.boss
        if b and not self.warned and not b.awake and b.alive and math.dist(b.at, p.at) < b.wary and L.place(*p.at) in b.parts:
            self.warned = True
            self.say(b.near, 5.)
        self.shove(dt)
        self.loose.tick(dt, p)
        self.dark.look(p)
        self.dark.steps(dt)
        for h in self.hunt.all:
            self.stand(h, dt)

    def fell(self, who, at):
        """One of them has died. The big ones are heard as far as a Delver is; the others only gargle."""
        pitch = self.r.uniform(.9, 1.08)
        if who.boss:
            name = self.voice(who, "Die")
            self.carried(name, at, 1., pitch * (.62 if name == "Delver_Die" else 1.))
        else:
            self.play_at("Hollow_Die", at, GARGLE[0] * max(0., 1. - math.dist(at, self.feet()) / GARGLE[1]), pitch)

    def voice(self, who, what):
        """Which sound it makes: its own if it has one, or what they all share."""
        own = "%s_%s" % (who.kind, what) if who.boss else ""
        return own if self.sounds.get(own) else {"Hollow_Die": "Delver_Die", "Hollow_Surface": "Wade_In", "Hollow_Swim": "Hit_Water", "Hollow_Swell": "Hollow_Wind", "Hollow_Burst": "Hollow_Crash"}.get("Hollow_" + what, "Hollow_" + what)

    def shove(self, dt):
        """You can't stand inside one of them. A push, not a wall, so nobody gets stuck in a corner."""
        x, y, z = self.feet()
        for h in self.hunt.all:
            dx, dy, room = x - h.at[0], y - h.at[1], h.shape[2] + .38
            d = math.hypot(dx, dy)
            if h.alive and d < room and abs(z - h.at[2]) < 1.8 and h.act not in BO.UNDER + ("leap",):
                k = (room - d) * min(1., dt * 10.) * 100.
                dx, dy = (dx / d, dy / d) if d > .01 else (math.cos(h.yaw), math.sin(h.yaw))
                p = self.pawn.get_actor_location()
                self.pawn.set_actor_location(V(p.x + dx * k, p.y + dy * k, p.z), True, False)   # (stops at walls)

    def shade(self, h, a, off):
        """A body that moves has its shadow drawn again every frame for every lamp that reaches it, so only those near enough to matter cast one. off: how far away it is."""
        was = h.i not in self.shadeless
        on = crowd.casts(was, off, *(crowd.HUNTER if h.alive else crowd.CORPSE))
        c = getattr(a, "skeletal_mesh_component", None)
        if on != was and c:
            (self.shadeless.discard if on else self.shadeless.add)(h.i)
            c.set_cast_shadow(on)

    def stand(self, h, dt=0.):
        """Puts the body where it is, and has it walk, run or lie there."""
        if h.i not in self.bodies:
            return
        a, moves = self.bodies[h.i]
        off = math.dist(h.at, self.prey.at)
        away = off > H.UNSEEN                                          # nobody can see that far down there
        if away or h.i in self.gone:
            if away != (h.i in self.gone):
                (self.gone.add if away else self.gone.discard)(h.i)
                a.set_actor_hidden_in_game(away)
            if away:
                return
        self.shade(h, a, off)
        if h.dead > 1. and self.doing.get(h.i) == "down":
            return
        if h.i in self.limp:
            self.lie(h, dt)
            return
        lift = 0. if moves[0] else 90.                                 # the plain stand-in has its middle at its middle, not its feet
        x, y, z = (c * 100. for c in h.at)
        if h.i not in self.doing:
            a.set_actor_hidden_in_game(False)
            self.doing[h.i] = None
        if not h.alive and moves[0] and self.doing[h.i] not in ("dying", "limp") and self.go_limp(h, a):
            return
        if not h.alive and moves[5]:                                   # without physics, a bought body falls by itself, so leave it upright and let it
            if self.doing[h.i] != "dying":
                self.doing[h.i] = "dying"
                a.set_actor_location_and_rotation(V(x, y, z), R(roll=0., pitch=0., yaw=math.degrees(h.yaw) - 90.), False, True)
                a.skeletal_mesh_component.play_animation(moves[5], False)
                a.skeletal_mesh_component.set_play_rate(1.)
            return
        if not h.alive:                                                # a stand-in goes over backwards
            k = HL.smooth(min(1., h.dead / .7)) * math.pi / 2.
            f, c, s = (math.cos(h.yaw), math.sin(h.yaw)), math.cos(k), math.sin(k)
            up, ahead = V(-f[0] * s, -f[1] * s, c), V(f[0] * c, f[1] * c, s)
            a.set_actor_location_and_rotation(V(x, y, z + lift * c + 12. * s), ML.make_rot_from_yz(ahead, up), False, True)
            if moves[0] and self.doing[h.i] != "down":
                a.skeletal_mesh_component.set_play_rate(0.)
            if h.dead > 1. or not moves[0]:
                self.doing[h.i] = "down"
            return
        lean = {"charge": -.38, "tell": .2, "dazed": -.5, "roar": .12, "leap": -.7, "dive": -1.1, "under": -1.4}.get(h.act, .15 if h.boss and h.wind > 0. else 0.)
        if lean and (not moves[4] or h.act in ("leap", "dive", "under")):                                      # a stand-in with no roar of its own shows what it is about by how it leans
            f, c, s = (math.cos(h.yaw), math.sin(h.yaw)), math.cos(lean), math.sin(lean)
            a.set_actor_location_and_rotation(V(x, y, z + lift * c), ML.make_rot_from_yz(V(f[0] * c, f[1] * c, s), V(-f[0] * s, -f[1] * s, c)), False, True)
        else:
            a.set_actor_location_and_rotation(V(x, y, z + lift), R(roll=0., pitch=0., yaw=math.degrees(h.yaw) - 90.), False, True)   # the model faces its own +Y
        if not moves[0]:
            return
        film = h.film.get(h.act)
        if film and self.own.get(h.i, {}).get(film):                   # one move from beginning to end, whatever it does meanwhile
            if self.doing[h.i] != film:
                self.doing[h.i], self.busy[h.i] = film, 0.
                a.skeletal_mesh_component.play_animation(self.own[h.i][film], False)
                a.skeletal_mesh_component.set_play_rate(1.)
            return
        do = 2 if h.act == "under" and moves[2] else 0 if h.pace < .12 else 1 if h.pace < 3. or not moves[2] else 2
        c = a.skeletal_mesh_component
        once = 3 if h.wind > 0. else 4 if h.act in ("roar", "tell", "rise", "swell") else None
        if once and moves[once] and self.doing[h.i] != once:
            self.doing[h.i], self.busy[h.i] = once, self.clock + (1.3 if h.boss else .9)
            c.play_animation(moves[once], False)
            c.set_play_rate(1.)
        if self.busy.get(h.i, 0.) > self.clock and h.act not in ("charge", "dazed", "under"):
            return
        do = 6 if not do and h.mind.mood == H.SEARCH and moves[6] else do
        do = do if moves[do] else 0
        if h.feet.climb is not None and len(moves) == 7 + len(ST.NAMES) and moves[7 + h.feet.climb]:
            do = 7 + h.feet.climb
        fresh = self.doing[h.i] != do
        if fresh:
            self.doing[h.i] = do
            c.play_animation(moves[do], True)
        if do >= 7:                                                    # wound on by the steps it has passed, so its feet come down on them
            c.set_play_rate(0.)
            c.set_position(h.feet.phase, False)
            return
        if fresh and do in (1, 2) and len(moves) > 7:                  # goes on from the same foot
            c.set_position(h.feet.phase * ST.BEAT[h.heavy][do - 1], False)
        c.set_play_rate(.8 if h.act == "under" else ST.rate(h.pace / h.size, do == 2) if do in (1, 2) else .7 if do == 0 else 1.)

    def go_limp(self, h, a):
        """Lets physics have the body of one that has just died. Returns False if it can't, and then it falls the old way."""
        self.doing[h.i] = "limp"                                       # (tried once)
        x, y, z = h.at
        me, way = self.prey.at, (math.cos(h.yaw), math.sin(h.yaw))
        try:
            a.set_actor_location_and_rotation(V(x * 100., y * 100., z * 100. + 4.), R(roll=0., pitch=0., yaw=math.degrees(h.yaw) - 90.), False, True)   # (a little up, so that its feet don't start inside the floor)
            self.limp[h.i] = limp.Limp(a, h.at, (way[0] * h.pace, way[1] * h.pace, 0.), getattr(h, "blow", None) or limp.blow((x - me[0], y - me[1], 0.), **limp.SLUMP), h.boss)
            return True
        except Exception as why:
            unreal.log_error("A body could not go limp: %s" % why)
            return False

    def lie(self, h, dt):
        body = self.limp[h.i]
        try:
            looked = body.tick(dt)
        except Exception as why:
            unreal.log_error("A body stopped being limp: %s" % why)
            looked, body.failed = False, True
        if body.failed:                                                # back to falling by its own move
            del self.limp[h.i]
            return
        if looked and self.left and self.left[0] is h:                 # what the big one left stays with its body, unless that has gone where you can't follow
            x, y, z = body.was
            z = self.floor(x, y, z)
            if z is not None and abs(z - body.at[2]) < 1.2 and math.dist((x, y), body.at[:2]) < 6.:
                h.at = self.left[1].at = (x, y, z)

    def bullet(self, b, h, at, metres):
        """held.py says a bullet went into one of them."""
        if hasattr(h, "shot_by"):                                      # another player (mates.py)
            h.shot_by(b, at, metres)
            return
        if self.gallery and h in self.gallery.all:
            self.gallery.hit(b, h, at, metres)
            return
        gun = G.GUNS[b.name]
        if self.match and hasattr(h, "foe"):
            h.foe = self.feet()                                        # which side of it you are on, not whoever it is after
        h.blow = limp.shot(getattr(b, "v", None) or [p - q for p, q in zip(h.at, self.prey.at)], G.share(gun), H.part(h.shape, at[2] - h.at[2]) > 1.)
        dead = self.hunt.hurt(h, h.shot(gun, metres, at[2] - h.at[2], getattr(b, "power", 1.), getattr(b, "shot", None)) * (FA.HOT if h.boss and "hot" in self.trip.perks else 1.))
        self.held.struck(dead)
        if dead:
            self.say("", 0.)
            self.did(lambda t: setattr(t, "shot", t.shot + 1))
            self.felled(h)

    def felled(self, h):
        """The big one leaves something behind."""
        if h.boss:
            self.did(lambda t: setattr(t, "big", t.big + 1))
        if h.boss and self.match:
            self.relic(h)
            self.say(h.killed, 6.)
        elif h.boss and self.spots is not None:
            self.spots.append(BO.remains(h.at, self.r, type(h)))
            self.left = h, self.spots[-1]
            self.say(h.killed, 6.)

    # ---- what you can do
    herd = property(lambda self: self.hunt if getattr(self.hunt, "runs", True) else None)   # for what happens of itself, on everybody's computer: only whoever runs the Hollowed tells them

    def others(self):
        """Where the other players are who are down here and alive."""
        return [s.at for s in self.match.others().values() if s.flags & net.DOWN and not s.flags & net.DEAD] if self.match else ()

    def rang(self, w):
        """You have called a way out, or are on your way up in it."""
        if self.things:
            self.things.way(w)

    def hold_leg(self, dt):
        if self.stuck:
            (x, y), left = self.stuck
            p = self.pawn.get_actor_location()
            self.pawn.set_actor_location(V(p.x + (x * 100. - p.x) * .25, p.y + (y * 100. - p.y) * .25, p.z), False, True)
            self.stuck = ((x, y), left - dt) if left > dt else None

    def leave(self, dt, tap, use):
        me = self.feet()
        for w in self.ways:
            if w.name == "tunnel":
                if self.climb(w, dt, use):
                    hand_in(self.trip.end("out")["met"])
                    return w.name
                continue
            if w is self.line_out:
                if self.railway(w, dt, tap):
                    hand_in(self.trip.end("out")["met"])
                    return w.name
                continue
            if isinstance(w, T.Lift):
                if self.lifting(w, dt, tap):
                    hand_in(self.trip.end("out")["met"])
                    return w.name
                continue
            lines = LL.PROMPTS[LL.PROMPTS.index(LL.CALLS[w.name]):][:4]
            by = w.by(me)
            if w.state == "idle" and by and not self.swimming:
                if tap and w.call():
                    self.rang(w)
                    self.held.touch((w.at[0], w.at[1], w.at[2] + 1.2))
                    self.rung = 0.
                    tap = False
                    self.say(lines[1], 5.)
                elif not self.said:
                    self.say(lines[0], .05)
            if w.state == "coming":                                    # it is slow, and it is loud
                self.rung -= dt
                if by:
                    self.bar = 1. - w.left / w.COMES
                if self.rung <= 0.:
                    self.rung = 4.
                    for sound in COMING.get(w.name, ("Bell", "Winch")):
                        self.play_at(sound, w.at)
                    if self.herd:
                        self.hunt.noise(w.at, w.loud)
            said = w.tick(dt, me)
            if w.state == "open" and w.aboard:
                self.bar = w.aboard / w.board
            if said == "out":
                r = self.trip.end("out")
                hand_in(r["met"])
                return w.name
            if said:
                self.say(lines[2 if said == "here" else 3], 6.)
                self.play_at("Bell", w.at, 1., .8)
        return None

    # ---- the lifts
    def cages(self):
        """Finds the cages, if this map has them."""
        try:
            self.lifts = lifts.Lifts(self.world, unreal, [w for w in self.ways if isinstance(w, T.Lift)])
        except Exception as why:                                       # they still take you up, only you can't see them
            unreal.log_error("The lifts can't be seen: %s" % why)

    def lifting(self, w, dt, tap):
        """Ringing for one, getting in, the count, and the ride up its shaft. Returns True when it has carried you out."""
        me, lines = self.feet(), LL.PROMPTS[LL.PROMPTS.index(LL.CALLS[w.name]):][:4]
        by = w.by(me)
        if w.state == "idle" and by and not self.swimming:
            if tap and w.call():
                self.rang(w)
                self.rung = 0.
                self.say(lines[1], 5.)
            elif not self.said:
                self.say(lines[0], .05)
        before = w.count
        said = w.tick(dt, me, self.others())
        h = self.lifts.tick(w) if self.lifts else lifts.height(w.state, w.left, w.LEAVES)
        if w.state in ("coming", "leaving"):                           # it is slow, and it is loud
            self.rung -= dt
            if by and w.state == "coming":
                self.bar = 1. - w.left / w.COMES
            if self.rung <= 0.:
                self.rung = 4.
                for sound in COMING.get(w.name, ("Bell", "Winch"))[w.riding:]:   # no bell on the way up
                    self.play_at(sound, me if w.riding else w.at)
                if self.herd:
                    self.hunt.noise(w.at, w.loud)
        if w.state == "open" and w.aboard:
            self.bar = w.aboard / w.board
            self.say(LL.GOING[-w.count], .1)
            if w.count != before or w.aboard <= dt:
                self.play_at("Ratchet", w.at, .8)
        elif self.line in LL.GOING and not w.riding and by:            # you got out again
            self.say(lines[2], 2.)
        if said == "here":
            self.say(lines[2], 6.)
            self.play_at("Bell", w.at, 1., .8)
            self.play_at("Clunk", w.at)
        elif said == "gone":
            self.say(lines[3], 6.)
            self.play_at("Bell", w.at, 1., .8)
        elif said == "leaving":
            self.rang(w)
            self.say("", 0.)
            self.rung = 1.2
            self.play_at("Bell", w.at, 1., .8)
            self.play_at("Clunk", w.at)
            p = self.pawn.get_actor_location()
            self.seat, self.whole = [p.x, p.y, p.z], self.trip.health
            self.lift_from = p.z / 100. - w.at[2]                      # the middle of you, above the ground
            try:                                                       # you can look about and shoot, but your feet stay where they are
                self.pawn.get_editor_property("character_movement").disable_movement()
            except Exception:
                pass
        elif said == "out":
            return True
        if w.riding and h is not None:
            rest = lifts.CARS[w.name][2] + .90
            self.lift_from = max(min(rest, self.lift_from), self.lift_from - 3. * dt)   # you left in the middle of a jump
            self.seat[2] = (w.at[2] + h + self.lift_from) * 100.
            self.pawn.set_actor_location(V(*self.seat), False, True)
            self.trip.health = self.whole
            dark = 1. - (w.left - (w.LEAVES - w.RIDE)) / lifts.FADE
            S.get_player_camera_manager(self.world, 0).set_manual_camera_fade(max(0., min(1., dark)), unreal.LinearColor(0., 0., 0., 1.), False)
        return False

    # ---- the train
    def call_out(self):
        """Finds the train, if this map has one that moves."""
        self.line_out = next((w for w in self.ways if isinstance(w, T.Train)), None)
        if not self.line_out:
            return
        try:
            import train
            self.train = train.Train(self.world, unreal)
            self.line_out.inside = getattr(self.train, "inside", None) or self.line_out.by
        except Exception as why:                                       # it still comes for you, only you can't see it
            self.train = None
            unreal.log_error("The train can't be seen: %s" % why)

    def afar(self, name, at, reach, volume=1., pitch=1.):
        """Heard a long way down a tunnel: from the right side of you, and quieter with distance, but never lost the way a sound in the open is."""
        me = self.feet()
        d = math.dist(at, me)
        if d < reach and self.sounds.get(name):
            k = min(1., 6. / max(.1, d))
            self.play_at(name, [m + (a - m) * k for m, a in zip(me, at)], volume * (1. - d / reach) ** 1.5, pitch)

    def platform(self, w):
        """Where to wait for it, clear of the track."""
        if self.waiting is None:
            m, line = self.hunt.map, getattr(self.train, "line", None)
            track = [line.place(line.stop + s)[0] for s in range(-40, 41)] if line else []
            near = [m.at[n] for n in m.main_list if math.dist(m.at[n], w.at) < 9. and abs(m.at[n][2] - w.at[2]) < .4]
            self.waiting = [p for p in near if all(math.dist(p[:2], q[:2]) > 2.1 for q in track)]
        return self.waiting

    def railway(self, w, dt, tap):
        """Calling it, hearing it, being in it or in front of it. Returns True when it has carried you out."""
        me, lines, n = self.feet(), LL.TRAIN, self.train
        if n:
            n.tick(w, dt)
        front = n.front if n else w.at
        if w.can_call(me) and not self.swimming:
            if tap and w.call():
                self.rang(w)
                self.say(lines[1], 6.)
                self.play_at("Train_Lever", w.signal)
                if self.hunt:
                    self.hunt.noise(w.signal, w.LEVER)
            elif self.open_to_say():
                self.say(lines[0], .05)
        said, heard = w.tick(dt, me)
        for what, far in heard:
            if what == "steam":
                self.afar("Train_Steam", front, 90.)
            elif what == "brakes":
                self.afar("Train_Brakes", front, 200.)
            else:
                self.afar("Train_Whistle", front, 600. if what == "answer" else 400., .6 if what == "answer" else 1., .94 if what == "answer" else 1.)
            if what == "warning" and not w.aboard and math.dist(me, w.at) < 60.:
                self.say(lines[4], 4.)
            if far and self.herd:
                self.hunt.summon(w.at, far, self.platform(w))
        speed = n.speed if n else 0.
        if w.state in ("coming", "leaving"):                           # the rails sing long before you see it
            self.rumble, self.chuff = self.rumble - dt, self.chuff - dt * max(3., speed)
            if self.rumble <= 0.:
                self.rumble = 1.5
                self.afar("Train_Rumble", front, 260.)
            if self.chuff <= 0.:
                self.chuff, self.beats = 2.4, self.beats + 1           # so many metres to a beat
                self.afar("Train_Chuff_%d" % (self.beats % 2), front, 170., 1. if w.state == "leaving" else .7, self.r.uniform(.97, 1.03))
        if w.state == "open" and w.aboard:
            self.bar = 1. - w.left / w.WAITS
            if not self.said or self.line in lines:
                self.say(lines[5], .1)
        if said == "here":
            self.say(lines[2], 6.)
        elif said == "leaving":
            self.say("" if w.riding else lines[3], 0. if w.riding else 5.)
            if w.riding:
                p = self.pawn.get_actor_location()
                self.seat, self.whole = [p.x, p.y, p.z], self.trip.health
        elif said == "out":
            return True
        if w.riding:                                                   # you can look about and shoot, but not get off
            if n:
                self.seat[0] += n.moved[0] * 100.
                self.seat[1] += n.moved[1] * 100.
            self.pawn.set_actor_location(V(*self.seat), False, True)
            self.trip.health = self.whole
            dark = max(0., (w.LEAVES - w.left - 3.) / (w.RIDE - 3.))
            S.get_player_camera_manager(self.world, 0).set_manual_camera_fade(min(1., dark), unreal.LinearColor(0., 0., 0., 1.), False)
        elif n and speed > .8:
            if n.hits(*me):
                self.trip.health, self.hurt = 0., 1.
                self.blow = limp.blow((*n.moved, 0.), **limp.TRAIN)
            for h in self.hunt.all if self.herd else ():
                if not h.alive or not n.hits(*h.at):
                    continue
                h.blow = limp.blow((*n.moved, 0.), **limp.TRAIN)
                if self.hunt.hurt(h, 9999.):
                    self.felled(h)
        return False

    def climb(self, w, dt, use):
        """The grate and the ladder. Returns True when you are out."""
        t = self.trip
        by = w.by(self.feet()) and not (self.swimming or self.binding or self.open)
        key = t.belt[B.KEY] > 0
        before = w.done
        did = w.work(dt, by and use, key)
        if not by:
            return False
        self.spot = None
        if did == "out":
            return True
        if did == "open":
            if key:
                t.belt[B.KEY] -= 1
            self.play("Unlock" if key else "Hollow_Crash", .8)
            self.say("The grate is open", 2.5)
            if self.things:
                self.things.grate()
            if self.hunt:
                self.hunt.noise(w.at, w.QUIET if key else w.LOUD * 1.3)
        elif use:
            self.bar = w.done / (w.CLIMB if w.open else w.KEY if key else w.FORCE)
            self.say("Climbing" if w.open else "Unlocking it" if key else "Forcing the grate", .1)
            if int(before / 1.6) != int(w.done / 1.6) or not before:
                self.play("Pad_1" if w.open else "Unlock" if key else "Chain", .7, .8)
                if self.hunt:
                    self.hunt.noise(w.at, w.QUIET if w.open or key else w.LOUD)
        elif self.open_to_say():
            self.say("E   Climb out" if w.open else "E   Unlock the grate" if key else "E   Force the grate. A key would be quieter", .05)
        return False

    def bind(self, dt, heal, sprint, mend):
        t = self.trip
        if (heal or mend) and not self.binding:
            self.mending = mend
            if t.health >= 100.:
                self.say("You are not hurt")
            elif mend and not t.belt[B.MEDKIT]:
                self.say("You have no medkit")
            elif not mend and not t.bandages:
                self.say("You have no bandages")
            else:
                self.binding = .001
                self.play("Bandage", .7)
        if self.binding:
            self.binding = 0. if sprint or self.swimming else self.binding + dt
            takes = (B.MEDKIT_TIME if self.mending else T.HEAL_TIME) * (P.BINDER if t.can("binder") else 1.)
            self.bar = self.binding / takes
            self.say("Using the medkit" if self.mending else "Bandaging", .1)
            if self.binding >= takes:
                self.binding = 0.
                t.mend() if self.mending else t.heal()
        elif t.health < 60. and t.bandages and not self.said:
            self.say("H   Bandage yourself", .05)

    def beside(self):
        """What you are standing next to and facing that hasn't been searched, or None."""
        x, y, z = self.feet()
        yaw, best = math.radians(self.pc.get_control_rotation().yaw), None
        for s in self.spots:
            dx, dy = s.at[0] - x, s.at[1] - y
            if s.done or abs(dx) > 2. or abs(dy) > 2. or not -1.1 < s.at[2] - z < 1.4:
                continue
            d = math.hypot(dx, dy)
            facing = (dx * math.cos(yaw) + dy * math.sin(yaw)) / max(.3, d)
            if d < 1.9 and (facing > .45 or d < .5) and (best is None or d - facing < best[0]):
                best = (d - facing, s)
        return best and best[1]

    def rummage(self, dt, use):
        s = None if self.swimming else self.beside()
        if s is not self.spot:
            if self.share and not self.haul:
                self.share.free()
            self.spot, self.search = s, 0.
        if not s:
            return
        if self.share and self.share.busy(s):
            self.search = 0.
            if not self.said or self.line in LL.OPENERS:
                self.say(WO.BUSY, .05)
            return
        if self.share and not use and self.share.asked and not self.haul:                # you have let go of it
            self.share.free()
        if s.locked:
            self.unlock(s, dt, use)
            return
        if getattr(s, "seen", False):                                  # you know what is in it
            if use:
                if not self.share or self.share.mine(s):
                    self.look_in(s)
            elif not self.said or self.line in LL.OPENERS:
                self.say(LL.AGAIN, .05)
            return
        if not use:
            self.search = 0.
            if not self.said or self.line in LL.OPENERS:   # (the opening line gives way to the first thing you can do)
                self.say("E   Search the " + s.kind, .05)
            return
        if self.search < 0.:                                           # just finished with it: let go of E first
            return
        before = self.search
        yours = not self.share or self.share.mine(s)
        self.held.touch((s.at[0], s.at[1], s.at[2] + .55), True)
        self.search += dt * (P.HANDS if self.trip.can("hands") else 1.)
        self.bar = min(1., self.search / s.seconds)
        if int(before / .9) != int(self.search / .9) or not before:    # you can be heard doing it
            self.play("Search_%d" % self.r.randrange(2), .6, self.r.uniform(.9, 1.1))
            if self.hunt:
                self.hunt.noise(s.at, s.loud * (P.QUIET if self.trip.can("quiet") else 1.))
        if self.search < s.seconds or not yours:
            return
        if s.kind != L.LEFT:                                           # (what you put down yourself teaches you nothing)
            self.trip.count[2] += 1
        if not s.inside:
            self.search, s.done = -1., True
            if self.share:
                self.share.tell(s)
            self.say("Nothing in it", 2.)
            return
        self.look_in(s)

    def look_in(self, s):
        """What is in it on one side and what you carry on the other. Nothing waits for you while you choose."""
        s.seen, self.search, self.said = True, 0., 0.
        self.haul, self.stood, self.fit = haul_screen.Screen(s, self.trip, self.dropped()), self.feet(), self.trip.health
        self.haul.guns = self.armed()
        self.hush |= {"E", "LeftMouseButton"}
        self.play("Take", .5, 1.2)

    def look_down(self):
        """Your pack on its own: what is on the ground here is on the left. Up top there is only what you mean to take down."""
        here = self.dropped()
        self.page = None
        self.haul, self.stood, self.fit = haul_screen.Screen(here, self.trip, here, not self.under), self.feet(), self.trip.health
        self.haul.guns = self.armed()
        if not self.under:
            self.haul.taken = taken()
        self.hush |= {"E", "LeftMouseButton"}
        self.play("Take", .4, 1.3)

    def armed(self):
        """The guns you have with you: [(name, rounds in it, rounds over)]."""
        t = self.trip
        names = (getattr(t, "carrying", None) or t.kit) if self.under else t.kept["kit"]
        return [(n, self.held.guns[n]["loaded"], self.held.guns[n]["spare"]) for n in names if n in self.held.guns]

    def dropped(self):
        """The things on the ground where you stand. An empty place isn't kept until something is put there."""
        me = self.feet()
        here = min((s for s in self.spots if s.kind == L.LEFT and not (self.share and self.share.busy(s)) and math.dist(s.at, me) < 1.5), key=lambda s: math.dist(s.at, me), default=None)
        return here or L.Spot(L.LEFT, me, 0, .6, 2., [])

    def sift(self, dt, down, everything, shut):
        """While it is open. Walking off, being hit or falling in the river closes it as well as Tab, and what you left stays there."""
        h, had = self.haul, len(BT.proofs(self.trip.pack.items))
        if not h.grab:
            alone, h.ground = self.alone, self.dropped()
            if alone:                                                  # you can walk about with only your pack open
                h.box = h.ground
        number = next((i for i, k in enumerate(NUMBERS) if self.pressed("sift" + k, down(k))), None)
        press, wait = down("LeftMouseButton") and "LeftMouseButton" not in self.hush, False
        if self.share and self.under:
            if not self.alone and self.share.busy(h.box):              # somebody else has it, after all
                self.close()
                return
            wait = not self.share.mine(h.box if h.ground is h.box or not self.share.mine(h.box) else h.ground)
        if wait:                                                       # (a moment, until the host says that it's yours)
            press, number, everything = False, None, False
        did = h.tick(dt, self.mouse, press, number, everything)
        h.guns = self.armed()
        if h.ground.inside and h.ground not in self.spots:
            self.spots.append(h.ground)
            if self.share:
                self.share.new(h.ground)
        if self.share and did:
            self.share.tell(h.box)
            self.share.tell(h.ground)
        if h.ground in self.spots and h.ground is not h.box or self.alone:
            h.ground.done = not h.ground.inside
        if did:
            self.play("Dry" if did == "full" else "Take", .4 if did == "full" else .7, .8 if did in ("put", "dropped") else self.r.uniform(.95, 1.05))
        if did == "dropped":
            self.say(WO.LEFT if len(BT.proofs(self.trip.pack.items)) < had else "You left it behind", 2.)
        gone = not self.alone and (everything and not h.box.inside or math.dist(self.feet(), self.stood) > 1.2)
        if shut or gone or self.swimming or self.under and self.trip.health < self.fit:
            self.close()

    alone = property(lambda self: bool(self.haul) and self.haul.only)

    def close(self):
        if self.haul:
            self.haul.box.done = not self.haul.box.inside
            if self.share:
                self.share.tell(self.haul.box)
                self.share.free()
            self.haul = None
            self.hush |= {"E", "Tab", "LeftMouseButton"}

    def unlock(self, s, dt, use):
        """The best things are locked away. A key opens one lock and stays in it."""
        key = self.trip.belt[B.KEY] > 0
        if not key and not self.trip.can("picks"):
            if not self.said or self.line in LL.OPENERS:
                self.say("It's locked, and you have no key", .05)
            return
        if not use:
            self.search = 0.
            if not self.said or self.line in LL.OPENERS:
                self.say("E   Unlock the " + s.kind if key else "E   Pick the lock", .05)
            return
        if self.search < 0.:
            return
        self.held.touch((s.at[0], s.at[1], s.at[2] + .7), True)
        before, takes = self.search, B.LOCK_TIME if key else P.PICK_TIME
        self.search += dt
        self.bar = min(1., self.search / takes)
        self.say("Unlocking it" if key else "Picking the lock", .1)
        if not key and (int(before / 1.4) != int(self.search / 1.4) or not before):
            self.play("Unlock", .35, 1.3)
            if self.hunt:
                self.hunt.noise(s.at, P.PICK_LOUD)
        if self.search >= takes:
            if key:
                self.trip.belt[B.KEY] -= 1
            s.locked = False
            if self.share:
                self.share.tell(s)
            self.search = -1.                         # let go of E, then search it
            self.play("Unlock", .8)
            if self.hunt:
                self.hunt.noise(s.at, B.LOCK_LOUD)

    def jotted(self):
        """What the journal says: which lines of loop_layout.NOTES. The price on the big one comes first."""
        k, pack, out = self.trip.kept["quests"], self.trip.pack.items if self.under else [], []
        who = self.trip.kept["wanted"]
        out.append(LL.BOUNTIES + 3 * BT.KINDS.index(who) + (2 if BT.proof(who) in pack else 1 if self.boss and not self.boss.alive else 0))
        for i, state in enumerate(k):
            if state in (Q.ASKED, Q.FOUND):
                have = i in self.trip.deeds() if Q.QUESTS[i].deed else pack.count(Q.FIRST + i) >= Q.QUESTS[i].many
                known = self.jobs.notes().get(i)
                out.append(3 * i + 2 if state == Q.FOUND else 3 * i + 1 if have else LL.NOTES.index((Q.QUESTS[i].thing, known)) if known else 3 * i)
        for i, on in enumerate(self.trip.taken if self.under else taken()):
            if on:
                item, many = L.REQUESTS[i][:2]
                out.append(3 * len(Q.QUESTS) + 2 * i + (pack.count(item) >= many))
        return (out if len(out) > 1 else out + [len(LL.NOTES) - 1])[:LL.ROWS]

    def grab(self, tap):
        """The thing somebody asked you for, when you are standing over it."""
        me = self.feet()
        i = next((i for i, at in self.goods.items() if math.hypot(at[0] - me[0], at[1] - me[1]) < 1.7 and abs(at[2] - me[2]) < 1.2), None)
        if i is None or self.swimming:
            return False
        self.spot = None
        if not tap:
            if not self.said or self.line in LL.OPENERS:
                self.say("E   Look at what they left" if self.jobs.clue(i) else LL.TAKE[i], .05)
        elif self.jobs.clue(i):
            self.jobs.read(i)
        elif self.trip.pack.add(Q.FIRST + i):
            self.held.touch((self.goods[i][0], self.goods[i][1], self.goods[i][2] + .2))
            del self.goods[i]
            if i in self.props and not Q.QUESTS[i].trail:              # (a body stays where it is)
                self.props[i].set_actor_hidden_in_game(True)
            self.found = [[Q.FIRST + i, 4.5]] + self.found[:LL.FOUND - 1]
            self.play("Take", .9, .9)
            if self.hunt:
                self.hunt.noise(me, 4. + 10. * Q.QUESTS[i].rattle)
        else:
            self.say("Your pack is full. Open it and press a number to leave something", 5.)
        return True

    def square(self, tap, down):
        """Up top: the shops, and the people who want things fetched."""
        t, me = self.trip, self.feet()
        near = lambda at, far: math.hypot(at[0] - me[0], at[1] - me[1]) < far and abs(at[2] - me[2]) < 1.5
        who = next((i for i, p in enumerate(Q.PEOPLE) if near(p[1], 2.3)), None)
        for i, a in self.people.items():                               # they turn to you when you come up to them
            at = Q.PEOPLE[i][1]
            if near(at, 6.):
                a.set_actor_rotation(R(roll=0., pitch=0., yaw=math.degrees(math.atan2(me[1] - at[1], me[0] - at[0])) - 90.), True)
        eye = self.pawn.get_actor_location()
        for i, a in self.signs.items():                                # the mark over each head turns to face you
            q = Q.next_for(i, t.kept["quests"])
            a.set_actor_hidden_in_game(q is None or t.kept["quests"][q] == Q.ASKED)
            x, y, _ = Q.PEOPLE[i][1]
            a.set_actor_location_and_rotation(V(x * 100., y * 100., 225. + 5. * math.sin(self.clock * 2.)), ML.make_rot_from_xz(V(x * 100. - eye.x, y * 100. - eye.y, 0.), V(0., 0., 1.)), False, True)
        if self.page is not None:
            if who != self.person or self.person is None and self.counter() != self.page:
                self.page = None                                       # you walked off
            elif self.page in SHOPS["Surface"]:
                self.buy(down)
                if tap:
                    self.page = None
            elif tap:
                i, state = self.page, t.kept["quests"][self.page]
                self.page = None
                if state == Q.NOT:
                    t.agree(i)
                    self.play("Take", .6)
                elif state == Q.FOUND:
                    t.hand_over(i)
                    self.play("Coins", .9)
            self.held.sorting = self.page is not None or bool(t.result) or bool(self.haul)
            return
        self.person = who
        if not self.told and self.clock > 1. and not self.said and not t.result:   # once each time you come up, when nobody else is talking
            self.told = True
            self.say(BO.KINDS[t.kept["wanted"]].word, 8.)
        seer = near(Q.MYSTIC, 2.6)
        if self.mystic:                                                # a mark over the mystic too, while whoever goes down next could learn something
            x, y, _ = Q.MYSTIC
            self.mystic.set_actor_hidden_in_game(not self.ready())
            self.mystic.set_actor_location_and_rotation(V(x * 100., y * 100., 225. + 5. * math.sin(self.clock * 2.)), ML.make_rot_from_xz(V(x * 100. - eye.x, y * 100. - eye.y, 0.), V(0., 0., 1.)), False, True)
        if seer and who is None:
            if tap:
                self.wants = "perks"                                   # init_unreal.py opens the menu there
            elif not self.said or self.line in LL.GREETINGS:
                self.say(LL.SEER, .05)
        elif who is not None:
            i = Q.next_for(who, t.kept["quests"])
            if i is None:
                if not self.said:
                    self.say("Nothing more to ask of you just now", .05)
            elif tap:
                self.page = i
            elif not self.said or self.line in LL.GREETINGS:
                self.say(LL.TALK[who], .05)
        elif tap and not self.counter() and self.chatting():
            self.rumour = (self.rumour + 1) % len(LL.RUMOURS)
            self.say(LL.RUMOURS[self.rumour], 6.)
        elif tap and self.counter():
            self.page = self.counter()
            for k in KEYS:                                             # a number already held down doesn't buy anything
                self.was["buy" + k] = True
        self.held.sorting = self.page is not None or bool(t.result) or bool(self.haul)

    def chatting(self):
        """Are you standing by one of the people who only want to talk?"""
        me = self.pawn.get_actor_location()
        return any(math.hypot(a.get_actor_location().x - me.x, a.get_actor_location().y - me.y) < 210. for a in self.chat)

    def buy(self, down):
        t = self.trip
        for k, n in zip(KEYS, T.SOLD if self.page == "gun" else self.shelf()):
            if self.pressed("buy" + k, down(k)):
                if self.page != "gun":
                    said = t.buy("bandage") if n == 0 else t.buy("pack") if n in (3, 4, 5) else t.buy_belt({1: B.MEDKIT, 2: B.TONIC, 6: B.DYNAMITE, 7: B.KEY, 8: B.SPEAR, 9: B.CANE, 10: B.TRAP, 11: B.MACHETE, 12: B.RAPIER, 13: B.PARASITE}[n])
                    if said in ("bought", "traded"):
                        self.play("Coins", .8)
                    self.say({"bought": "Bought", "traded": WO.TRADED, "poor": "You can't afford that", "full": "They have nothing bigger than your pack" if n == 5 else "You can't carry any more of those"}[said], 2.5)
                    continue
                said = t.buy_gun(n)
                if said == "bought":
                    self.play("Coins", .8)
                self.say({"bought": "Bought. Choose what you carry under Loadout in the menu, M", "poor": "You can't afford that", "full": "You already have one"}[said], 3.)

    def mark(self):
        """Where the red mark on the compass points, or None: a thing you were asked for within 45 m, or somebody up top you have business with."""
        me, k = self.feet(), self.trip.kept["quests"]
        if self.under:
            at = [p for p in list(self.goods.values()) + self.unclaimed() + (self.jobs.left if self.jobs.short() else []) if math.dist(p, me) < 45.] + [p for p in self.carriers() if math.dist(p, me) < BT.CARRIED]
        else:
            says = [(i, Q.next_for(i, k)) for i in range(len(Q.PEOPLE))]
            says = [(k[q] != Q.FOUND, Q.PEOPLE[i][1]) for i, q in says if q is not None and k[q] != Q.ASKED]
            at = [p for later, p in says if later == min(s[0] for s in says)]   # whoever you owe something comes first
        return min(at, key=lambda p: math.dist(p, me)) if at else None

    def carriers(self):
        """Where anybody of another team is who has the proof on them."""
        m = self.match
        return [s.at for n, s in m.others().items() if s.flags & net.PROOF and s.flags & net.DOWN and not s.flags & net.DEAD and not m.friend(n)] if m and not m.ended else []

    def unclaimed(self):
        """Where the proof is, if the big one is dead and you haven't got it on you. Looked for twice a second."""
        if (self.match or self.boss and not self.boss.alive) and self.clock > getattr(self, "looked", -9.) + .5:
            self.looked = self.clock
            self.claims = [s.at for s in self.spots if BT.proofs(s.inside)]   # (in a match it may be on somebody who died)
        return self.claims

    def shelf(self):
        """What the apothecary or the outfitter has out, as lines of loop_layout.GOODS."""
        if self.page == "bandage":
            return [0, 1, 2]
        bigger = self.trip.bigger()
        return [5 if not bigger else 3 if bigger[1] == 40 else 4, 6, 7, 8, 11, 9, 12, 10, 13]

    def counter(self):
        me = self.feet()
        return next((k for k, at in SHOPS.get(self.name, {}).items() if math.hypot(at[0] - me[0], at[1] - me[1]) < 2.8 and abs(at[2] - me[2]) < 1.5), None)

    # ---- the screen
    def tint(self):
        """Red at the edges when you are hit, and beating when you are nearly dead."""
        low = max(0., 1. - self.trip.health / 40.) if self.under else 0.
        if low and not self.dying:
            self.beat -= 1. / 60.
            if self.clock - getattr(self, "beaten", -9.) > 1.15 - .4 * low:
                self.beaten = self.clock
                self.play("Heart", .25 + .5 * low)
        self.red = max(self.hurt, low * (.55 + .25 * math.sin(self.clock * 6.)))
        ink = self.held.ink.get("Hurt")
        if ink and self.red > .01:
            ink.set_scalar_parameter_value("Faint", float(self.red))
        if not self.under and (not self.said or self.line in LL.GREETINGS and self.counter()) and not self.trip.result and self.page is None:
            at = self.counter()
            if not at and not self.said and self.person is None and self.chatting():
                self.say("E   Ask what they have heard", .05)
            if at:
                self.say({"gun": "E   Look at the guns", "bandage": "E   See what the apothecary has", "pack": "E   See what the outfitter has"}[at], .05)
        self.count()

    def count(self):
        """Works out once a frame what the panel's rows and numbers say."""
        t, r = self.trip, self.trip.result
        self.rows = r["rows"] if r else []
        self.total = (r["paid"] if r["how"] == "out" else sum(L.WORTH[i] * n for i, n in r["rows"])) if r else t.pack.worth
        self.figures = {**LL.digits("Sum", self.total), **LL.digits("Purse", t.kept["money"])}
        if self.clock >= self.noted or self.page is not None:          # a few times a second is often enough for these
            self.noted = self.clock + .3
            self.jobs_now = [i for i in self.jotted() if i != len(LL.NOTES) - 1][:LL.JOBS]
            self.team = self.mates_now()

    noted, jobs_now, team, company = 0., [], [], None                # jobs_now: what is written down the right of the screen; team: who is listed at the left; company: the match you are in, above ground too (init_unreal.py says)

    def mates_now(self):
        """The others in your team, in order: (their number, name, which face, how they are: a line of LL.HOW, health from 0 to 1 or None)."""
        m, out = self.company, []
        if not m or m.ended or not m.ready:
            return out
        there = m.others()
        for who in sorted(n for n in m.roster if n != m.me and m.friend(n)):
            s = there.get(who)
            if s is None:                                              # no news of them yet
                out.append((who, m.called(who), 0, 0, None))
                continue
            how = 3 if s.flags & net.DEAD else 0 if not s.flags & net.DOWN else 2 if s.flags & net.PROOF else 1
            health = getattr(s, "health", None)
            out.append((who, m.called(who), s.look % len(LL.FACES), how, None if health is None or how in (0, 3) else max(0., min(1., health / 100.))))
        return out[:LL.MATES]

    def room_for_two(self):
        """The blade moves over for the cartridges of a second pistol."""
        return (-LL.SECOND if self.held and self.held.left.name else 0.), 0.

    def boxes(self):
        """Which of the things on your belt are shown, in the order of LL.BELT: they close up, so there are no gaps."""
        have = self.trip.belt if self.under else self.trip.kept["belt"]
        return [i for i, k in enumerate(LL.WORN) if have[k] > 0]

    def closed(self, i):
        """How far along the i-th thing on your belt moves, to close up."""
        return LL.BOX_X(sum(k < i for k in self.boxes())) - LL.BOX_X(i), 0.

    def bare(self):
        """Is there nothing open over the view?"""
        return not self.open and not self.haul and self.page is None

    def card(self, n):
        """What one of loop_layout's cards shows, with the keys where you have put them."""
        if n in ("PromptKey", "FootKey"):
            on, cell, size, shift = self.plain_card("Prompt" if n == "PromptKey" else "Foot")
        else:
            on, cell, size, shift = self.plain_card(n)
        if not on or n not in ("Prompt", "PromptKey", "Foot", "FootKey"):
            return on, cell, size, shift
        pic, lines, wide, high = ("Prompts", LL.PROMPTS, .700, .038) if n.startswith("Prompt") else ("Subs", LL.SUBS, .640, .036)
        i = int(round(cell[1] * len(lines)))
        w = LL.words(pic, i, wide)
        if n.endswith("Key"):
            if not w:
                return False, cell, size, shift
            return True, LL.row(settings.ORDER.index(settings.key(lines[i][0])), len(settings.ORDER)), None, (shift[0] + w[3] - .060 - .010, 0.)
        return (True, w[0], (w[1], high), (shift[0] + w[2], 0.)) if w else (on, cell, size, shift)

    def plain_card(self, n):
        """What one of loop_layout's cards shows: (whether it shows at all, slice of its picture, size or None, shift)."""
        cell, size, shift, on = (0., 0., 1., 1.), None, (0., 0.), False
        t, r, i = self.trip, self.trip.result, int(n[-1]) if n[-1].isdigit() else 0
        if not hasattr(self, "figures"):
            return False, cell, size, shift
        if n.startswith("Haul"):
            if not self.haul:
                return False, cell, size, shift
            if n.startswith("HaulCap"):
                return True, LL.row(settings.ORDER.index(settings.key(LL.HAUL_DOES[i][0])), len(settings.ORDER)), size, shift
            if n.startswith("HaulGun") and i < len(self.haul.guns) and n in self.held.ink:
                gun = self.haul.guns[i][0]
                if self.drawn.get(n) != gun:
                    self.drawn[n] = gun
                    self.held.ink[n].set_texture_parameter_value("Picture", self.held.picture(gun))
            return self.haul.card(n)
        if n == "Hurt":
            on = self.red > .01
        elif n in ("Wind", "WindBack"):
            on = True
            if n == "Wind":
                k = max(.001, self.wind.left / 100.)
                size, shift = (LL.WIND[0] * k, LL.WIND[1]), (-LL.WIND[0] / 2 * (1. - k), 0.)
        elif n == "Prompt":
            on = self.said > 0. and self.line in LL.PROMPTS and not self.open and not self.haul and (self.page is None or self.page in SHOPS["Surface"])
            cell = LL.row(LL.PROMPTS.index(self.line), len(LL.PROMPTS)) if on else cell
        elif n in ("Bar", "BarBack"):
            on = self.bar is not None and not self.open
            if n == "Bar" and on:
                k = max(.001, min(1., self.bar))
                size, shift = (.240 * k, .008), (-.120 * (1. - k), 0.)
        elif n == "Eye":
            on, cell = self.under and self.hunt is not None and not self.open, LL.row(self.dark.eye, 3)
        elif n.startswith("Cap"):
            name = LL.CAPS[i][0]
            have = t.belt if self.under else t.kept["belt"]
            uses = {"Throw": B.DYNAMITE, "Mend": B.MEDKIT, "Drink": B.TONIC, "Trap": B.TRAP, "Parasite": B.PARASITE}
            on = name not in uses or have[uses[name]] > 0
            if name in uses:
                shift = self.closed(LL.WORN.index(uses[name]))
            elif name == "V":
                shift = self.room_for_two()
            elif name == "J":                                          # under the last of the things you were asked for
                on, shift = self.bare(), (0., LL.JOB_Y(len(self.jobs_now)) + LL.JOB[1] / 2 - LL.CAP[1] / 2)
            cell = LL.row(settings.ORDER.index(settings.key(name)), len(settings.ORDER))
        elif n == "HintKey":
            on, cell = self.held.dry, LL.row(settings.ORDER.index(settings.key("R")), len(settings.ORDER))
        elif n.startswith("Boss"):
            b = self.boss
            on = bool(b and b.awake and not self.open and not self.haul and self.page is None and math.dist(b.at, self.feet()) < 60.)
            if n == "BossName":
                cell = LL.row(LL.TITLES.index(b.name if b else BO.NAME), len(LL.TITLES))
            elif n == "BossBar" and on:
                k = max(.001, b.health / b.full)
                size, cell, shift = (.480 * k, .009), (0., 0., k, 1.), (-.240 * (1. - k), 0.)
        elif n in ("Exit2", "Exit3"):
            on = self.under and i <= len(self.nearest)
            if on:
                at, me = self.nearest[i - 1], self.feet()
                shift = (HL.exit_mark(self.pc.get_control_rotation().yaw, at[0] - me[0], at[1] - me[1]), 0.)
        elif n == "Colours":
            on = bool(t.kept["colours"]) and not self.open
            cell = LL.row(FA.IDS.index(t.kept["colours"]), len(FA.IDS)) if on else cell
        elif n == "Mark":
            at, me = self.mark(), self.feet()
            on = at is not None
            if on:
                shift = (HL.exit_mark(self.pc.get_control_rotation().yaw, at[0] - me[0], at[1] - me[1]), 0.)
        elif self.page is not None and not self.open and n in ("Plain", "Title", "Sub", "Foot", "Talk") + PAGE:
            shop, notes, on = self.page in SHOPS["Surface"], self.page == "journal", True
            guns = shop or notes
            lines = [] if not shop else [2 * G.ORDER.index(n) + (n in t.kept["guns"]) for n in T.SOLD] if self.page == "gun" else [2 * len(G.ORDER) + j for j in self.shelf()]
            if n == "Title":
                cell = LL.row({"gun": 4, "bandage": 5 + len(Q.PEOPLE), "pack": 6 + len(Q.PEOPLE), "journal": 7 + len(Q.PEOPLE)}[self.page] if guns else 5 + self.person, len(LL.TITLES))
            elif n == "Sub":
                on, cell = guns, LL.row(13 if notes else 7 if self.page == "gun" else 11, len(LL.SUBS))
            elif n == "Foot":
                cell = LL.row(12 if notes else 10 if guns else (8, 6, 9)[min(2, t.kept["quests"][self.page])], len(LL.SUBS))
            elif n == "Talk":
                on = not guns
                if on:
                    cell = LL.row(min(2, t.kept["quests"][self.page]), 3)
                    if self.face != self.page and "Talk" in self.held.ink:
                        self.face = self.page
                        self.held.ink["Talk"].set_texture_parameter_value("Picture", unreal.load_asset("/Game/Kit/Hud/T_Hud_Talk_%d" % self.page))
            elif n != "Plain":
                on = (notes and i < len(self.notes)) if n.startswith("Note") else i < len(lines)
                if on:
                    cell = LL.row(self.notes[i], len(LL.NOTES)) if n.startswith("Note") else HL.digit(i + 1) if n.startswith("Key") else LL.row(lines[i], 2 * len(G.ORDER) + len(LL.GOODS))
                    if n.startswith("Key") and shop:
                        shift = (0., LL.ware_y(i) - LL._y(i))
        elif n in LL.BELT or n.startswith("BeltN"):
            have = t.belt if self.under else t.kept["belt"]
            have = have[LL.WORN[i if n.startswith("BeltN") else LL.BELT.index(n)]]
            on, cell = have > 0, HL.digit(have) if n.startswith("BeltN") else cell
            shift = self.closed(i if n.startswith("BeltN") else LL.BELT.index(n))
        elif n in LL.SHELF:
            on, shift = True, self.room_for_two()
            if n == "Knife" and n in self.held.ink:                    # or whatever you have to swing instead of it
                b = B.blade(t.belt if self.under else t.kept["belt"]).name
                if self.drawn.get(n) != b:
                    self.drawn[n] = b
                    self.held.ink[n].set_texture_parameter_value("Picture", unreal.load_asset("/Game/Kit/Hud/T_Hud_" + ("Knife" if b == "Knife" else "Blade_" + b)))
        elif n.startswith("Job"):
            on = i < len(self.jobs_now) and self.bare()
            cell = LL.row(self.jobs_now[i], len(LL.NOTES)) if on else cell
        elif n.startswith("Mate"):
            on = i < len(self.team) and self.bare()
            if on:
                who, name, face, how, life = self.team[i]
                if n.startswith("MateFace"):
                    cell = LL.row(face + len(LL.FACES) * (how == 3), 2 * len(LL.FACES))
                elif n.startswith("MateHow"):
                    cell = LL.row(how, len(LL.HOW))
                elif n.startswith("MateName"):
                    cell = LL.called(name, who, LL.MATES if how == 3 else i)
                else:
                    on = life is not None
                    if on and n.startswith("MateLife"):
                        k = max(.001, life)
                        cell, size, shift = (0., 0., k, 1.), (.120 * k, .006), (-.060 * (1. - k), 0.)
        elif n in ("Bandages", "BandagesN"):
            on, cell = True, HL.digit(t.bandages if self.under else t.kept["bandages"]) if n[-1] == "N" else cell
        elif n in self.figures:
            on = self.figures[n] is not None and (self.open if n.startswith("Sum") else self.open or not self.under or self.alone)
            cell = HL.digit(self.figures[n] or 0)
        elif n == "Purse":
            on = self.open or not self.under or self.alone
        elif n.startswith("Found"):
            on = i < len(self.found) and not self.open
            cell = LL.row(self.found[i][0], len(LL.ITEMS)) if on else cell
        elif self.open:                                                # the panel: your pack, or how the trip went
            if n == "Panel":
                on = True
            elif n == "Title":
                on, cell = True, LL.row({"out": 1, "dead": 2, "drowned": 3}[r["how"]] if r else 0, len(LL.TITLES))
            elif n == "Sub":
                on, cell = True, LL.row((LL.PAID if r.get("bounty") else 1 if r["how"] == "out" else 2) if r else 0, len(LL.SUBS))
            elif n == "SumWord":
                on, cell = True, LL.row((4 if r["how"] == "out" else 5) if r else 3, len(LL.SUBS))
            elif n == "Foot":
                on, cell = bool(r), LL.row(6, len(LL.SUBS))
            elif n in ("Room", "RoomBack"):
                on = not r
                if n == "Room" and on:
                    k = max(.001, min(1., t.pack.used / t.pack.room))
                    size, shift = (.400 * k, .010), (-.200 * (1. - k), 0.)
            elif n.startswith("Row"):
                on = i < len(self.rows)
                cell = LL.row(self.rows[i][0], len(LL.ITEMS)) if on else cell
            elif n.startswith("Key"):
                on, cell = i < len(self.rows) and not r, HL.digit(i + 1)
            elif n.startswith("Count"):
                on = i < len(self.rows) and self.rows[i][1] > 1
                cell = HL.digit(min(9, self.rows[i][1])) if on else cell
            elif n.startswith("Want"):
                on = bool((r["taken"] if r else getattr(t, "taken", [False] * 4))[i])
                item, many = L.REQUESTS[i][:2]
                got = i in r["met"] if r else t.pack.items.count(item) >= many
                cell = LL.row(2 * i + got, 2 * len(LL.WANTS))
        return on, cell, size, shift


NUMBERS = ("One", "Two", "Three", "Four", "Five", "Six", "Seven", "Eight", "Nine")
PAGE = tuple(k % i for i in range(LL.ROWS) for k in ("Key%d", "Ware%d", "Note%d")) + ("Key%d" % LL.ROWS, "Ware%d" % LL.ROWS)
KEYS = NUMBERS + ("Zero",)                                             # in a shop


def missing(loop):
    """What ought to be in this map and isn't, in words, or None."""
    if loop.under:
        return None if loop.bodies else "nothing is hunting you, because the Hollowed are missing from this map"
    if len(loop.people) < len(Q.PEOPLE):
        return "%d of the %d people are missing from the square" % (len(Q.PEOPLE) - len(loop.people), len(Q.PEOPLE))
    if any(a.actor_has_tag("Post") for a in loop.people.values()):
        return "Unreal's mannequins aren't in this project, so the people are plain posts. In the Content Drawer: Add, Add Feature or Content Pack, Third Person. Then rebuild"
    return None
