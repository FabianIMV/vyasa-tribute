"""Acuarela por capas.

Cada forma es una máscara que se tiñe sobre papel blanco. El pigmento absorbe luz
(ley de Beer-Lambert), así que las capas se oscurecen al superponerse, como en un
lavado real. Encima van el temblor del borde, la línea oscura donde se seca el
charco, las nubes de pigmento y el grano del papel.
"""
import re
import numpy as np
import skia
from scipy.ndimage import gaussian_filter, map_coordinates, zoom


def _ruido(alto, ancho, escala, rng):
    a, b = max(4, int(alto / escala) + 4), max(4, int(ancho / escala) + 4)
    n = zoom(rng.standard_normal((a, b)), (alto / (a - 3), ancho / (b - 3)), order=3)[:alto, :ancho]
    return (n - n.mean()) / (n.std() + 1e-9)


class Lienzo:
    def __init__(self, ancho, alto, semilla=7, papel=(.985, .975, .955)):
        self.W, self.H = ancho, alto
        self.rng = np.random.default_rng(semilla)
        self.img = np.ones((alto, ancho, 3), np.float32) * np.array(papel, np.float32)
        r = self.rng
        self.nube = (.6 * _ruido(alto, ancho, 260, r) + .45 * _ruido(alto, ancho, 90, r) + .25 * _ruido(alto, ancho, 34, r)).astype(np.float32)
        self.dx = (.7 * _ruido(alto, ancho, 38, r) + .5 * _ruido(alto, ancho, 11, r)).astype(np.float32)
        self.dy = (.7 * _ruido(alto, ancho, 38, r) + .5 * _ruido(alto, ancho, 11, r)).astype(np.float32)
        g = gaussian_filter(r.standard_normal((alto, ancho)), .8)
        g2 = gaussian_filter(r.standard_normal((alto, ancho)), 2.2)
        self.grano = (.6 * g / g.std() + .6 * g2 / g2.std()).astype(np.float32)

    # ── máscaras ──
    def _raster(self, pintar):
        s = np.zeros((self.H, self.W, 4), np.uint8)
        sup = skia.Surface(s)
        pintar(sup.getCanvas())
        sup.flushAndSubmit() if hasattr(sup, 'flushAndSubmit') else None
        return s[..., 3].astype(np.float32) / 255

    def relleno(self, *formas, m=None):
        def f(c):
            if m is not None: c.concat(m)
            p = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
            for x in formas: c.drawPath(camino(x), p)
        return self._raster(f)

    def trazo(self, *formas, g=3, m=None):
        """Línea de pincel: gruesa al centro y afinada en las puntas."""
        def f(c):
            if m is not None: c.concat(m)
            p = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
            for x in formas:
                x, gg = x if isinstance(x, tuple) else (x, g)
                med = skia.PathMeasure(camino(x), False)
                L = med.getLength(); n = max(8, int(L / max(.6, gg * .3)))
                for i in range(n + 1):
                    t = i / n
                    pos = med.getPosTan(L * t)
                    q = pos[0] if isinstance(pos, tuple) else pos
                    c.drawCircle(q.x(), q.y(), gg * .5 * (.22 + .78 * np.sin(np.pi * min(1, .12 + t * .88)) ** .6), p)
        return self._raster(f)

    def toques(self, lista, m=None):
        """Muchas pinceladas cortas: (x, y, largo, ancho, ángulo)."""
        def f(c):
            if m is not None: c.concat(m)
            p = skia.Paint(AntiAlias=True, Color=0xFFFFFFFF)
            for x, y, a, b, ang in lista:
                c.save(); c.translate(float(x), float(y)); c.rotate(float(ang))
                q = skia.Path(); q.moveTo(-a / 2, 0); q.quadTo(0, -b, a / 2, 0); q.quadTo(0, b, -a / 2, 0)
                c.drawPath(q, p); c.restore()
        return self._raster(f)

    # ── pigmento ──
    def _caja(self, mask, margen):
        ys, xs = np.where(mask.max(1) > 0)[0], np.where(mask.max(0) > 0)[0]
        if not len(ys): return None
        return (slice(max(0, ys[0] - margen), min(self.H, ys[-1] + margen + 1)),
                slice(max(0, xs[0] - margen), min(self.W, xs[-1] + margen + 1)))

    def _mojar(self, mask, tiembla, sangrado):
        s = self._caja(mask, int(tiembla * 4 + sangrado * 4 + 14))
        if s is None: return None, None
        k = mask[s]
        if tiembla:
            yy, xx = np.mgrid[0:k.shape[0], 0:k.shape[1]].astype(np.float32)
            k = map_coordinates(k, [yy + self.dy[s] * tiembla, xx + self.dx[s] * tiembla], order=1, mode='nearest')
        if sangrado: k = gaussian_filter(k, sangrado)
        return s, k

    def mancha(self, mask, color, d=1., tiembla=2.2, sangrado=.7, borde=.4, varia=.28, grano=.07, grad=None, ancho_borde=5):
        s, k = self._mojar(mask, tiembla, sangrado)
        if s is None: return self
        dens = k * np.clip(1 + varia * self.nube[s], .15, 2.4)
        if borde: dens = dens + borde * np.clip(k - gaussian_filter(k, ancho_borde), 0, 1) * 2 * k
        dens = dens * (1 + grano * self.grano[s])
        if grad is not None: dens = dens * grad[s]
        self.img[s] *= np.power(np.array(color, np.float32), np.clip(d * dens, 0, 6)[..., None])
        return self

    def reserva(self, mask, k=1., color=(.985, .975, .955), tiembla=1.2, sangrado=.8, grad=None):
        """Levantar pigmento: deja ver el papel (o un blanco cubriente) en esa forma."""
        s, q = self._mojar(mask, tiembla, sangrado)
        if s is None: return self
        q = np.clip(q * k, 0, 1)
        if grad is not None: q = q * grad[s]
        self.img[s] = self.img[s] * (1 - q[..., None]) + np.array(color, np.float32) * q[..., None]
        return self

    # ── degradados ──
    def vert(self, *paradas):
        """Degradado vertical a partir de pares (altura 0-1, valor)."""
        y = np.linspace(0, 1, self.H)
        v = np.interp(y, [p[0] for p in paradas], [p[1] for p in paradas])
        return np.repeat(v[:, None], self.W, 1).astype(np.float32)

    def halo(self, cx, cy, r, pot=1.):
        yy, xx = np.mgrid[0:self.H, 0:self.W].astype(np.float32)
        return np.clip(1 - np.hypot(xx - cx, yy - cy) / r, 0, 1) ** pot

    def todo(self): return np.ones((self.H, self.W), np.float32)

    def guardar(self, ruta, calidad=82, tam=None):
        from PIL import Image
        a = self.img * (1 + .012 * self.grano[..., None])
        im = Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype(np.uint8))
        if tam: im = im.resize(tam, Image.LANCZOS)
        im.save(ruta, quality=calidad, method=6) if ruta.endswith('webp') else im.save(ruta, quality=calidad)


# ── geometría ──
def mat(x=0, y=0, s=1., espejo=False, rot=0):
    m = skia.Matrix(); m.setTranslate(float(x), float(y))
    m.preRotate(float(rot)); m.preScale(float(-s if espejo else s), float(s))
    return m


_TOK = re.compile(r'[MLCQZ]|-?\d*\.?\d+')


def camino(x):
    """Mini SVG absoluto: M L C Q Z. También acepta listas de puntos (curva suave cerrada)."""
    if isinstance(x, skia.Path): return x
    p = skia.Path()
    if not isinstance(x, str):
        pts = list(x); n = len(pts)
        med = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
        p.moveTo(*map(float, med(pts[-1], pts[0])))
        for i in range(n):
            q = med(pts[i], pts[(i + 1) % n]); p.quadTo(*map(float, pts[i]), *map(float, q))
        p.close(); return p
    t = _TOK.findall(x); i = 0; op = None
    lee = lambda n: [float(v) for v in t[i:i + n]]
    while i < len(t):
        if t[i].isalpha(): op = t[i]; i += 1
        if op == 'Z': p.close(); continue
        n = {'M': 2, 'L': 2, 'Q': 4, 'C': 6}[op]
        v = lee(n); i += n
        {'M': p.moveTo, 'L': p.lineTo, 'Q': p.quadTo, 'C': p.cubicTo}[op](*v)
        if op == 'M': op = 'L'
    return p


def elipse(cx, cy, rx, ry):
    p = skia.Path(); p.addOval(skia.Rect.MakeLTRB(cx - rx, cy - ry, cx + rx, cy + ry)); return p
