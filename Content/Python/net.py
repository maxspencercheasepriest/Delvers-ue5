"""The line between the computers of a match. Plain Python and sockets, no Unreal, checked by Scripts/test_net.py. What is said over it is in versus.py.

One computer is the host and the others join it by its address, so only the host has to be reachable (which is what Tailscale gives you). Everything goes
through the host: it passes on what each of the others says. Three kinds of thing are sent, over UDP:
  states   where everybody is, 20 times a second. One that is lost doesn't matter, the next is already on its way
  words    what happened: a shot, a hit, a death. Each is numbered, sent again until it is acknowledged, and read in order
  herds    where the Hollowed are (flock.py), ten times a second from whoever runs them. Like states, one that is lost doesn't matter
Nothing that comes in is trusted: whatever isn't one of ours, or makes no sense, is dropped."""
import collections
import json
import math
import os
import random
import struct
import sys
import time

PORT = 7788
MOST = 16                                                              # players, the host among them
EVERY = .05                                                            # seconds between states
AGAIN = .2                                                             # until a word that hasn't been acknowledged is sent again
ASK = .5                                                               # between knocks on the host's door
LOST = 90.                                                             # without a word for this long, somebody is gone. Long, because a game that is loading a map says nothing
FULL = 1100                                                            # bytes in one packet: Tailscale carries 1280
LONGEST = 900                                                          # bytes in one word
WAITING = 1200                                                         # words waiting to be acknowledged before somebody is given up on
FLOOD = 400                                                            # packets read in one go

MARK = b"DLV1"
HELLO, WELCOME, REFUSED, DATA, BYE, HERD = range(1, 7)
HEAD = struct.Struct("<4sBI")                                          # ours, which kind, whose (the number the host gave you when you came in)
ACK = struct.Struct("<IB")                                             # the last word read in order, how many states follow
STATE = struct.Struct("<BBHBffffhhhhBB")
WORD = struct.Struct("<IH")
#   down: underground, otherwise in the square; away: swimming, or in the menu: the gun isn't up; hurt: badly; coat: harder to see; proof: carrying what the big one's price is paid for; ready: has the whole map, so could run the Hollowed; safe: on the way out, where nothing reaches them
DOWN, CROUCH, LIT, DEAD, FALLING, AWAY, AIM, RUN, SWIM, HURT, COAT, PROOF, READY, SAFE = (1 << i for i in range(14))

#   where somebody is: who, which of the three they look like, flags, which gun (a number in guns.ORDER), feet (m), which way they look (degrees), how fast they go (m/s), how high their eyes are (cm), when (s, their clock), health (0 to 100)
State = collections.namedtuple("State", "who look flags gun at yaw pitch v eye when health", defaults=(100.,))


def pack(s):
    c = lambda v, k: max(-32767, min(32767, int(round(v * k))))
    return STATE.pack(s.who, s.look, s.flags, s.gun, *s.at, s.when, c((s.yaw + 180.) % 360. - 180., 180.), c(s.pitch, 180.), c(math.hypot(*s.v[:2]) * 1., 100.),
                      c(math.degrees(math.atan2(s.v[1], s.v[0])), 180.), max(0, min(255, int(s.eye))), max(0, min(100, math.ceil(s.health))))


def unpack(d, at=0):
    """A State, or None if it makes no sense."""
    who, look, flags, gun, x, y, z, when, yaw, pitch, fast, way, eye, health = STATE.unpack_from(d, at)
    if not all(map(math.isfinite, (x, y, z, when))) or max(abs(x), abs(y), abs(z)) > 20000.:
        return None
    a = math.radians(way / 180.)
    return State(who, look, flags, gun, (x, y, z), yaw / 180., pitch / 180., (fast / 100. * math.cos(a), fast / 100. * math.sin(a), 0.), eye, when, float(health))


def sockets():
    """Python's own sockets. The .exe carries the two pieces of them beside its Python."""
    try:
        import select                                                  # noqa: F401
        import socket
    except ImportError:
        beside = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "ThirdParty", "Python", "Win64")
        if beside not in sys.path:
            sys.path.append(os.path.normpath(beside))
        sys.modules.pop("socket", None)
        import socket
    return socket


def mine(towards="100.100.100.100"):
    """This computer's address as others see it: on Tailscale (100.64.0.0 to 100.127.255.255), or else at home. Nothing is sent to find out. None if there is no network."""
    socket = sockets()
    for to in (towards, "192.0.2.1"):
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            s.connect((to, 9))
            got = s.getsockname()[0]
            if to != towards or tailscale(got):
                return None if got.startswith("0.") else got
        except OSError:
            pass
        finally:
            s.close()
    return None


def tailscale(address):
    a = address.split(".")
    return len(a) == 4 and a[0] == "100" and a[1].isdigit() and 64 <= int(a[1]) <= 127


def address(text):
    """(host, port) out of what somebody typed, or None."""
    host, _, port = text.strip().partition(":")
    q = host.split(".")
    if len(q) != 4 or not all(p.isdigit() and len(p) < 4 and int(p) < 256 for p in q) or port and not (port.isdigit() and 0 < int(port) < 65536):
        return None
    return ".".join(str(int(p)) for p in q), int(port or PORT)


class Line:
    """The words between two computers, whatever gets lost on the way."""
    def __init__(self):
        self.out, self.next, self.got, self.early = collections.OrderedDict(), 1, 0, {}   # out: {number: [bytes, when last sent]}; got: the last one read in order

    def say(self, what):
        d = json.dumps(what, separators=(",", ":")).encode()
        if len(d) > LONGEST:
            raise ValueError("too long to send: %d bytes" % len(d))
        self.out[self.next] = [d, -1.]
        self.next += 1

    stuck = property(lambda self: len(self.out) > WAITING)

    def write(self, now, room):
        """Whatever is due, as bytes, no more than room."""
        d = b""
        for n, q in self.out.items():
            if now - q[1] >= AGAIN:
                if len(d) + WORD.size + len(q[0]) > room:
                    break
                d, q[1] = d + WORD.pack(n, len(q[0])) + q[0], now
        return d

    def acknowledged(self, n):
        while self.out and next(iter(self.out)) <= n:
            self.out.popitem(last=False)

    def read(self, d, at):
        """The words in a packet that are now complete, in order."""
        while at + WORD.size <= len(d):
            n, long_ = WORD.unpack_from(d, at)
            at += WORD.size
            if at + long_ > len(d) or long_ > LONGEST:
                break
            if self.got < n < self.got + 2 * WAITING:
                self.early.setdefault(n, d[at:at + long_])
            at += long_
        done = []
        while self.got + 1 in self.early:
            self.got += 1
            try:
                w = json.loads(self.early.pop(self.got).decode())
            except (ValueError, RecursionError):
                continue
            if isinstance(w, dict) and isinstance(w.get("is"), str):
                done.append(w)
        return done


class End:
    """What the host and those who join have in common. tick() it every frame; got is then what has come in: [(from whom, word)], in order."""
    def __init__(self, clock=time.monotonic):
        self.clock, self.got, self.states, self.sent, self.mine = clock, [], {}, -1., None   # states: {who: the newest State}; mine: my own
        self.last = {}                                                 # {who: where they were when they left}
        self.herds = []                                                # [(from whom, bytes)], as they came
        self.socket, self.wrong = None, None                           # wrong: why it has ended, in words

    def open(self, port):
        socket = sockets()
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        try:
            if os.name == "nt" and port:                               # or a second copy of the game would share the host's door, and neither would hear everything
                s.setsockopt(socket.SOL_SOCKET, getattr(socket, "SO_EXCLUSIVEADDRUSE", -5), 1)
            s.bind(("0.0.0.0", port))
            s.setblocking(False)
            for what in (socket.SO_RCVBUF, socket.SO_SNDBUF):
                s.setsockopt(socket.SOL_SOCKET, what, 1 << 18)
        except OSError:
            s.close()
            raise
        self.socket = s

    def post(self, to, kind, token, d=b""):
        if self.socket:
            try:
                self.socket.sendto(HEAD.pack(MARK, kind, token) + d, to)
            except OSError:                                            # no way there just now. It is tried again
                pass

    def mail(self):
        """[(from, kind, token, the rest)]"""
        for _ in range(FLOOD):
            try:
                d, at = self.socket.recvfrom(2048)
            except ConnectionResetError:                               # Windows says so when somebody we wrote to has gone
                continue
            except OSError:                                            # (nothing more, for now)
                return
            if len(d) >= HEAD.size and d[:4] == MARK:
                _, kind, token = HEAD.unpack_from(d)
                yield at, kind, token, d[HEAD.size:]

    def data(self, line, states, now):
        """One packet: what has been read, where everybody is, and as many words as fit."""
        d = ACK.pack(line.got, len(states)) + b"".join(map(pack, states))
        return d + line.write(now, FULL - len(d))

    def open_up(self, line, d):
        """(states, words) out of one packet, or None."""
        if len(d) < ACK.size:
            return None
        ack, many = ACK.unpack_from(d)
        end = ACK.size + many * STATE.size
        if many > MOST or len(d) < end:
            return None
        line.acknowledged(ack)
        return [s for s in (unpack(d, ACK.size + i * STATE.size) for i in range(many)) if s], line.read(d, end)

    def news(self, s):
        """Keeps the newest state of everybody, when it came and what came before. (A clock that has jumped back is a game that was started again.)"""
        old = self.states.get(s.who)
        if not old or s.when > old.when or s.when < old.when - 5.:
            self.states[s.who] = s
            return True
        return False

    def close(self):
        if self.socket:
            self.socket.close()
            self.socket = None


class Guest:
    def __init__(self, me, at, token, now, hello):
        self.me, self.at, self.token, self.heard, self.hello, self.line = me, at, token, now, hello, Line()


class Host(End):
    """me is always 0."""
    def __init__(self, version, accept=None, port=PORT, clock=time.monotonic):
        """accept(number, hello): why somebody may not come in, or None. hello: what they said about themselves."""
        super().__init__(clock)
        self.me, self.version, self.accept, self.guests, self.by, self.fresh = 0, version, accept, {}, {}, []
        self.open(port)
        self.port = self.socket.getsockname()[1]

    ready = True

    def tell(self, word, to=None, but=None):
        """Says something to everybody, or to one of them. but: not to this one."""
        for n, g in self.guests.items():
            if (to is None or n == to) and n != but:
                g.line.say(word)

    def cast(self, d, to=0):
        """A herd, to one of them."""
        g = self.guests.get(to)
        if g:
            self.post(g.at, HERD, g.token, d)

    def put_out(self, n, why=None):
        g = self.guests.pop(n, None)
        if g:
            self.by.pop(g.token, None)
            self.last[n] = self.states.pop(n, None)
            self.post(g.at, BYE, g.token, (why or "").encode())
            self.got.append((n, {"is": "gone"}))

    def knock(self, at, d, now):
        try:
            q = json.loads(d.decode())
            version, nonce = int(q["version"]), int(q["nonce"])
        except (ValueError, KeyError, TypeError, RecursionError):
            return
        for g in self.guests.values():                                 # our answer got lost
            if g.at == at and g.hello.get("nonce") == nonce:
                return self.post(at, WELCOME, g.token, bytes([g.me]))
        why = None
        if version != self.version:
            why = "The host has version %d and you have version %d. You both need the same one" % (self.version, version)
        n = next((i for i in range(1, MOST) if i not in self.guests), None)
        if not why and n is None:
            why = "The match is full"
        why = why or self.accept and self.accept(n, q)
        if why:
            return self.post(at, REFUSED, 0, json.dumps({"nonce": nonce, "why": why}).encode())
        token = random.SystemRandom().randrange(1, 1 << 32)
        self.guests[n] = g = Guest(n, at, token, now, q)
        self.by[token] = g
        self.got.append((n, {"is": "came", "hello": q}))
        self.post(at, WELCOME, token, bytes([n]))

    def tick(self):
        now = self.clock()
        for at, kind, token, d in self.mail():
            g = self.by.get(token)
            if kind == HELLO:
                self.knock(at, d, now)
            elif g and kind == BYE:
                self.put_out(g.me)
            elif g and kind == HERD:
                self.herds.append((g.me, d))
            elif g and kind == DATA:
                q = self.open_up(g.line, d)
                if q:
                    g.heard, g.at = now, at                            # (somebody whose address changes half way is still the same one)
                    for s in q[0][:1]:
                        self.news(s._replace(who=g.me))
                    self.got += [(g.me, w) for w in q[1] if w["is"] not in ("came", "gone")]   # (those are mine to say)
        for n, g in list(self.guests.items()):
            if now - g.heard > LOST or g.line.stuck:
                self.put_out(n, "You were away too long")
        if now - self.sent >= EVERY:
            self.sent = now
            if self.mine:
                self.states[0] = self.mine
            for n, g in self.guests.items():
                self.post(g.at, DATA, g.token, self.data(g.line, [s for k, s in self.states.items() if k != n], now))

    silent = 0.

    def hurry(self):
        for _ in range(3):
            for n, g in self.guests.items():
                for q in g.line.out.values():
                    q[1] = -1.
                self.post(g.at, DATA, g.token, self.data(g.line, [s for k, s in self.states.items() if k != n], self.clock()))

    def leave(self):
        for n in list(self.guests):
            self.put_out(n, "The host has stopped")
        self.close()


class Join(End):
    def __init__(self, to, version, hello, clock=time.monotonic):
        """to: (address, port). hello: what to say about yourself."""
        super().__init__(clock)
        self.to, self.me, self.token, self.line, self.begun = to, None, 0, Line(), clock()
        self.hello = json.dumps(dict(hello, version=version, nonce=random.SystemRandom().randrange(1 << 53))).encode()
        self.nonce, self.asked, self.heard = json.loads(self.hello)["nonce"], -1., clock()
        self.open(0)

    ready = property(lambda self: self.me is not None and not self.wrong)

    def tell(self, word, to=None, but=None):
        self.line.say(word)

    def cast(self, d, to=0):
        if self.ready:
            self.post(self.to, HERD, self.token, d)

    def hurry(self):
        """Says everything now, a few times over: a map is about to be loaded, and nothing can be sent again until it is."""
        for _ in range(3 if self.ready else 0):
            for q in self.line.out.values():
                q[1] = -1.
            self.post(self.to, DATA, self.token, self.data(self.line, [self.mine] if self.mine else [], self.clock()))

    def end(self, why):
        self.wrong = self.wrong or why
        self.close()

    def tick(self):
        if self.wrong:
            return
        now = self.clock()
        for at, kind, token, d in self.mail():
            if at != self.to:
                continue
            if kind == WELCOME and self.me is None and len(d) == 1 and 0 < d[0] < MOST:
                self.me, self.token, self.heard = d[0], token, now
            elif kind == REFUSED and self.me is None:
                try:
                    q = json.loads(d.decode())
                    if q["nonce"] == self.nonce:
                        return self.end(str(q["why"])[:120])
                except (ValueError, KeyError, TypeError, RecursionError):
                    pass
            elif token == self.token and self.me is not None:
                if kind == HERD:
                    self.herds.append((0, d))
                    continue
                if kind == BYE:
                    return self.end(d.decode("utf-8", "replace")[:120] or "The host has stopped")
                q = self.open_up(self.line, d) if kind == DATA else None
                if q:
                    self.heard = now
                    for s in q[0]:
                        if s.who != self.me and s.who < MOST:
                            self.news(s)
                    self.got += [(0, w) for w in q[1]]
        if self.me is None:
            if now - self.asked >= ASK:
                self.asked = now
                self.post(self.to, HELLO, 0, self.hello)
            return
        if now - self.heard > LOST or self.line.stuck:
            return self.end("The host can't be reached any more")
        if now - self.sent >= EVERY:
            self.sent = now
            self.post(self.to, DATA, self.token, self.data(self.line, [self.mine] if self.mine else [], now))

    silent = property(lambda self: self.clock() - self.heard)          # seconds since the host was last heard

    def leave(self):
        if self.me is not None:
            for _ in range(3):                                         # (nobody is left to send it again)
                self.post(self.to, BYE, self.token)
        self.close()
