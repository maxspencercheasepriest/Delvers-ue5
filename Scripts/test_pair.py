"""A pistol in each hand, in the real game code, against the stand-in in test_play.py: taking them out, firing one and then the other, loading both, and putting them away.
It can't say how it looks (Art/pair_preview.py does).  python3 Scripts/test_pair.py"""
from test_play import *   # noqa
import words as WO
part = lambda n: next(a for a in g.actors if n in a.tags and "Held" in a.tags)
def aim_checks():
    """Both barrels point at the dot, from the hip and brought in close, on any screen."""
    for tall in (9 / 16., .72, 9 / 21.):
        for name in (p for p in G.ORDER if G.pistol(p)):
            for aim in (0., 1.):
                for side, f in ((1, lambda *a, **k: G.pose(*a, pair=1., **k)), (-1, G.left)):
                    q = f(G.GUNS[name], {"aim": aim, "run": 0., "wall": 0.}, tall=tall); w = HL.zoomed(tall, q["fov"]); at = q["gun"]; fw, _, up = G.spun(*at[3:]); x, z = G.GUNS[name]["muzzle"]
                    a, b = (tuple(at[i] + fw[i] * d + up[i] * z for i in range(3)) for d in (x, 1e6)); a, b = ((p[1] / p[0] / w / 2, p[2] / p[0] / w / 2) for p in (a, b)); t = a[0] / (a[0] - b[0]); y = a[1] + (b[1] - a[1]) * t
                    ok(f"{name} points at the dot, {'right' if side > 0 else 'left'}, aim {aim}, {tall:.2f}", 0 < t < 1 and abs(y + HL.DROP) < .006, f"{y:.4f}"); ok("on its own side", at[1] * side > 0)
if __name__ == "__main__":
    aim_checks(); ok("which are pistols", [p for p in G.ORDER if G.pistol(p)] == ["Revolver", "Broomhandle", "Harmonica", "Crank", "Derringer", "Flintlock", "Triple"])
    q = down(); e = W.held; clear(q); put(20, 0, 0); run(.5); card = lambda n: not part("Hud_" + n).hidden; full = lambda n: e.guns[n].update(loaded=G.GUNS[n]["holds"], spare=20, turned=0)
    run(.1, "B"); run(.1); ok("not with a rifle", not e.both and not e.left.name and q.line == WO.PAIR, str(q.line)); ok("and that can be shown", WO.PAIR in LOOP.LL.PROMPTS)
    e.carry(["Revolver", "Harmonica"]); [full(n) for n in e.order]; run(1.); ok("one to begin with", e.name == "Revolver" and part("Harmonica_Body").hidden and part("Hand_Pistol_Left").hidden and not card("AlsoGun"))
    run(.1, "B"); run(.8); ok("then two", e.both and e.left.up == 1. and not any(part(n).hidden for n in ("Revolver_Body", "Harmonica_Body", "Hand_Pistol", "Hand_Pistol_Left", "Harmonica_Block")) and not broke(), errors())
    ok("the left one is on your left", e.left.placed[1] < -5. and e.placed[1] > 5.); ok("both are counted on the screen", all(card(n) for n in ("AlsoAmmo", "AlsoGun", "AlsoLoaded", "AlsoSpare0", "Loaded")) and card("Dot"))
    if e.you: ok("your left arm goes to it", e.you.shown.get("Reach", False) is False)
    left = lambda: (e.guns["Revolver"]["loaded"], e.guns["Harmonica"]["loaded"]); seen = [left()]
    for _ in range(4): run(.05, "LeftMouseButton"); run(.35); seen.append(left())
    ok("they take turns, the right one first", seen == [(6, 9), (5, 9), (5, 8), (4, 8), (4, 7)], str(seen))
    n0 = sum(left()); [(run(.034, "LeftMouseButton"), run(.034)) for _ in range(12)]; ok("quicker than one, but not without end", 4 <= n0 - sum(left()), str((n0, left())))
    full("Revolver"); full("Harmonica"); e.guns["Revolver"]["loaded"] = 0; run(.6); was = left(); [(run(.05, "LeftMouseButton"), run(.6)) for _ in range(2)]; ok("with one empty the other goes on", left() == (0, was[1] - 2), str(left()))
    run(.4, "RightMouseButton"); ok("brought in close, with the dot still there", e.aim == 1. and card("Dot") and e.placed[1] < 10. and e.left.placed[1] > -10. and e.fov == G.PAIRED["fov"], str((e.aim, e.placed, e.fov))); run(.5)
    run(.1, "R"); run(.5); ok("loading puts the left one down", e.load is not None and e.left.up == 0. and part("Hand_Pistol_Left").hidden and not part("Hand_L").hidden and e.name == "Revolver")
    run(12., until=lambda: not e.fill and e.load is None and e.left.up == 1.); ok("and does both", left() == (6, 9) and e.both and {e.name, e.left.name} == {"Revolver", "Harmonica"} and not broke(), str((left(), e.name, e.left.name)) + errors()); ok("cartridges are spent", e.guns["Revolver"]["spare"] == 14 and e.guns["Harmonica"]["spare"] == 18, str(e.guns["Harmonica"]))
    ok("they changed hands", e.name == "Harmonica" and not part("Revolver_Body").hidden and e.hung_on["Revolver_Body"] is None and e.hung_on["Harmonica_Body"] == "Rifle_Body", str(e.hung_on)); ok("the screen didn't", e.drawn["AlsoGunpic"] == "Revolver" and e.drawn["Gunpic"] == "Harmonica")
    e.guns["Revolver"]["loaded"] = 1; e.guns["Harmonica"]["loaded"] = 1; run(.1, "R"); run(.6); run(.05, "LeftMouseButton"); ok("firing says one loaded is enough", not e.fill and e.load is not None); run(4., until=lambda: e.left.up == 1.); ok("so only that one is", left() == (1, 9) and e.both, str(left()))
    e.guns["Revolver"]["loaded"] = e.guns["Harmonica"]["loaded"] = 0; run(.1); ok("it says when both are empty", e.dry); run(.05, "LeftMouseButton"); run(12., until=lambda: not e.fill and e.load is None and e.left.up == 1.); ok("and pulling the trigger loads both", left() == (6, 9), str(left()))
    run(.1, "V"); run(.2); ok("a knife takes both hands", e.up == 0. and e.left.up == 0. and e.both); run(3., until=lambda: e.left.up == 1.); ok("and then they are back", e.up == 1. and e.left.up == 1. and e.both)
    keep = e.name; run(.1, "R") if e.short(e.name) else None; e.guns[e.name]["loaded"] -= 1; e.guns[e.left.name]["loaded"] -= 1; run(.1, "R"); run(9., until=lambda: e.want != e.name); run(.1, "V"); run(4., until=lambda: e.left.up == 1.); ok("a knife half way through loading does no harm", e.both and e.left.up == 1. and e.want == e.name and not broke(), str((e.name, e.want, e.left.name)))
    run(.8, "LeftShift", "W"); ok("you can run with them", e.run == 1. and e.placed[4] * e.left.placed[4] < 0.); run(.5)
    other = e.left.name; run(.1, "Q"); run(1.2); ok("Q leaves you with the one that was in your left", e.name == other and not e.left.name and not e.both and part("Hand_Pistol_Left").hidden and not card("AlsoAmmo") and not part(other + "_Body").hidden, str((e.name, other)))
    ok("everything is back on its own hand", all(v == "Rifle_Body" for k, v in e.hung_on.items() if k != G.OTHER), str(e.hung_on)); run(.1, "B"); run(.8); one = e.name; run(.1, "B"); run(.5); ok("B again is one", e.name == one and not e.left.name and e.up == 1.)
    run(.1, "B"); run(.8); e.take("Musket", ["Musket", "Harmonica"]); run(1.); ok("picking up a long gun leaves one", e.name == "Musket" and not e.left.name and not e.both and part("Hand_Pistol_Left").hidden and not broke(), errors())
    e.carry(["Revolver", "Harmonica"]); run(1.); run(.1, "B"); run(.8); run(.1, "M"); run(.4); ok("the menu hides both", W.menu and part("Revolver_Body").hidden and part("Harmonica_Body").hidden); run(.1, "M"); run(.6); ok("nothing fell over", not broke(), errors())
    m = G.ORDER; e = W.held
    for a in (p for p in m if G.pistol(p)):
        b = next(p for p in m if G.pistol(p) and p != a); e.carry([a, b]); e.name = e.want = a; e.single(); e.last = b; e.draw(); [full(p) for p in (a, b)]; run(.5); run(.1, "B"); run(.7); [(run(.05, "LeftMouseButton"), run(.5)) for _ in range(4)]; run(.1, "R"); run(16., until=lambda: not e.fill and e.load is None and e.left.up == 1.)
        ok("%s with %s" % (a, b), e.both and all(e.guns[p]["loaded"] == G.GUNS[p]["holds"] for p in (a, b)) and not broke(), str((e.guns[a], e.guns[b], e.both)) + errors()); run(.1, "B"); run(.6)
    print("\n%d checks, %d failed" % tuple(n)); shutil.rmtree(HOME); sys.exit(n[1] > 0)
