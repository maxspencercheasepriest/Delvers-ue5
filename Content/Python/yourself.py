"""Your own body while you play: what you see when you look down, the shadow you throw with your gun in your hands, and your left hand going out to what you touch.
The arithmetic is in stride.py. build_lantern_row.py calls put_down; held.py runs You. If any of it fails you are back to a pair of hands, and Saved/LanternRow-error.txt says why.

There are two of you. The one you see has no head, and no forearms where the ones on the gun begin. It throws its own shadow. The other is only the head,
and is never seen: it is there so that your shadow has one."""
import math

import unreal

import guns as G
import stride as ST
import tuning as settings

S, V, R = unreal.GameplayStatics, unreal.Vector, unreal.Rotator
WHO = 3                                                                # as many as the menu has, in the order of bodies.DELVERS
WRISTS = ST.WRISTS
LONG = 8.                                                              # seconds something may take to be drawn before it is written down
OUT, BACK, TOUCH = .22, .26, .30                                       # seconds for your hand to go out, to come back, and how long it stays for a tap


def put_down(spawn, bodies, kit):
    """Both of you for each of the menu's three, and the hand, parked out of sight. kit is build_lantern_row itself."""
    away = unreal.Vector(0, 0, -3000)
    a = spawn(unreal.StaticMeshActor, away, None, "Self_Reach", "You")
    a.set_editor_property("tags", ["KitBuilt", "Reach", "Self"])
    a.set_editor_property("hidden", True)
    c = a.static_mesh_component
    c.set_mobility(unreal.ComponentMobility.MOVABLE)
    c.set_static_mesh(unreal.EditorAssetLibrary.load_asset(kit.KIT + "/Meshes/SM_Hand_Reach"))
    kit.ghost(c)
    a.set_actor_scale3d(unreal.Vector(kit.SCALE, kit.SCALE, kit.SCALE))
    for i, look in enumerate(bodies.DELVERS[:WHO]):
        who = bodies.body(look)
        if not who:
            continue
        for kind in ("Body", "Shade"):
            a = spawn(unreal.StaticMeshActor, away, None, "Self_%s%d" % (kind, i), "You")
            a.set_editor_property("tags", ["KitBuilt", "%s%d" % (kind, i), "Self"])
            a.static_mesh_component.set_mobility(unreal.ComponentMobility.MOVABLE)
            a.set_editor_property("hidden", True)
            kit.ghost(a.static_mesh_component)
            c = poseable(a)
            c.set_mobility(unreal.ComponentMobility.MOVABLE)
            c.set_skinned_asset_and_update(who[0])
            for k in range(c.get_num_materials() if who[1] else 0):
                c.set_material(k, who[1])
            kit.ghost(c)
            c.set_editor_property("cast_shadow", False)                # told to while you play
            c.set_editor_property("cast_hidden_shadow", kind == "Shade")
            c.set_editor_property("bounds_scale", 1.6)                 # it was measured standing up straight
            c.set_editor_property("visibility_based_anim_tick_option", unreal.VisibilityBasedAnimTickOption.ALWAYS_TICK_POSE_AND_REFRESH_BONES)


def poseable(actor):
    """A body whose every bone can be put where we like, on an actor that has none."""
    ed = unreal.get_engine_subsystem(unreal.SubobjectDataSubsystem)
    of = ed.k2_gather_subobject_data_for_instance(actor)
    got = ed.add_new_subobject(unreal.AddNewSubobjectParams(parent_handle=of[0], new_class=unreal.PoseableMeshComponent))
    c = actor.get_component_by_class(unreal.PoseableMeshComponent)
    if not c:
        raise RuntimeError("Unreal would not make a body that can be posed: %s" % (got[1] if isinstance(got, tuple) else got,))
    return c


class You:
    def __init__(self, held):
        self.held, self.parts, self.size = held, {str(a.get_editor_property("tags")[1]): a for a in S.get_all_actors_with_tag(held.world, "Self")}, held.sizes
        self.who, self.legs, self.wrong = None, None, None
        self.body = self.shade = None                                  # the actor and its bones, for whoever you are
        self.sizes, self.shown, self.casting = {}, {}, None
        self.to, self.stay, self.out, self.clock, self.work = None, 0., 0., 0., False   # what your left hand is after (metres), for how much longer, how far out it is
        self.off = False                                               # it has let go of the gun
        self.unseen, self.told = {}, set()                             # what ought to be drawn and isn't, for how long, and which of them have been written down
        self.hand = self.idle = self.right = None                      # where that hand is, where it hangs when it has nothing to do, and your right wrist and elbow, all from your eye
        a = self.parts.get("Reach")
        if a:
            a.attach_to_actor(held.cam, "None", unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.SNAP_TO_TARGET, unreal.AttachmentRule.KEEP_WORLD, False)

    def show(self, name, on):
        if name in self.parts and self.shown.get(name, False) != on:
            self.shown[name] = on
            self.parts[name].set_actor_hidden_in_game(not on)

    def cast(self, on):
        if self.shade and self.casting != on:
            self.casting = on
            for _, c in (self.body, self.shade):
                c.set_cast_shadow(on)

    def be(self, who):
        """Takes the body of one of the menu's three."""
        self.stow()
        self.who, self.body, self.shade, self.legs = who, None, None, None
        both = [self.parts.get("%s%d" % (kind, who)) for kind in ("Body", "Shade")]
        if not all(both):
            self.miss("it isn't in the map")
            return
        both = [(a, a.get_component_by_class(unreal.PoseableMeshComponent)) for a in both]
        if not all(c for _, c in both):
            self.miss("it has no bones to pose")
            return
        rest, space = {}, unreal.BoneSpaces.COMPONENT_SPACE
        for n in ST.NEEDS:
            if both[0][1].does_socket_exist(n):                        # (a bone is as good as a socket)
                t = both[0][1].get_bone_transform_by_name(n, space)
                p, q, k = t.translation, t.rotation, t.scale3d
                rest[n] = (p.x, p.y, p.z), (q.x, q.y, q.z, q.w)
                self.sizes[n] = k.x, k.y, k.z
        wrong = ST.sound(rest)
        if wrong:
            self.miss(wrong)
            return
        self.body, self.shade, self.legs, self.casting = both[0], both[1], ST.Stride(rest), None

    def miss(self, why):
        """There is no body to show. Says so once for each reason."""
        if why != self.wrong:
            self.wrong = why
            self.held.note("Your own body (%d) can't be shown: %s" % (self.who, why))

    def check(self, dt):
        """Does Unreal really draw what it was told to? The gun is there to compare with. Each part that has been shown and in view for a while but isn't drawn is written down, once."""
        h = self.held
        look = (h.cam.get_camera_rotation().pitch + 180.) % 360. - 180.
        steady = h.up >= 1. and h.clip is None and h.run < .1 and h.aim < .1 and not h.tool
        parts = [(n, h.parts.get(n)) for n in WRISTS if steady and h.shown.get(n)]
        if self.legs and steady and look < -75.:
            parts.append(("Body%d" % self.who, self.body[0]))
        gone = [n for n, a in parts if a and n not in self.told and not a.was_recently_rendered(.5)]
        self.unseen = {n: self.unseen.get(n, 0.) + dt for n in gone}
        for n in [n for n, t in self.unseen.items() if t > LONG]:
            self.told.add(n)
            body = next(b for b in h.guns_parts() if h.shown.get(b) and b.endswith("_Body"))
            h.note("%s has been in front of you for %d seconds and Unreal hasn't drawn it. The gun (%s) is %s." % (n, LONG, body, "drawn" if h.parts[body].was_recently_rendered(.5) else "not drawn either"))

    # ---- your left hand
    def touch(self, at, work=False):
        """Reaches for a place (metres). work: it goes on for as long as this keeps being called."""
        self.to, self.work = tuple(c * 100. for c in at), work
        self.stay = .12 if work else TOUCH

    def reach(self, dt, able):
        """Moves the hand. Returns whether the gun has to do without it."""
        self.stay = max(0., self.stay - dt)
        want = able and self.to is not None and self.stay > 0.
        self.out = max(0., min(1., self.out + (dt / OUT if want else -dt / BACK)))
        if self.out <= 0. or "Reach" not in self.parts:
            self.out, self.off = 0., False
            if not want:
                self.to = None
            return False
        self.clock += dt
        if self.out >= .999 and not want:
            self.stay = 0.
        eye, f, s, u = self.held.camera()
        d = ST.add(self.to, (eye.x, eye.y, eye.z), -1.)
        goal = ST.arm(tuple(d[0] * a.x + d[1] * a.y + d[2] * a.z for a in (f, s, u)))
        if self.work:                                                  # going through something
            c = self.clock
            goal = ST.add(goal, (2.2 * math.sin(c * 5.1), 4.2 * math.sin(c * 3.3), 2. * math.sin(c * 7.3) - 1.))
        start, q = ST.WAITS, self.held.at.get("Hand_L")
        if self.idle:
            start = self.idle[:3]
        elif q:                                                        # from where it was on the gun
            start = ST.wrist(ST.within(ST.basis(self.held.placed), ST.basis(q)), "Hand_L")[0]
        k = ST.smooth(self.out)
        at = ST.mix(start, goal, k)
        at = ST.add(at, (0., 0., 1.), 4. * math.sin(math.pi * k))      # over the top of things, not through them
        q = ST.reaching(at, goal)
        if self.idle:
            q = tuple(at) + ST.between(self.idle, q, k)[3:]
        self.lay(q)
        self.off = True
        return True

    def lay(self, q):
        a, self.hand = self.parts["Reach"], q
        a.set_actor_relative_location(V(*q[:3]), False, True)
        a.set_actor_relative_rotation(R(roll=q[5], pitch=q[3], yaw=q[4]), False, True)
        self.show("Reach", True)

    # ---- the rest of you
    def ground(self, x, y, top, low):
        hit = unreal.SystemLibrary.line_trace_single(self.held.world, V(x, y, top), V(x, y, low), unreal.TraceTypeQuery.TRACE_TYPE_QUERY1, True, [self.held.pawn], unreal.DrawDebugTrace.NONE, True)
        h = hit.to_tuple() if hit else None
        return (h[5].z, (h[7].x, h[7].y, h[7].z)) if h and h[0] else None

    def wrists(self, eye, axes):
        """Where your wrists and elbows are in the world, by where your hands are on the gun, or on what came off your belt."""
        view, got = ((eye.x, eye.y, eye.z), tuple((a.x, a.y, a.z) for a in axes)), {}
        for n, q in self.held.tool.items():
            got[WRISTS[n][0]] = ST.wrist(ST.within(view, ST.basis(q)), n)
        if self.held.up > 0. and not self.held.through():
            for n, (side, _, _) in WRISTS.items():
                q = self.held.at.get(n)
                if q and self.held.shown.get(n):
                    gun = ST.within(view, ST.basis(self.held.left.placed if n == G.OTHER else self.held.placed))
                    got[side] = ST.wrist(ST.within(gun, ST.basis(q)), n)
        if self.out > 0.:
            got[-1] = ST.wrist(ST.within(view, ST.basis(self.hand)), "Reach")
        if 1 in got:
            self.right = [ST.without(view, p) for p in got[1]]
        elif self.right:                                               # between one gun and the next it stays where it was
            got[1] = tuple(ST.within(view, (p, ()))[0] for p in self.right)
        return got

    def hang(self, eye, axes, pose, hands):
        """A left hand with nothing to do. The one on the gun is used for this too, so that both of yours are the same."""
        if -1 in hands:
            if self.out <= 0.:
                self.idle = None
                self.show("Reach", False)
            return
        view = (eye.x, eye.y, eye.z), tuple((a.x, a.y, a.z) for a in axes)
        end, elbow = (self.legs.outside(pose[n][0]) for n in ST.ARMS[-1][:1:-1])
        self.idle = ST.hanging(ST.without(view, end), ST.without(view, elbow))
        if "Reach" in self.parts:
            self.lay(self.idle)
            hands[-1] = end, elbow

    def tick(self, dt):
        h = self.held
        if h.who is None or h.wet:                                     # (in the river you have other things to look at)
            self.stow()
            return
        if h.who != self.who:
            self.be(h.who)
        if not self.legs:
            self.show("Reach", self.off)
            return
        x, y, z = (c * 100. for c in h.feet())
        eye, f, s, u = h.camera()
        look = h.cam.get_camera_rotation()
        v = h.pawn.get_velocity()
        kind = ST.gait(math.hypot(v.x, v.y))
        self.legs.tick(dt, (x, y, z), look.yaw, (v.x, v.y, v.z), eye.z - z, h.paces, min(1., h.stride / ST.STEP[kind]), h.falling, self.ground)
        hands = self.wrists(eye, (f, s, u))
        pose = self.legs.pose((look.pitch + 180.) % 360. - 180., hands)
        self.hang(eye, (f, s, u), pose, hands)
        new, small = self.legs.seen(pose, hands)
        for a, _ in (self.body, self.shade):
            a.set_actor_location_and_rotation(V(x, y, z), R(roll=0., pitch=0., yaw=look.yaw - 90.), False, True)
        for n in ST.NEEDS:                                             # each after what it hangs from
            if FORE.get(n) not in small:                               # (or it has shrunk away with the forearm it hangs from)
                self.put(self.body[1], n, new.get(n, pose[n]), n in small)
        self.put(self.shade[1], "pelvis", (pose["neck"][0], pose["pelvis"][1]), True)   # all of that one hangs from here, so it is all inside its neck
        self.put(self.shade[1], "head", pose["head"], False)
        self.show("Body%d" % self.who, True)
        p = settings.now.picks
        self.cast((p["Shadow"] or p["quality"]) != 1)                  # not with Shadows on Low

    def put(self, c, bone, q, small):
        t, k = unreal.Transform(), ST.NOWHERE if small else 1.
        t.translation, t.rotation, t.scale3d = V(*q[0]), unreal.Quat(*q[1]), V(*[w * k for w in self.sizes[bone]])
        c.set_bone_transform_by_name(bone, t, unreal.BoneSpaces.COMPONENT_SPACE)

    def stow(self):
        """Out of sight: the menu is up, you are swimming, or you are dead."""
        if self.who is not None:
            self.show("Body%d" % self.who, False)
        self.cast(False)
        self.show("Reach", False)
        self.out, self.to, self.off, self.idle, self.right = 0., None, False, None, None
        if self.legs:
            self.legs.forget()


FORE = {ST.ARMS[s][3]: ST.ARMS[s][2] for s in (-1, 1)}                  # which forearm each hand hangs from
