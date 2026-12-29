"""Las pinturas del sitio. Uso: python3 escenas.py [nombre …]   (sin nombres, todas)."""
import sys, os
import numpy as np
from scipy.ndimage import minimum_filter1d
from acuarela import Lienzo, mat, elipse, _ruido
from figuras import *

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
fila = lambda L: np.mgrid[0:L.H, 0:L.W][0]


def cresta(L, y, amp, esc, semilla, abajo=None):
    """Línea de cerros: devuelve la máscara desde la cresta hacia abajo."""
    r = np.random.default_rng(semilla)
    n = (_ruido(4, L.W, esc, r)[1] + .4 * _ruido(4, L.W, esc / 3.2, r)[1] + .12 * _ruido(4, L.W, esc / 12, r)[1])
    yy = fila(L); k = np.clip(yy - (y - n[None] * amp), 0, 1).astype(np.float32)
    if abajo: k *= np.clip(1 - (yy - y) / abajo, 0, 1) ** 1.3
    return k


def bosque(L, y, alto, n, semilla, x0=0, x1=None):
    """Franja de árboles lejanos hechos de toques redondos; se deshacen en niebla por abajo."""
    r = np.random.default_rng(semilla); x1 = x1 or L.W; t = []
    for x in np.sort(r.uniform(x0, x1, n)):
        h, w = alto * r.uniform(.45, 1.1), alto * r.uniform(.35, .7)
        for _ in range(26):
            a, q = r.uniform(0, 6.28), r.uniform(0, 1) ** .5
            s = alto * r.uniform(.10, .26)
            t.append((x + np.cos(a) * q * w * .5, y - h * .62 + np.sin(a) * q * h * .42, s * 1.5, s, r.uniform(0, 180)))
        t.append((x, y - h * .2, h * .7, alto * .05, 90))
    return L.toques(t) * np.clip((y - fila(L)) / alto * 1.25 + .12, 0, 1)


def juncos(L, zonas, semilla, alto, g=3):
    r = np.random.default_rng(semilla); t = []
    for x0, x1, y0, y1, n in zonas:
        for _ in range(n):
            x, y, h, c = r.uniform(x0, x1), r.uniform(y0, y1), alto * r.uniform(.5, 1.2), r.normal(0, .28)
            t.append((f'M{x},{y} Q{x+c*h*.2},{y-h*.6} {x+c*h},{y-h}', g * r.uniform(.6, 1.4)))
    return L.trazo(*t)


def ondas(L, hz, oscuro, claro, n=90, u=1., semilla=8, d=.45, k=.55):
    """Pinceladas horizontales del agua: unas tiñen y otras levantan pigmento."""
    r = np.random.default_rng(semilla); t = []
    for _ in range(n):
        p = r.uniform(0, 1) ** 1.2
        t.append((r.uniform(0, L.W), hz + p * (L.H - hz), (90 + 300 * p) * u * r.uniform(.5, 1), (2.5 + 4.5 * p) * u, 0))
    c = int(n * .6)
    L.mancha(L.toques(t[:c]), oscuro, d, tiembla=2, sangrado=1.4, borde=.1)
    L.reserva(L.toques(t[c:]), k, color=claro, sangrado=1.2)


def bruma(L, y, alto, k, color):
    L.reserva((np.exp(-((fila(L) - y) / alto) ** 2) * np.clip(.7 + .35 * L.nube, 0, 1)).astype(np.float32), k, color=color, tiembla=0, sangrado=6)


def tierra(L, forma, color, sombra, y, tiembla=4, k=.85):
    m = L.relleno(forma)
    L.reserva(m, k, tiembla=tiembla)
    L.mancha(m, color, 1, tiembla=tiembla, sangrado=1, borde=.55, varia=.4)
    L.mancha(m, sombra, 1, tiembla=tiembla + 2, sangrado=9, borde=0, grad=L.vert((y, 0), (min(1, y + .16), 1.2), (1, 1.3)))
    return m


def hierba(L, zona, x0, x1, y0, y1, n, color, semilla, u=1., d=.8):
    r = np.random.default_rng(semilla)
    t = [(f'M{x},{y} Q{x+r.normal(0,4)*u},{y-14*u} {x+r.normal(0,12)*u},{y-r.uniform(14,34)*u}', 2.4 * u) for x, y in zip(r.uniform(x0, x1, n), r.uniform(y0, y1, n))]
    L.mancha(L.trazo(*t) * zona, color, d, tiembla=1, sangrado=.5, borde=0)


def hojas_escritas(L, x, y, n, w, e=1., semilla=2, cordon=False):
    """Manuscrito de hojas de palma, una sobre otra."""
    r = np.random.default_rng(semilla)
    for i in range(n):
        q, v = r.normal(0, 7) * e, y - i * 9 * e
        h = L.relleno(f'M{x+q},{v} L{x+w+q},{v-4*e} L{x+w+1+q},{v+5*e} L{x+q+1},{v+9*e} Z')
        L.reserva(h, .95, tiembla=.4); L.mancha(h, HOJA, 1.1, tiembla=.4, sangrado=.4, borde=.7, ancho_borde=3)
    if cordon:
        L.mancha(L.trazo(*[f'M{x+w*k},{y+12*e} L{x+w*k},{y-n*9*e}' for k in (.34, .66)], g=5 * e), (.70, .20, .14), 1.4, tiembla=.6, sangrado=.5, borde=0)


def suelo_sombra(L, cx, cy, rx, ry, color, d=1.1):
    L.mancha(L.relleno(elipse(cx, cy, rx, ry)), color, d, tiembla=2, sangrado=7, borde=0)


def luna(L, x, y, R, brillo=.75, halo=6.):
    L.reserva(L.halo(x, y, R * halo, 1.7), brillo, color=(1, .92, .78))
    k = L.relleno(elipse(x, y, R, R))
    L.reserva(k, 1, color=(1, .97, .86), tiembla=1); L.mancha(k, (.98, .84, .54), .55, tiembla=1, sangrado=1, borde=.5, varia=.5, ancho_borde=12)
    r = np.random.default_rng(5)
    mares = [(x + r.uniform(-.5, .5) * R, y + r.uniform(-.5, .5) * R, R * r.uniform(.3, .8), R * r.uniform(.2, .45), r.uniform(0, 180)) for _ in range(9)]
    L.mancha(L.toques(mares) * k, (.92, .74, .56), .32, tiembla=4, sangrado=R * .05, borde=.1)


def crepusculo(ancho, alto, vertical, ruta):
    """La llegada: luna llena de Ashadha, nubes de monzón y Vyasa en su isla del Yamuna."""
    L = Lienzo(ancho, alto, 19); u = alto / 1250 if not vertical else ancho / 1000
    hz = (.60 if not vertical else .655) * alto; f = hz / alto
    lx, ly, R = (.640 * ancho, .400 * alto, 225 * u) if not vertical else (.56 * ancho, .545 * alto, 200 * u)
    L.mancha(L.todo(), (.56, .36, .60), 1, borde=0, varia=.4, grad=L.vert((0, 1.05), (f * .5, .62), (f * .9, .22), (f, .3), (1, 1.0)))
    L.mancha(L.todo(), (.98, .56, .44), 1, borde=0, varia=.35, grad=L.vert((0, .12), (f * .4, .38), (f * .85, .85), (f, .8), (f + .15, .45), (1, .25)))
    # nubes de lluvia que se deshacen
    r = np.random.default_rng(12); t = []
    for _ in range(7 if not vertical else 6):
        cx, cy = r.uniform(0, ancho), r.uniform(.02, .30) * alto
        for _ in range(16): t.append((cx + r.normal(0, 150) * u, cy + r.normal(0, 26) * u, r.uniform(120, 330) * u, r.uniform(22, 60) * u, r.normal(0, 5)))
    L.mancha(L.toques(t), (.62, .46, .64), .5, tiembla=9, sangrado=13 * u, borde=.1, varia=.5)
    luna(L, lx, ly, R)
    agua = (fila(L) > hz).astype(np.float32)
    L.mancha(cresta(L, hz * .90, 30 * u, 420 * u, 6, 220 * u) * (1 - agua), (.66, .50, .68), .75, tiembla=1.5, sangrado=1.5, borde=.12)
    L.mancha(bosque(L, hz + 3, 110 * u, int(ancho / (34 * u)), 22), (.48, .36, .54), .7, tiembla=2, sangrado=1.4, borde=.15)
    L.mancha(agua, (.50, .36, .58), .6, tiembla=0, borde=0, varia=.4)
    bruma(L, hz, 28 * u, .85, (1, .90, .84))
    ondas(L, hz, (.40, .27, .50), (1, .84, .74), 110, u)
    # la luna en el agua
    r = np.random.default_rng(3); t = []
    for _ in range(80):
        k = r.uniform(0, 1) ** 1.1; t.append((lx + r.normal(0, 40 + 60 * k) * u, hz + 12 * u + k * (alto - hz) * .8, (60 + 150 * k) * u * r.uniform(.4, 1.2), (3.5 + 6 * k) * u, 0))
    L.reserva(L.toques(t), .72, color=(1, .92, .72), sangrado=1.4)
    if not vertical:
        o = f'M{.42*ancho},{.90*alto} C{.48*ancho},{.835*alto} {.56*ancho},{.80*alto} {.66*ancho},{.80*alto} L{.78*ancho},{.80*alto} C{.88*ancho},{.79*alto} {.95*ancho},{.765*alto} {ancho+20},{.755*alto} L{ancho+20},{1.03*alto} L{.50*ancho},{1.03*alto} C{.44*ancho},{.985*alto} {.40*ancho},{.94*alto} {.42*ancho},{.90*alto} Z'
        px, py, s = .640 * ancho - 190 * 1.12 * u, .885 * alto, 1.12 * u
        zonas = [(.425 * ancho, .53 * ancho, .90 * alto, 1.03 * alto, 54), (.88 * ancho, ancho, .97 * alto, 1.07 * alto, 40)]
    else:
        o = f'M-20,{.86*alto} C{.15*ancho},{.838*alto} {.4*ancho},{.83*alto} {.62*ancho},{.835*alto} C{.86*ancho},{.845*alto} {.99*ancho},{.875*alto} {.94*ancho},{.92*alto} C{.9*ancho},{.96*alto} {.84*ancho},{alto} {.82*ancho},{1.03*alto} L-20,{1.03*alto} Z'
        s = 1.18 * u; px, py = .56 * ancho - 205 * s, .915 * alto
        zonas = [(.82 * ancho, .98 * ancho, .95 * alto, 1.03 * alto, 40), (0, .12 * ancho, .97 * alto, 1.05 * alto, 26)]
    rng = np.random.default_rng(33); H3 = ((.62, .56, .50), (.36, .34, .42), (.24, .20, .32))
    if vertical: rama(L, ancho + 10, .01 * alto, -1, 460 * u, rng, u, H3)
    k = tierra(L, o, (.66, .50, .40), (.38, .28, .40), .80 if not vertical else .84)
    if not vertical: arbol(L, 1.005 * ancho, .80 * alto, .70 * alto, np.random.default_rng(8), lado=1, tronco=(.40, .28, .34), hojas=H3, copa=1.1)
    hierba(L, k, .4 * ancho if not vertical else 0, ancho, .82 * alto, alto, 380, (.34, .30, .34), 3, u)
    suelo_sombra(L, px + 200 * s, py + 2, 190 * s, 15 * s, (.28, .20, .28))
    vyasa(L, mat(px, py - 400 * s, s), s)
    hojas_escritas(L, px + 372 * s, py - 4 * u, 6, 118 * s, s * .9)
    L.mancha(juncos(L, zonas, 5, 160 * u, 4 * u), (.30, .20, .34), .95, tiembla=1, sangrado=.5, borde=.2)
    L.guardar(os.path.join(SAL, ruta), 84)


def niebla():
    """El río donde nació. La niebla la pone y la quita el navegador (js/niebla.js)."""
    W, H = 1800, 1350; L = Lienzo(W, H, 47); hz = .52 * H
    L.mancha(L.todo(), (.60, .76, .66), 1, borde=0, varia=.3, grad=L.vert((0, .55), (.4, .25), (.52, .2), (.7, .7), (1, 1.25)))
    L.mancha(L.todo(), (.98, .86, .56), .7, borde=0, varia=.3, grad=L.vert((0, .4), (.45, 1), (.6, .5), (1, .2)))
    L.mancha(cresta(L, hz * .84, 34, 420, 9, 230), (.62, .74, .70), .7, tiembla=1.5, sangrado=1.5, borde=.1)
    L.mancha(bosque(L, hz + 3, 130, 50, 5), (.42, .60, .52), .7, tiembla=2, sangrado=1.4, borde=.15)
    bruma(L, hz, 28, .8, (.98, .97, .90))
    ondas(L, hz, (.34, .52, .48), (.96, .98, .90), 100)
    # la isla
    o = f'M770,{.70*H} C860,{.655*H} 1010,{.64*H} 1180,{.645*H} C1380,{.65*H} 1560,{.675*H} 1640,{.71*H} C1560,{.755*H} 1330,{.765*H} 1130,{.76*H} C960,{.758*H} 800,{.74*H} 770,{.70*H} Z'
    L.mancha(L.toques([(1200, .765 * H + i * 13, 860 - i * 90, 7, 0) for i in range(8)]), (.36, .50, .42), .7, tiembla=2, sangrado=2, borde=0)
    k = tierra(L, o, (.72, .68, .40), (.44, .48, .32), .66)
    arbol(L, 1440, .69 * H, 500, np.random.default_rng(12), lado=-1, hojas=((.60, .72, .42), (.34, .52, .36), (.20, .38, .30)))
    hierba(L, k, 780, 1640, .66 * H, .76 * H, 260, (.36, .46, .28), 3)
    suelo_sombra(L, 1096, .716 * H, 70, 9, (.36, .36, .26))
    nino_de_pie(L, mat(1090, .715 * H, .95), .95)
    # la barquera
    bx, by, s = 690, .815 * H, 1.02
    L.mancha(L.toques([(bx, by + 8 + i * 14, (480 - i * 48) * s, 8, 0) for i in range(8)]), (.30, .36, .34), .75, tiembla=2, sangrado=2, borde=0)
    L.mancha(L.trazo(f'M{bx-46},{by-300} L{bx-152},{by+96}', g=8), (.42, .30, .22), 1.3, tiembla=.6, sangrado=.5, borde=.2)
    mujer(L, mat(bx - 262 * .92, by - 14 - 400 * .92, .92), .92, S=(.90, .42, .28), S2=(.66, .22, .18), P=(.66, .43, .32))
    barca(L, mat(bx, by, s), s)
    L.mancha(L.trazo(f'M{bx-112},{by-44} L{bx-152},{by+96}', g=8), (.42, .30, .22), 1.3, tiembla=.6, sangrado=.5, borde=.2)
    L.mancha(juncos(L, [(-10, 260, .97 * H, 1.05 * H, 44), (1560, W, .97 * H, 1.05 * H, 44), (1480, 1640, .71 * H, .76 * H, 22)], 5, 170, 4), (.28, .42, .34), .95, tiembla=1, sangrado=.5, borde=.2)
    L.guardar(os.path.join(SAL, 'niebla.webp'), 80)


# Los ríos de los Vedas. js/vedas.js usa la misma curva para llevar las sílabas.
RIOS, UNO = (560, 742, 924, 1106), 833


def cauce(x, k):
    return RIOS[k] + 24 * np.sin(x / 210 + k * 1.7)


def vedas(separado, ruta):
    W, H = 1800, 1350; L = Lienzo(W, H, 61); y0 = 440
    L.mancha(L.todo(), (.98, .80, .50), 1, borde=0, varia=.3, grad=L.vert((0, .75), (.2, .55), (.33, .25), (.36, 0), (1, 0)))
    L.mancha(L.todo(), (.58, .74, .80), 1, borde=0, varia=.3, grad=L.vert((0, .45), (.2, .15), (.3, 0), (1, 0)))
    # los Himalayas, de donde bajan
    r = np.random.default_rng(4)
    for base, alto, n, col, d in ((y0 - 20, 190, 9, (.66, .74, .82), .8), (y0, 130, 11, (.56, .64, .70), .9)):
        for x in np.linspace(-60, W + 60, n) + r.normal(0, 40, n):
            h, w = alto * r.uniform(.7, 1.15), alto * r.uniform(1., 1.5)
            m = L.relleno(f'M{x-w},{base} L{x-w*.42},{base-h*.55} L{x-w*.24},{base-h*.62} L{x},{base-h} L{x+w*.2},{base-h*.66} L{x+w*.46},{base-h*.5} L{x+w},{base} Z')
            L.reserva(m, .8, tiembla=2); L.mancha(m, col, d * .55, tiembla=3, sangrado=1, borde=.4, varia=.5)
            L.mancha(L.relleno(f'M{x},{base-h} L{x+w*.2},{base-h*.66} L{x+w*.46},{base-h*.5} L{x+w},{base} L{x+w*.1},{base} L{x-w*.1},{base-h*.5} Z'), col, d * .8, tiembla=4, sangrado=3, borde=0)
    llano = np.clip(fila(L) - (y0 - 8 + 8 * np.sin(np.arange(W) / 170))[None], 0, 1).astype(np.float32)
    L.reserva(llano, .95, tiembla=2)
    L.mancha(llano, (.88, .74, .40), 1, tiembla=3, borde=.3, varia=.4)
    L.mancha(llano, (.62, .66, .36), .6, tiembla=0, borde=0, varia=.9)
    L.mancha(llano, (.70, .48, .28), 1, tiembla=0, borde=0, varia=.3, grad=L.vert((.7, 0), (1, 1.1)))
    bruma(L, y0, 22, .6, (1, .95, .84))
    xx = np.arange(W); yy = fila(L)
    if separado:
        a = np.clip((xx - 1500) / 300, 0, 1); a = a * a * (3 - 2 * a)
        m = np.zeros((H, W), np.float32)
        for k in range(4):
            c = cauce(xx, k) * (1 - a) + UNO * a; g = 50 + 7 * np.sin(xx / 130 + k * 2) + 60 * a
            m = np.maximum(m, np.clip(g[None] - np.abs(yy - c[None]) + .5, 0, 1))
    else:
        g = 262 + 16 * np.sin(xx / 190) + 9 * np.sin(xx / 71)
        m = np.clip(g[None] - np.abs(yy - (UNO + 16 * np.sin(xx / 330))[None]) + .5, 0, 1)
    m = m.astype(np.float32)
    L.reserva(m, .97, tiembla=5); L.mancha(m, (.40, .68, .74), .95, tiembla=5, sangrado=1, borde=.7, varia=.4, ancho_borde=9)
    r = np.random.default_rng(8)
    t = [(r.uniform(0, W), r.uniform(y0 + 60, H), r.uniform(70, 230), r.uniform(3, 6), 0) for _ in range(330)]
    L.mancha(L.toques(t[:190]) * m, (.36, .60, .68), .6, tiembla=2, sangrado=1.2, borde=.1)
    L.reserva(L.toques(t[190:]) * m, .5, color=(.95, 1, .98), sangrado=1.2)
    # árboles y hierba en las orillas
    seco = (m <= .01).astype(np.float32)
    lejos = minimum_filter1d(seco, 46, axis=0) > .5
    t = []; n = 0
    while n < 150:
        x, y = r.uniform(0, W), r.uniform(y0 + 24, H - 10)
        if not lejos[int(y), int(x)]: continue
        n += 1; s = 10 + 20 * (y - y0) / (H - y0)
        t += [(x + r.normal(0, s * .5), y - s * .8 + r.normal(0, s * .4), s * 1.5, s * .8, r.uniform(0, 180)) for _ in range(9)]
    L.mancha(L.toques(t), (.46, .58, .34), .9, tiembla=1.6, sangrado=.8, borde=.4)
    hierba(L, seco, 0, W, y0 + 30, H, 520, (.48, .42, .22), 6)
    L.guardar(os.path.join(SAL, ruta), 78)


def cueva():
    """El pacto: una cueva junto a los Himalayas. Las sílabas las pone js/dictado.js."""
    W, H = 1800, 1350; L = Lienzo(W, H, 73); s = .92; suelo = .875 * H
    L.mancha(L.todo(), (.46, .62, .80), 1, borde=0, varia=.3, grad=L.vert((0, .85), (.35, .35), (.6, .1), (1, .3)))
    L.mancha(L.todo(), (.98, .72, .62), 1, borde=0, varia=.3, grad=L.vert((0, 0), (.3, .35), (.55, .7), (1, .4)))
    r = np.random.default_rng(7)
    for cx, cy, w, h, c, d in ((640, .80 * H, 520, 560, (.62, .72, .84), .6), (1240, .80 * H, 560, 640, (.60, .70, .84), .7), (930, .82 * H, 470, 400, (.50, .62, .78), .8)):
        p = [(cx - w, cy), (cx - w * .55, cy - h * .46), (cx - w * .38, cy - h * .50), (cx - w * .16, cy - h * .84), (cx, cy - h), (cx + w * .14, cy - h * .78), (cx + w * .3, cy - h * .66), (cx + w * .5, cy - h * .40), (cx + w, cy)]
        m = L.relleno('M' + ' L'.join(f'{a},{b}' for a, b in p) + ' Z')
        L.reserva(m, .95, color=(1, .97, .95), tiembla=3); L.mancha(m, c, d * .5, tiembla=3, sangrado=1, borde=.5, varia=.5)
        m = L.relleno('M' + ' L'.join(f'{a},{b}' for a, b in p[4:]) + f' L{cx+w*.2},{cy} L{cx-w*.04},{cy-h*.42} L{cx+w*.05},{cy-h*.62} Z')
        L.mancha(m, c, d * 1.1, tiembla=4, sangrado=2.5, borde=.1)
    bruma(L, .76 * H, 60, .9, (1, .93, .90))
    # paredes de roca
    roca = (.40, .36, .46)
    borde = f'M-20,-20 L{W+20},-20 L{W+20},{H+20} L1560,{H+20} C1600,{.92*H} 1530,{.80*H} 1556,{.66*H} C1570,{.50*H} 1500,{.36*H} 1420,{.24*H} C1330,{.13*H} 1130,{.075*H} 900,{.07*H} C680,{.065*H} 480,{.13*H} 380,{.25*H} C300,{.38*H} 236,{.52*H} 254,{.68*H} C268,{.80*H} 200,{.92*H} 240,{H+20} L-20,{H+20} Z'
    k = L.relleno(borde); L.reserva(k, .97, tiembla=5)
    L.mancha(k, roca, 1.25, tiembla=5, sangrado=1.2, borde=.8, varia=.26, ancho_borde=26)
    L.mancha(L.trazo(*[(f'M{x},{y} Q{x+r.normal(0,30)},{y+90} {x+r.normal(0,60)},{y+r.uniform(120,300)}', r.uniform(5, 14)) for x, y in [(r.choice([r.uniform(0, 250), r.uniform(1580, W)]), r.uniform(0, H)) for _ in range(46)]]) * k, (.30, .24, .36), .6, tiembla=6, sangrado=2.5, borde=0)
    o = f'M-20,{.80*H} C200,{.835*H} 520,{.80*H} 900,{.806*H} C1280,{.80*H} 1600,{.835*H} {W+20},{.79*H} L{W+20},{H+20} L-20,{H+20} Z'
    tierra(L, o, (.60, .50, .50), (.30, .26, .38), .82, 5, .95)
    hierba(L, L.relleno(o), 0, W, .86 * H, H, 150, (.34, .30, .38), 5, 1, .6)
    for cx in (720, 1095): suelo_sombra(L, cx, suelo + 2, 160, 14, (.26, .20, .28))
    vyasa(L, mat(548, suelo - 400 * s, s), s, habla=True)
    ganesha(L, mat(1262, suelo - 400 * s, s, espejo=True), s)
    # lámpara y manta de hojas en blanco
    L.reserva(L.halo(1130, .945 * H, 230, 2) * L.vert((.80, 0), (.84, 1), (1, 1)), .5, color=(1, .80, .52))
    x, y = 1130, .968 * H
    L.mancha(L.relleno(f'M{x-34},{y-14} C{x-24},{y+12} {x+24},{y+12} {x+40},{y-16} Z'), (.52, .26, .16), 1.4, borde=.4)
    fl = f'M{x+14},{y-14} C{x-2},{y-30} {x+10},{y-46} {x+16},{y-64} C{x+28},{y-44} {x+36},{y-28} {x+14},{y-14} Z'
    L.reserva(L.relleno(fl), 1, color=(1, .95, .74)); L.mancha(L.relleno(fl), (1, .70, .26), .6, borde=.9, ancho_borde=8)
    L.guardar(os.path.join(SAL, 'cueva.webp'), 80)


def ganges():
    """La noche en que volvieron. Las figuras de luz salen del agua con js/regreso.js."""
    W, H = 2000, 1250; L = Lienzo(W, H, 91); hz = .47 * H
    L.mancha(L.todo(), (.20, .40, .46), 1, borde=0, varia=.24, grad=L.vert((0, 1.45), (.35, .95), (.47, .55), (.7, .85), (1, 1.4)))
    L.mancha(L.todo(), (.44, .46, .66), .7, borde=0, varia=.35, grad=L.vert((0, .9), (.4, .3), (1, .8)))
    r = np.random.default_rng(6)
    L.reserva(L.toques([(r.uniform(0, W), r.uniform(0, .40) * H, q := r.uniform(2, 5.5), q, 0) for _ in range(210)]), .85, color=(1, .97, .88), tiembla=0, sangrado=.5)
    L.mancha(cresta(L, hz * .92, 24, 460, 13, 160), (.30, .46, .54), .6, tiembla=1.5, sangrado=1.5, borde=.1)
    L.mancha(bosque(L, hz + 3, 90, 64, 14), (.16, .30, .38), .8, tiembla=2, sangrado=1.2, borde=.2)
    bruma(L, hz, 22, .55, (.74, .88, .84))
    L.reserva(L.halo(1150, .62 * H, 800, 1.6) * L.vert((.46, 0), (.50, 1), (1, .8)), .40, color=(.66, .90, .80))
    ondas(L, hz, (.14, .28, .36), (.72, .92, .84), 120, k=.4)
    o = f'M-20,{.83*H} C240,{.80*H} 520,{.835*H} 760,{.875*H} C1080,{.93*H} 1500,{.91*H} {W+20},{.86*H} L{W+20},{H+20} L-20,{H+20} Z'
    k = tierra(L, o, (.34, .42, .42), (.20, .26, .36), .84, 4, .6)
    hierba(L, k, 0, W, .86 * H, H, 340, (.12, .20, .26), 4)
    s = 1.02
    suelo_sombra(L, 430, .945 * H, 190, 14, (.14, .16, .24))
    vyasa(L, mat(236, .943 * H - 400 * s, s), s, habla=True, tela=(.84, .80, .66), tela2=(.50, .46, .50))
    # las que esperan en la orilla
    for x, y, q, S, S2 in ((840, .950, .62, (.90, .88, .84), (.56, .58, .66)), (930, .965, .66, (.86, .80, .74), (.52, .50, .58)), (1500, .955, .64, (.92, .86, .80), (.56, .52, .60)), (1590, .935, .58, (.80, .80, .82), (.48, .52, .62)), (1700, .95, .66, (.90, .84, .78), (.54, .50, .56))):
        suelo_sombra(L, x, y * H + 2, 56, 8, (.14, .16, .24)); esp = x > 1200
        mujer(L, mat(x + (160 if esp else -160) * q, y * H - 400 * q, q, espejo=esp), .7, S=S, S2=S2, oro=S2, P=(.60, .42, .34))
    L.mancha(juncos(L, [(-10, 200, .98 * H, 1.06 * H, 40), (W - 190, W, .98 * H, 1.06 * H, 34)], 6, 190, 5), (.10, .18, .24), 1., tiembla=1.4, sangrado=.6, borde=.2)
    L.guardar(os.path.join(SAL, 'ganges.webp'), 80)


def campo():
    """Kurukshetra después de la guerra: Vyasa con los brazos en alto."""
    W, H = 2000, 1300; L = Lienzo(W, H, 103); hz = .66 * H
    L.mancha(L.todo(), (.98, .66, .26), 1, borde=0, varia=.3, grad=L.vert((0, .95), (.4, .75), (.66, .5), (1, 1)))
    L.mancha(L.todo(), (.92, .46, .30), 1, borde=0, varia=.35, grad=L.vert((0, .55), (.35, .15), (.62, .2), (1, .7)))
    L.reserva(L.halo(1400, .52 * H, 720, 1.4), .72, color=(1, .95, .78))
    L.mancha(cresta(L, hz * .93, 20, 520, 3, 170), (.86, .58, .42), .6, tiembla=1.5, sangrado=2, borde=.1)
    o = f'M-20,{.70*H} C400,{.66*H} 900,{.71*H} 1300,{.695*H} C1600,{.69*H} 1800,{.71*H} {W+20},{.685*H} L{W+20},{H+20} L-20,{H+20} Z'
    k = tierra(L, o, (.80, .54, .30), (.52, .30, .24), .69, 4)
    r = np.random.default_rng(9)
    # flechas clavadas y dos ruedas de carro
    def flechas(n, x0, x1, y0, y1, a, c, d):
        t, p = [], []
        for x, y in zip(r.uniform(x0, x1, n), r.uniform(y0, y1, n)):
            if abs(x - 1400) < 150 and y < .93 * H: continue
            g = r.normal(.12, .28); h = a * r.uniform(.7, 1.1); q, w = x + np.sin(g) * h, y - np.cos(g) * h
            t.append((f'M{x},{y} L{q},{w}', 3.4 * a / 110)); p.append((q, w, a * .24, a * .07, np.degrees(np.arctan2(y - w, x - q))))
        L.mancha(L.trazo(*t), c, 1.1 * d, tiembla=.8, sangrado=.5, borde=0); L.mancha(L.toques(p), (.80, .20, .14), 1. * d, tiembla=.6, sangrado=.5, borde=.2)
    flechas(46, 0, W, .72 * H, .77 * H, 56, (.52, .34, .28), .8)
    def rueda(x, y, R, ang):
        m = mat(x, y, R / 100, rot=ang)
        ar = np.clip(L.relleno(elipse(0, 0, 100, 92), m=m) - L.relleno(elipse(0, 0, 84, 76), m=m), 0, 1)
        ra = L.trazo(*[f'M{np.cos(a)*14},{np.sin(a)*14} L{np.cos(a)*90},{np.sin(a)*82}' for a in np.linspace(0, 6.283, 9)[:-1]], g=9, m=m)
        q = np.clip(ar + ra + L.relleno(elipse(0, 0, 19, 18), m=m), 0, 1) * (fila(L) < y + R * .58)
        L.reserva(q, .9, tiembla=1); L.mancha(q, (.54, .32, .22), 1.3, tiembla=1.2, borde=.6)
        suelo_sombra(L, x, y + R * .6, R * 1.1, 9, (.40, .24, .20))
    rueda(1015, .80 * H, 92, 14); rueda(1810, .775 * H, 66, -20)
    # un estandarte caído
    L.mancha(L.trazo(f'M1640,{.86*H} L1760,{.60*H}', g=9), (.46, .28, .20), 1.2, tiembla=1, borde=.2)
    b = L.relleno(f'M1758,{.605*H} C1700,{.62*H} 1690,{.655*H} 1630,{.655*H} C1650,{.69*H} 1640,{.71*H} 1612,{.735*H} C1660,{.745*H} 1690,{.72*H} 1720,{.69*H} Z')
    L.reserva(b, .9); L.mancha(b, (.84, .26, .18), 1.1, borde=.5)
    hierba(L, k, 0, W, .74 * H, H, 260, (.56, .34, .18), 5)
    flechas(26, 0, W, .82 * H, 1.0 * H, 120, (.42, .26, .20), 1.)
    suelo_sombra(L, 1400, .905 * H, 130, 13, (.36, .20, .18))
    de_pie(L, mat(1400, .903 * H, 1.18), 1.18)
    L.guardar(os.path.join(SAL, 'campo.webp'), 80)


def gracias():
    """El río al alba, con la luna todavía puesta. En la isla quedan las dieciocho hojas."""
    W, H = 2000, 1300; L = Lienzo(W, H, 83); hz = .68 * H
    L.mancha(L.todo(), (.72, .64, .86), 1, borde=0, varia=.4, grad=L.vert((0, .62), (.35, .34), (.62, .10), (.68, .1), (1, .85)))
    L.mancha(L.todo(), (.99, .76, .56), 1, borde=0, varia=.35, grad=L.vert((0, .10), (.35, .35), (.67, .95), (.75, .5), (1, .25)))
    luna(L, 1640, .53 * H, 92, .8, 7)
    L.mancha(cresta(L, hz * .93, 26, 420, 31, 200), (.74, .66, .80), .6, tiembla=1.5, sangrado=1.5, borde=.1)
    L.mancha(bosque(L, hz + 3, 96, 60, 18), (.58, .52, .68), .65, tiembla=2, sangrado=1.4, borde=.15)
    bruma(L, hz, 26, .85, (1, .95, .90))
    ondas(L, hz, (.56, .48, .70), (1, .92, .84), 100)
    r = np.random.default_rng(3)
    L.reserva(L.toques([(1640 + r.normal(0, 60), hz + 14 + q * 330, (50 + 120 * q) * r.uniform(.4, 1.2), 4 + 5 * q, 0) for q in r.uniform(0, 1, 46)]), .7, color=(1, .96, .80), sangrado=1.4)
    o = f'M-20,{.855*H} C240,{.84*H} 520,{.86*H} 760,{.90*H} C880,{.93*H} 900,{.98*H} 850,{1.03*H} L-20,{1.03*H} Z'
    k = tierra(L, o, (.70, .60, .46), (.46, .38, .48), .85)
    suelo_sombra(L, 560, .945 * H, 180, 12, (.36, .28, .36), 1.)
    hierba(L, k * (1 - L.relleno(f'M400,{.8*H} L730,{.8*H} L730,{.97*H} L400,{.97*H} Z')), 0, 900, .87 * H, 1.02 * H, 260, (.40, .36, .36), 6)
    hojas_escritas(L, 425, .935 * H, 18, 270, 1., cordon=True)
    L.mancha(juncos(L, [(0, 190, .98 * H, 1.05 * H, 34), (740, 890, .95 * H, 1.04 * H, 36), (W - 150, W, .97 * H, 1.05 * H, 30)], 5, 170, 4), (.40, .32, .46), .95, tiembla=1, sangrado=.5, borde=.2)
    L.guardar(os.path.join(SAL, 'gracias.webp'), 80)


ESCENAS = {
    'crepusculo': lambda: crepusculo(2200, 1300, False, 'crepusculo.webp'),
    'crepusculo-v': lambda: crepusculo(1000, 1900, True, 'crepusculo-v.webp'),
    'niebla': niebla, 'vedas': lambda: vedas(False, 'vedas.webp'), 'vedas-cuatro': lambda: vedas(True, 'vedas-cuatro.webp'),
    'cueva': cueva, 'ganges': ganges, 'campo': campo, 'gracias': gracias,
}

if __name__ == '__main__':
    from miniaturas import MINIATURAS
    ESCENAS.update(MINIATURAS)
    os.makedirs(SAL, exist_ok=True)
    for n in (sys.argv[1:] or ESCENAS): ESCENAS[n](); print(n)
