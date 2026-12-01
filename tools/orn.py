"""Adornos do Álvaro: traço tirado da arte dele.
- floral: "Minimalismo autoral" (post 021, slide 7), traço preto sobre brilho cinza.
- cobra: serpente em grafite (reel 171, quadro de 22 s), Real-ESRGAN x4 antes.
Rodar da pasta Alvaro Borges: python tools/orn.py  (site/tools)
"""
import os, sys
import cv2
import numpy as np

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
ORN = os.path.join(RAIZ, "_ref", "orn")
OUT = os.path.join(RAIZ, "site", "img", "orn")
os.makedirs(OUT, exist_ok=True)
COR = (220, 230, 236)  # BGR do osso #ece6dc


def limpa(a, area):
    m = (a > .25).astype(np.uint8)
    n, lab, st, _ = cv2.connectedComponentsWithStats(m, 8)
    keep = np.zeros(n, bool)
    keep[1:] = st[1:, cv2.CC_STAT_AREA] > area
    k = keep[lab]
    k = cv2.dilate(k.astype(np.uint8), np.ones((7, 7))) > 0
    return np.where(k, a, 0)


def salva(a, nome, alt):
    ys, xs = np.nonzero(a > .12)
    p = 30
    a = a[max(ys.min() - p, 0):ys.max() + p, max(xs.min() - p, 0):xs.max() + p]
    a8 = (np.clip(a, 0, 1) * 255).astype(np.uint8)
    rgba = np.dstack([np.full_like(a8, COR[0]), np.full_like(a8, COR[1]), np.full_like(a8, COR[2]), a8])
    s = alt / a8.shape[0]
    rgba = cv2.resize(rgba, (int(a8.shape[1] * s), alt), interpolation=cv2.INTER_AREA)
    cv2.imwrite(os.path.join(ORN, nome + ".png"), rgba)
    cv2.imwrite(os.path.join(OUT, nome + ".webp"), rgba, [cv2.IMWRITE_WEBP_QUALITY, 90])
    # prova em fundo escuro
    bg = np.full(rgba.shape[:2] + (3,), (12, 12, 13), np.float32)
    al = rgba[..., 3:4] / 255.0
    prova = bg * (1 - al) + rgba[..., :3] * al
    cv2.imwrite(os.path.join(ORN, nome + "-prova.jpg"), prova.astype(np.uint8))
    print(nome, rgba.shape)


# ---------- floral ----------
im = cv2.imread(os.path.join(ORN, "floral-x4.png"))
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
bg = cv2.GaussianBlur(g, (0, 0), 40)
r = g / (bg + 1)
ink = np.clip((0.86 - r) / 0.30, 0, 1)
# só onde há brilho cinza (o fundo preto não tem traço)
ink[bg < 28] = 0
ink = limpa(ink, 300)
ink = cv2.GaussianBlur(ink, (0, 0), 1.0)
salva(np.clip(ink ** .8 * 1.1, 0, 1), "floral", 1600)

# ---------- serpente ----------
im = cv2.imread(os.path.join(ORN, "cobra-x4.png"))
g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY).astype(np.float32)
bg = cv2.GaussianBlur(g, (0, 0), 60)
r = g / (bg + 1)
ink = np.clip((0.88 - r) / 0.36, 0, 1)
pts = np.array([(280, 70), (420, 60), (398, 140), (465, 205), (515, 238), (540, 300), (568, 400), (590, 470),
                (600, 520), (565, 600), (640, 620), (668, 680), (690, 900), (640, 1000), (560, 1080), (420, 1150), (330, 1230), (300, 1280), (235, 1280),
                (250, 1200), (330, 1100), (450, 1040), (470, 960), (330, 885), (160, 885), (95, 720), (95, 520),
                (190, 445), (80, 425), (18, 380), (18, 240), (110, 212), (200, 198), (250, 160)], np.float32) * 4
m = np.zeros(g.shape, np.float32)
cv2.fillPoly(m, [pts.astype(np.int32)], 1)
m = cv2.GaussianBlur(m, (0, 0), 10)
ink = ink * m
ink = limpa(ink, 900)
ink = cv2.GaussianBlur(ink, (0, 0), 1.4)
salva(np.clip(ink ** .8 * 1.1, 0, 1), "cobra", 2200)

# ---------- assinatura (para o Sobre) ----------
x0, y0, x1, y1 = 580 * 4, 1100 * 4, 712 * 4, 1225 * 4
s = g[y0:y1, x0:x1]
b2 = cv2.GaussianBlur(s, (0, 0), 30)
a = np.clip((0.80 - s / (b2 + 1)) / 0.30, 0, 1)
a = limpa(a, 400)
a = cv2.GaussianBlur(a, (0, 0), 1.0)
salva(a, "assinatura", 300)
