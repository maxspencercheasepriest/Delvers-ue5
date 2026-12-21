"""Cuts Art/Source/UI_Sheet.png into separate transparent PNGs in Art/UI."""
import cv2, numpy as np, os
H = os.path.dirname(os.path.abspath(__file__)); im = cv2.imread(H + "/Source/UI_Sheet.png", cv2.IMREAD_UNCHANGED); os.makedirs(H + "/UI", exist_ok=True)
n, lab, st, _ = cv2.connectedComponentsWithStats(cv2.dilate((im[..., 3] > 40).astype(np.uint8), np.ones((5, 5), np.uint8)))
# a point inside each piece; the logo is several
AT = {"Delver": [(180, 400)], "Panel": [(1290, 150)], "Cloth": [(660, 300)], "Corner_L": [(1165, 320)], "Corner_R": [(1450, 320)], "Heart": [(440, 540)], "Revolver": [(690, 440)], "Shotgun": [(1150, 460)], "Rifle": [(1000, 590)], "Knife": [(840, 590)],
      "Lantern": [(390, 800)], "Canteen": [(575, 760)], "Medkit": [(800, 740)], "Ichor": [(985, 770)], "Tonic": [(1120, 760)], "Bandage": [(1300, 710)], "Dynamite": [(1455, 740)], "Watch": [(385, 940)], "Compass": [(550, 960)], "Keys": [(690, 940)], "Journal": [(890, 940)], "Photos": [(1100, 930)], "Coins": [(1275, 885)], "Ammo": [(1445, 950)]}
def cut(name, ids):
    m = np.isin(lab, ids); ys, xs = np.where(m); o = im.copy(); o[~m] = 0; o = o[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; cv2.imwrite(f"{H}/UI/{name}.png", cv2.copyMakeBorder(o, 4, 4, 4, 4, cv2.BORDER_CONSTANT, value=(0, 0, 0, 0))); return o.shape
for k, pts in AT.items():
    ids = [lab[y, x] for x, y in pts]; assert all(ids), k; print(k, cut(k, ids)[:2])
print("Logo", cut("Logo", [i for i in range(1, n) if st[i, 4] > 30 and st[i, 0] >= 302 and st[i, 0] + st[i, 2] < 1070 and st[i, 1] + st[i, 3] < 292 and st[i, 1] < 230])[:2])
