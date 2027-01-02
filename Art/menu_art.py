"""Turns the menu screens in Art/Menu/src into see-through pictures plus Menu.json, which says what goes where and what can be clicked.
Each panel is shot once for every way it can look, and identical ones are shared.  python3 Art/menu_art.py  (needs Playwright's Chromium)
  python3 Art/menu_art.py only main together    just those screens, leaving every other picture as it is"""
import glob, hashlib, io, itertools, json, os
from PIL import Image
from playwright.sync_api import sync_playwright
import sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(os.path.dirname(HERE), "Content", "Python")); import guns, trip, belt, bounty, factions, loot, perks, tuning as settings, menu_layout as ML, item_art as IA, versus
GUNS = [dict(id=n, label=guns.GUNS[n]["label"], blurb=guns.BLURBS[n], price=f"{trip.GUN_COSTS[n]}s" if n in trip.GUN_COSTS else "To find") for n in guns.ORDER]
OUT = HERE + "/Menu/"; W, H, SHARP, PAD = 1600, 900, 1.35, 46
NAMES = ("baker", "marine", "explorer"); BITS = list(itertools.product((0, 1), repeat=4))
STATES = [("choose", k, dict(who=k)) for k in NAMES] + [("main", f"{w}:{''.join(map(str, b))}", dict(who=w, taken=list(b))) for w in NAMES + ("scrapper",) for b in BITS] \
    + [("delvers", f"{w}:{q}", {"who": w, "is": q, "cost": trip.HIRE}) for w in NAMES for q in ("main", "yours", "rich", "poor")] + [("delvers", w + ":main", {"who": w, "is": "main", "cost": trip.HIRE}) for w in ("scrapper", "new")] + [("people", "all", dict(rows=ML.ROW, small=perks.NAMES, big=ML.BIG_NAMES, cost=trip.HIRE))] \
    + [("perks", f"{v}{k}", dict(v=v, above=k == "a", tiles=ML.LESSONS, sides=[dict(name=factions.ALL[n].name, colour="#%02x%02x%02x" % factions.ALL[n].colour) for n in ML.SIDES])) for k in "ab" for v in range(5)] + [("requests", f"{s}:{''.join(map(str, b))}", dict(sel=s, taken=[bool(x) for x in b])) for s in range(4) for b in BITS] \
    + [("loadout", f"{v}{k}", dict(guns=GUNS, v=v, above=k == "a")) for v in range(3) for k in "ab"] + [("bits", "all", dict(guns=GUNS)), ("bounty", "all", dict(bounties=[["The " + k, "his manacles" if k == "Turnkey" else "its " + n.split()[-1], pays, where, "../../UI/Items/" + IA.slug(n) + ".png"] for k, (n, pays, where) in bounty.ALL.items()])), ("more", "all", dict(more=[(*m, IA.slug(m[1]) if m[0] == "item" else "") for m in ML.MORE]))] \
    + [("stash", k, dict(above=k == "a", belt=ML.ON_BELT, step=ML.BELT_STEP)) for k in "ab"] + [("traders", f"{v}{p}{k}", dict(goods=ML.TILES, v=v, p=p, above=k == "a")) for k in "ab" for v in range(3) for p in range(3)] + [("factions", f"{v}{k}", dict(factions=[dict(vars(f), id=n) for n, f in factions.ALL.items()], needs=factions.NEEDS, v=v, above=k == "a")) for k in "ab" for v in range(3)] + [("settings", "all", dict(actions=[a[:2] for a in settings.ACTIONS], down=ML.KEYS_DOWN, step=ML.KEY_STEP)), ("graphics", "all", dict(picks=[[p[0], p[1], *ML.GRID(i)] for i, p in enumerate(settings.PICKS)]))] \
    + [("settings", "paused", dict(actions=[a[:2] for a in settings.ACTIONS], down=ML.KEYS_DOWN, step=ML.KEY_STEP, paused=True)), ("graphics", "paused", dict(picks=[[p[0], p[1], *ML.GRID(i)] for i, p in enumerate(settings.PICKS)], paused=True))] + [("pause", k, dict(above=k == "a")) for k in "ab"] + [("leave", k, dict(game=k == "game")) for k in ("trip", "game")] + [("together", m, dict(mode=m.partition(":")[0], near=":near" in m, any=":any" in m, teams=list(zip(versus.NAMES, ML.TEAM_COLOURS)))) for m in ("off", "host", "host:near", "host:any", "host:near:any", "asking", "joined", "line")] + [("together", "bits", dict(bits=ML.TOGETHER))]
JS = r"""
class DCLogic { setState() {} }
const src = document.querySelector('script[data-dc-script]').textContent, holder = document.querySelector('x-dc'), helmet = holder.querySelector('helmet'); document.head.append(...helmet.childNodes); helmet.remove();
const T = document.createElement('template'); T.innerHTML = holder.innerHTML; const C = new Function('DCLogic', src + '; return Component')(DCLogic);
const get = (p, s) => p.trim().split('.').reduce((o, k) => (o == null ? o : o[k]), s), fill = (t, s) => t.replace(/\{\{([^}]+)\}\}/g, (_, p) => { const v = get(p, s); return v == null ? '' : v; });
function grow(n, s, to) {
  if (n.nodeType === 3) return to.append(fill(n.data, s)); if (n.nodeType !== 1) return;
  const raw = (a) => get(n.getAttribute(a).replace(/[{}]/g, ''), s), tag = n.tagName.toLowerCase();
  if (tag === 'sc-for') return raw('list').forEach((x) => n.childNodes.forEach((c) => grow(c, { ...s, [n.getAttribute('as')]: x }, to))); if (tag === 'sc-if') return raw('value') && n.childNodes.forEach((c) => grow(c, s, to));
  const e = document.createElement(tag); for (const a of n.attributes) if (!/^onclick$/i.test(a.name)) e.setAttribute(a.name, fill(a.value, s)); n.childNodes.forEach((c) => grow(c, s, e)); to.append(e); }
window.show = async (state) => { const c = new C(); c.props = {}; c.state = state; holder.innerHTML = ''; T.content.childNodes.forEach((n) => grow(n, c.renderVals(), holder));
  await Promise.all([...document.images].map((i) => i.decode().catch(() => 0))); await document.fonts.ready; const box = (e) => { const r = e.getBoundingClientRect(); return [r.x, r.y, r.width, r.height]; }, segs = {};
  document.querySelectorAll('[data-seg]').forEach((e) => { const k = e.dataset.seg, r = box(e), o = segs[k]; if (!o) segs[k] = { r, html: e.outerHTML }; else { const x = Math.min(o.r[0], r[0]), y = Math.min(o.r[1], r[1]); o.r = [x, y, Math.max(o.r[0] + o.r[2], r[0] + r[2]) - x, Math.max(o.r[1] + o.r[3], r[1] + r[3]) - y]; o.html += e.outerHTML; } });
  return { segs, spots: [...document.querySelectorAll('[data-act]')].filter((e) => e.dataset.act).map((e) => [e.dataset.act, ...box(e).map(Math.round)]) }; };
const st = document.createElement('style'); st.textContent = 'x-dc.one *{visibility:hidden} x-dc.one .lit, x-dc.one .lit *{visibility:visible}'; document.head.append(st);
window.only = (k) => { holder.className = 'one'; document.querySelectorAll('[data-seg]').forEach((e) => e.classList.toggle('lit', e.dataset.seg === k)); };
"""
def main():
    only = sys.argv[2:] if sys.argv[1:2] == ["only"] else None
    if not only: [os.remove(f) for f in glob.glob(OUT + "T_Menu_*.png")]
    done, screens = {}, json.load(open(OUT + "Menu.json")) if only else {}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path=os.environ.get("CHROME") or ("/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None)); now, page = None, None
        for screen, key, state in STATES:
            if only and screen not in only: continue
            if screen != now: page = b.new_page(viewport=dict(width=W, height=H), device_scale_factor=SHARP); page.goto(f"file://{OUT}src/{screen}.html"); page.add_script_tag(content=JS); now = screen
            r = page.evaluate("s => show(s)", state); cards = []
            for k, s in sorted(r["segs"].items(), key=lambda q: q[0] != "shade"):  # shading goes underneath
                h = hashlib.md5((screen * (k == "shade") + k + s["html"] + str(s["r"])).encode()).hexdigest()
                if h not in done:
                    x, y, w, t = s["r"]; x0, y0, x1, y1 = max(0, int(x - PAD)), max(0, int(y - PAD)), min(W, int(x + w + PAD)), min(H, int(y + t + PAD)); page.evaluate("k => only(k)", k)
                    i = Image.open(io.BytesIO(page.screenshot(omit_background=True, clip=dict(x=x0, y=y0, width=x1 - x0, height=y1 - y0)))).convert("RGBA"); q = i.getchannel("A").getbbox() or (0, 0, 4, 4); i = i.crop(q)
                    if k == "shade" and screen != "requests": i = i.resize((i.width // 3, i.height // 3), Image.LANCZOS)
                    data = hashlib.md5(i.tobytes() + str(i.size).encode()).hexdigest()[:10]; n = "T_Menu_" + data; i.save(OUT + n + ".png"); done[h] = [n, *(round(v, 2) for v in (x0 + q[0] / SHARP, y0 + q[1] / SHARP, (q[2] - q[0]) / SHARP, (q[3] - q[1]) / SHARP))]
                cards.append(done[h])
            screens[screen + "/" + key] = dict(cards=cards, spots=r["spots"])
        b.close()
    c = Image.new("RGBA", (96, 96)); from PIL import ImageDraw, ImageFilter
    d = ImageDraw.Draw(c); d.polygon([(8, 6), (8, 74), (27, 58), (40, 88), (53, 82), (40, 53), (64, 51)], (226, 206, 160, 255), (30, 18, 8, 255), 5); c.save(OUT + "T_Menu_Cursor.png"); Image.new("RGBA", (8, 8), (255, 214, 140, 255)).save(OUT + "T_Menu_Glow.png")
    used = {c[0] for s in screens.values() for c in s["cards"]}; [os.remove(f) for f in glob.glob(OUT + "T_Menu_*.png") if os.path.basename(f)[:-4] not in used | {"T_Menu_Cursor", "T_Menu_Glow"}]
    json.dump(screens, open(OUT + "Menu.json", "w"), separators=(",", ":")); f = glob.glob(OUT + "T_*.png"); print(len(screens), "states,", len(f), "pictures,", sum(map(os.path.getsize, f)) // 1024, "KB, most cards", max(len(s["cards"]) for s in screens.values()))
if __name__ == "__main__": main()
