"""Prepara as imagens do site do Álvaro Borges a partir de _ref/.
Rodar: python site/tools/prep.py  (da pasta Alvaro Borges)
"""
import json, os, subprocess, sys
from PIL import Image, ImageFilter

RAIZ = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
REF = os.path.join(RAIZ, "_ref")
SITE = os.path.join(RAIZ, "site")
sys.path.insert(0, REF)
from obras import OBRAS  # noqa
from sel import fpath  # noqa

ESR = os.path.expanduser("~/Documents/L R G Z/Ferramentas/ferramentas/realesrgan")
TMP = os.path.join(REF, "tmp")
os.makedirs(TMP, exist_ok=True)


def out(p):
    p = os.path.join(SITE, p)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def x4(src, nome):
    o = os.path.join(TMP, nome + "-x4.png")
    if not os.path.exists(o):
        i = os.path.join(TMP, nome + ".png")
        src.convert("RGB").save(i)
        subprocess.run([os.path.join(ESR, "realesrgan-ncnn-vulkan.exe"), "-i", i, "-o", o, "-n", "realesrgan-x4plus",
                        "-m", os.path.join(ESR, "models")], capture_output=True)
    return Image.open(o)


def corta(im, ratio, cx=0.5, cy=0.5):
    w, h = im.size
    if w / h > ratio:
        nw = round(h * ratio)
        x = int(min(max(cx * w - nw / 2, 0), w - nw))
        return im.crop((x, 0, x + nw, h))
    nh = round(w / ratio)
    y = int(min(max(cy * h - nh / 2, 0), h - nh))
    return im.crop((0, y, w, y + nh))


def salva(im, path, w, q=82):
    im = im.convert("RGB")
    if im.width != w:
        im = im.resize((w, round(im.height * w / im.width)), Image.LANCZOS)
    im.save(path, "WEBP", quality=q, method=6)
    return im


# centro do recorte 4:5 por peça (padrão 0.5, 0.45)
CENTRO = {"120_1": (.5, .4), "120_3": (.5, .42), "055_3": (.5, .5), "120_6": (.5, .45), "120_9": (.5, .5),
          "210_1": (.5, .4), "238_1": (.5, .45), "269": (.5, .4), "230": (.5, .4), "256_1": (.5, .45)}


def fonte(k):
    hd = os.path.join(REF, "hd", k + ".jpg")
    return Image.open(hd if os.path.exists(hd) else fpath(k))


# ---------- portfólio ----------
dados = []
for k, f, t in OBRAS:
    im = fonte(k).convert("RGB")
    cx, cy = CENTRO.get(k, (.5, .45))
    im = corta(im, 4 / 5, cx, cy)
    if im.width < 1100:
        im = x4(im, "p" + k)
    salva(im, out(f"img/p/{k}.webp"), 720, 80)
    salva(im, out(f"img/g/{k}.webp"), 1280, 84)
    dados.append({"c": k, "f": f, "t": t})
with open(out("js/obras.js"), "w", encoding="utf8") as fh:
    fh.write("window.OBRAS=" + json.dumps(dados, ensure_ascii=False) + ";\n")
print("obras", len(dados))

# ---------- hero: 4 obras em 1200x1500 ----------
HERO = {"pieta": ("120_1", .5, .40), "ceia": ("120_3", .5, .42), "cristo": ("057_3", .52, .5), "bracos": ("055_3", .5, .5)}
for nome, (k, cx, cy) in HERO.items():
    p = os.path.join(REF, "heroimg", k + "-x4.png")
    im = Image.open(p if os.path.exists(p) else os.path.join(REF, "heroimg", k + ".png")).convert("RGB")
    im = corta(im, 4 / 5, cx, cy)
    salva(im, out(f"img/h/{nome}.webp"), 1200, 86)
print("hero ok")

# ---------- retrato (metade direita da arte 030_1) ----------
im = Image.open(fpath("030_1")).convert("RGB").crop((548, 0, 1080, 1064))
im = x4(im, "sobre")
salva(im, out("img/sobre.webp"), 900, 84)

# ---------- cicatrizadas (destaque, sem o texto do story) ----------
CIC = {"1": ("cicat/01.jpg", 0, .84), "2": ("cicat/03.jpg", 0, .84), "3": ("cicat/05.jpg", 0, .80)}
for n, (f, y0, y1) in CIC.items():
    im = Image.open(os.path.join(REF, "ig", "destaques", f)).convert("RGB")
    w, h = im.size
    im = im.crop((0, int(h * y0), w, int(h * y1)))
    im = corta(im, 4 / 5, .5, .45)
    im = x4(im, "cic" + n)
    salva(im, out(f"img/cic/{n}.webp"), 900, 82)

# ---------- estúdio (destaque LOCAL, sala sem as legendas) ----------
im = Image.open(os.path.join(REF, "ig", "destaques", "local", "04.jpg")).convert("RGB")
w, h = im.size
im = im.crop((0, int(h * .2), w, int(h * .76)))
im = corta(im, 4 / 3, .5, .5)
im = x4(im, "estudio")
salva(im, out("img/estudio.webp"), 1200, 82)

# ---------- og ----------
im = Image.open(os.path.join(REF, "heroimg", "120_1-x4.png")).convert("RGB")
im = corta(im, 1200 / 630, .5, .32)
salva(im, out("img/og.jpg").replace(".jpg", ".webp"), 1200)
im.resize((1200, 630), Image.LANCZOS).save(out("img/og.jpg"), quality=84)
print("ok")
