"""The whole display over a picture, as the game itself puts it there: the real code, run against the stand-in in Scripts/test_play.py.
  python3 Art/hud_preview.py PICTURE OUT.jpg [alone|team|pair|bare|surface|drowning|pack|journal ...]      one picture for each, OUT_team.jpg and so on"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(os.path.dirname(HERE), "Scripts"), HERE]
from test_play import *   # noqa
import loop_layout as LL
from PIL import Image, ImageChops
OUT = os.path.join(HERE, "Hud", "T_Hud_")
def draw(path, out, skip=("Hurt",)):
    """Every card that is showing, where it was last put."""
    e, q = W.held, W.loop; im = Image.open(path).convert("RGBA"); wide, tall = im.size; e.view = (wide / tall, tall / wide, e.view[2]); e.drawn = {k: v for k, v in e.drawn.items() if k.endswith("pic")}; e.screen(PC)
    high = 2. * I.held.SCREEN * e.view[1] * math.tan(math.radians(e.fov / 2.)) if hasattr(I, "held") else 2. * sys.modules["held"].SCREEN * e.view[1] * math.tan(math.radians(e.fov / 2.)); hidden = {a.tags[1]: a.hidden for a in g.actors if "Held" in a.tags}
    for c in sorted(HL.CARDS, key=lambda c: c[5]):
        n, pic = c[0], c[1]
        if hidden.get("Hud_" + n, True) or n in skip: continue
        if n + "pic" in e.drawn: pic = "Gun_" + e.drawn[n + "pic"]
        if n.startswith("HaulGun"): pic = "Gun_" + q.haul.guns[int(n[-1])][0]
        if n == "Knife" and q.drawn.get(n, "Knife") != "Knife": pic = "Blade_" + q.drawn[n]
        t = Image.open(OUT + pic + ".png").convert("RGBA"); x, y, w, h = (v / high for v in e.drawn[n]); l, top, cw, ch = e.drawn[n + "cell"]; t2 = Image.new("RGBA", (t.width * 2, t.height)); t2.paste(t, (0, 0)); t2.paste(t, (t.width, 0))
        t = t2.crop((round(l * t.width), round(top * t.height), max(1, round((l + cw) * t.width)), max(1, round((top + ch) * t.height)))).resize((max(1, round(w * tall)), max(1, round(h * tall))), Image.LANCZOS)
        if n == "Compass": t.putalpha(ImageChops.multiply(t.getchannel("A"), Image.open(OUT + "Fade.png").convert("L").resize(t.size)))
        lay = Image.new("RGBA", im.size); lay.paste(t, (round(wide / 2 + (x - w / 2) * tall), round(tall / 2 - (y + h / 2) * tall))); im.alpha_composite(lay)
    im.convert("RGB").save(out, quality=93)
def scene(how):
    if how == "surface": level("Surface"); W.menu, W.asked = None, True; run(1); W.trip.kept["money"] = 245; run(.5); return
    q = down(); clear(q); put(20, 0, 0); run(.3); W.trip.kept["quests"][:4] = [Q.ASKED] * 4; W.trip.kept["colours"] = "fast" if "fast" in LOOP.FA.IDS else LOOP.FA.IDS[0]; W.trip.bandages = 2; W.trip.belt[:] = [0] * len(W.trip.belt); q, e = W.loop, W.held; clear(q)
    for n, v in ((B.DYNAMITE, 2), (B.MEDKIT, 1), (B.TONIC, 1), (B.KEY, 1)) if how != "bare" else (): W.trip.belt[n] = v
    e.carry(["Revolver", "Flintlock"] if how == "pair" else ["Shotgun", "Revolver"]); run(1.); e.lit = True; W.trip.health = e.health = 82.
    if how == "pair": run(.1, "B"); run(.9)
    if how in ("team", "drowning"): q.mates_now = lambda: [(1, "Player 2", 1, 1, .9), (2, "Player 3", 2, 2, .45), (3, "Player 4", 0, 3, None)]
    g.look = Rot(0, 0, 118.); put(20, 0, 0, 118.); clear(q); run(.7); e.health, e.lit, q.wind.left = 82., True, 74.
    if how == "drowning": e.lungs = .4
    if how == "pack": q.trip.pack.items[:] = [0, 3, 3, 7]; run(.1, "Tab"); run(.2); q.haul.tick(.03, (0., 0.))
    if how == "journal": run(.1, "J"); run(.1)
    q.count()
if __name__ == "__main__":
    for how in sys.argv[3:] or ["team"]: scene(how); draw(sys.argv[1], sys.argv[2].replace(".jpg", "_%s.jpg" % how)); print(how, errors() if broke() else "")
