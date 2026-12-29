"""Seis de los dieciocho libros. Van sobre blanco: el CSS las multiplica sobre la hoja de palma."""
import os
import numpy as np
from acuarela import Lienzo, mat, elipse
from figuras import TINTA, SEPIA, PIEL, _kit

SAL = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'img')
ORO, ROJO, VERDE, AZUL, NIEVE = (.93, .66, .22), (.84, .28, .20), (.40, .56, .38), (.34, .52, .62), (.70, .78, .88)
B = dict(tiembla=1.2, sangrado=.6, borde=.5)


def hoja(n, color, d=.8, cy=220):
    L = Lienzo(900, 420, 200 + n, papel=(1, 1, 1)); yy, xx = np.mgrid[0:420, 0:900]
    L.mancha(np.clip(1.15 - np.hypot((xx - 450) / 430, (yy - cy) / 190) + .12 * L.nube, 0, 1).astype(np.float32), color, d, tiembla=2, sangrado=6, borde=0)
    linea = lambda *f, g=2, c=SEPIA, d=1.: L.mancha(L.trazo(*f, g=g), c, d, tiembla=.6, sangrado=.4, borde=0)
    guardar = lambda: L.guardar(os.path.join(SAL, f'parva-{n}.webp'), 80)
    return L, np.random.default_rng(n), linea, guardar


def forma(L, f, c, d=1.2, m=None):
    k = L.relleno(*(f if isinstance(f, (list, tuple)) else (f,)), m=m); L.reserva(k, .92, color=(1, 1, 1)); L.mancha(k, c, d, **B)


def origen():
    """Un tronco, dos copas."""
    L, r, linea, fin = hoja(1, (.96, .84, .58))
    L.mancha(L.relleno('M120,398 C300,376 600,376 780,398 C700,414 200,414 120,398 Z'), (.62, .52, .34), 1., **B)
    L.mancha(L.trazo(('M446,396 C440,350 452,320 446,276', 46), ('M446,300 C420,240 340,230 268,176', 28), ('M452,300 C480,240 560,230 634,176', 28), ('M360,226 C330,190 330,150 340,110', 15), ('M300,196 C250,180 210,176 170,186', 13),
                     ('M542,226 C572,190 572,150 562,110', 15), ('M602,196 C652,180 692,176 732,186', 13)), (.52, .36, .28), 1.2, **B)
    for cx, cols in ((272, (VERDE, (.28, .46, .34))), (630, (ROJO, (.66, .20, .18)))):
        for c in cols:
            t = [(cx + r.normal(0, 72), 128 + r.normal(0, 40), r.uniform(26, 48), r.uniform(10, 17), r.uniform(0, 180)) for _ in range(120)]
            L.mancha(L.toques(t), c, .8, **B)
    for x, y in ((206, 150), (256, 96), (286, 160), (330, 120), (232, 196)): forma(L, elipse(x, y, 12, 12), ORO, 1.4)
    fin()


def salon():
    """Los dados y la tela que no se termina."""
    L, r, linea, fin = hoja(2, (.86, .74, .84))
    x = np.linspace(40, 860, 90); y = 236 + 62 * np.sin((x - 40) / 128); g = 46 + 20 * np.sin(x / 90 + 1)
    tela = 'M' + ' L'.join(f'{a:.0f},{b-c:.0f}' for a, b, c in zip(x, y, g)) + ' L' + ' L'.join(f'{a:.0f},{b+c:.0f}' for a, b, c in reversed(list(zip(x, y, g)))) + ' Z'
    forma(L, tela, ROJO, 1.15)
    for q in (-.55, -.2, .2, .55): L.mancha(L.trazo('M' + ' L'.join(f'{a:.0f},{b+c*q:.0f}' for a, b, c in zip(x, y, g * (1 + .3 * np.sin(x / 60 + q * 5)))), g=5), (.62, .16, .16), .7, tiembla=1, sangrado=1.4, borde=0)
    for q in (-.9, .9): L.mancha(L.trazo('M' + ' L'.join(f'{a:.0f},{b+c*q:.0f}' for a, b, c in zip(x, y, g)), g=9), ORO, 1.3, **B)
    for cx, cy, a, ojos in ((352, 118, -16, (-44, 0, 44)), (520, 92, 14, (-30, 30)), (452, 368, -5, (0,))):
        m = mat(cx, cy, 1, rot=a); forma(L, 'M-76,-20 L70,-24 L80,-14 L80,18 L-66,24 L-76,14 Z', (.94, .84, .62), 1.2, m)
        linea2 = L.trazo('M-76,-10 L70,-14 L80,-6', g=2, m=m); L.mancha(linea2, SEPIA, .8, tiembla=.4, borde=0)
        L.mancha(L.relleno(*[elipse(o, 5, 7, 7) for o in ojos], m=m), TINTA, 1.8, tiembla=.3, borde=0)
    fin()


def caballo(L, x, y, s):
    """Caballo al galope hacia la derecha; el lomo pasa por y."""
    m = mat(x, y, s); B2 = (.80, .82, .88)
    patas = 'M-66,28 C-92,44 -118,46 -140,66 L-146,58 C-128,38 -100,24 -78,8 Z', 'M-54,30 C-70,58 -96,70 -112,92 L-120,86 C-108,62 -88,44 -76,16 Z', 'M58,26 C90,30 104,52 134,50 L136,60 C104,66 86,52 50,42 Z', 'M46,30 C66,48 74,72 98,82 L94,92 C64,82 52,60 34,40 Z'
    forma(L, ['M-86,-10 C-126,-26 -140,-2 -168,-6 C-150,16 -116,12 -86,10 Z'], (.46, .42, .50), 1.1, m)
    forma(L, [*patas, 'M-86,-14 C-60,-34 -10,-24 30,-28 C54,-34 72,-62 92,-90 C100,-100 112,-102 122,-96 L160,-66 C164,-58 156,-50 148,-52 L118,-62 C108,-40 92,-6 72,20 C50,40 0,32 -36,34 C-72,40 -96,14 -86,-14 Z', 'M98,-94 L104,-116 L114,-96 Z'], B2, .8, m)
    L.mancha(L.toques([(28 + i * 11, -36 - i * 9, 40, 13, 24 + i * 3) for i in range(7)], m=m), (.46, .42, .50), 1.1, **B)
    L.mancha(L.trazo('M112,-92 L122,-62', 'M150,-72 L142,-54', 'M122,-66 C80,-60 20,-54 -60,-50', g=3, m=m), ROJO, 1.4, tiembla=.4, borde=0)
    L.mancha(L.relleno(elipse(124, -82, 3, 3), m=m), TINTA, 2.4, tiembla=0, borde=0)


def carro():
    """Krishna lleva las riendas; Arjuna ha soltado el arco."""
    L, r, linea, fin = hoja(6, (.98, .76, .46), .9)
    for i, x in enumerate(np.linspace(30, 870, 64)):
        if 250 < x < 640: continue
        h = r.uniform(40, 96); linea(f'M{x},336 L{x+r.normal(0,8)},{336-h}', g=3, c=(.62, .44, .36), d=.8)
        L.mancha(L.toques([(x + r.normal(0, 4), 336 - h - 6, 20, 5, 90)]), (.62, .44, .36), .9, tiembla=.5, borde=0)
    L.mancha(L.relleno('M40,352 C300,336 640,336 860,352 C700,372 200,372 40,352 Z'), (.66, .48, .32), 1., **B)
    caballo(L, 660, 262, .92); caballo(L, 590, 276, .98)
    linea('M330,300 L560,268', g=8, c=(.50, .28, .18), d=1.4)
    linea('M250,300 L236,60', g=6, c=(.50, .28, .18), d=1.4)
    forma(L, 'M236,62 C200,52 176,74 130,60 C142,82 134,96 116,112 C166,120 200,102 240,112 Z', ORO, 1.4)
    capa, sombra, trazo = _kit(L, mat(0, 0, 1), 1.)
    P = (.66, .42, .30)
    # Arjuna, con la cabeza en la mano
    capa('M270,196 C254,214 250,250 252,292 L322,292 C322,256 318,214 302,196 Z', P); capa('M250,250 C270,262 304,262 324,250 L330,296 L244,296 Z', (.94, .90, .78), .8)
    capa('M270,180 C268,160 282,150 296,152 C310,156 314,168 312,178 L308,190 C300,200 278,198 270,180 Z', P, .95); capa('M266,176 C262,152 280,140 296,144 C308,146 314,154 312,160 C296,156 284,164 280,182 Z', TINTA, 1.); capa('M270,152 C274,134 286,126 292,116 C300,126 312,136 312,152 C298,146 284,146 270,152 Z', ORO, 1.5)
    capa('M262,206 C250,226 262,250 286,240 C304,230 312,212 314,196 L304,192 C300,208 292,220 280,224 C276,216 276,206 262,206 Z', P, 1.1); trazo('M297,176 C300,178 304,178 307,176', g=2, color=TINTA, d=1.8)
    # Krishna, azul, mira hacia atrás
    A = (.36, .48, .72)
    capa('M368,204 C354,220 350,252 352,294 L414,294 C414,258 412,222 400,204 Z', A, 1.1); capa('M348,254 C370,264 398,264 418,254 L424,298 L342,298 Z', ORO, 1.4)
    capa('M398,188 C400,168 388,158 374,160 C360,162 356,174 357,184 L352,192 L358,196 C360,206 372,208 384,206 C394,204 398,198 398,188 Z', A, 1.); capa('M402,186 C406,162 390,148 374,152 C364,154 358,160 358,166 C374,162 384,170 388,190 C392,206 396,214 404,214 C408,204 404,196 402,186 Z', TINTA, 1.); capa('M356,162 C358,146 368,138 374,128 C382,136 396,146 398,162 C384,154 370,154 356,162 Z', ORO, 1.5)
    capa('M386,152 C378,136 384,118 398,114 C404,128 400,144 392,156 Z', (.30, .56, .50), 1.1); trazo('M362,182 C365,184 369,184 372,182', g=2, color=TINTA, d=1.8)
    capa('M398,214 C416,226 432,236 452,240 C458,244 454,252 446,250 C424,248 404,238 392,228 Z', A, 1.15); capa('M362,212 C350,224 340,232 328,232 C322,234 324,242 330,242 C348,244 362,236 372,226 Z', A, 1.1)
    linea('M450,244 C520,220 600,214 690,214', 'M450,248 C510,236 560,232 610,232', g=2.4, c=ROJO)
    # caja y ruedas
    forma(L, 'M222,262 C290,280 370,280 440,258 L432,318 C370,330 290,330 232,318 Z', ROJO, 1.2); linea('M222,264 C290,282 370,282 440,260', 'M232,314 C290,326 370,326 432,314', g=7, c=ORO, d=1.5)
    for cx in (330,):
        ar = np.clip(L.relleno(elipse(cx, 318, 56, 56)) - L.relleno(elipse(cx, 318, 44, 44)), 0, 1) + L.trazo(*[f'M{cx+np.cos(a)*8},{318+np.sin(a)*8} L{cx+np.cos(a)*48},{318+np.sin(a)*48}' for a in np.linspace(0, 6.283, 9)[:-1]], g=6) + L.relleno(elipse(cx, 318, 11, 11))
        ar = np.clip(ar, 0, 1); L.reserva(ar, .9); L.mancha(ar, (.52, .28, .16), 1.4, **B)
    # el arco en el suelo
    linea('M120,366 C170,330 230,338 252,372', g=7, c=(.50, .28, .18), d=1.5); linea('M120,366 L252,372', g=2)
    fin()


def flechas():
    """Bhishma en su lecho de flechas."""
    L, r, linea, fin = hoja(12, (.76, .78, .90))
    L.mancha(L.relleno('M90,392 C300,374 600,374 810,392 C700,410 200,410 90,392 Z'), (.60, .50, .46), 1., **B)
    t = [(f'M{x+r.normal(0,16)},{392+r.normal(0,4)} L{x},{250+r.normal(0,5)}', 4) for x in np.linspace(206, 716, 44)]
    L.mancha(L.trazo(*t), (.50, .34, .26), 1.2, tiembla=.6, borde=0)
    L.mancha(L.toques([(x + r.normal(0, 3), 368 + r.normal(0, 8), 22, 7, 84) for x in np.linspace(206, 716, 44)]), ROJO, 1., tiembla=.6, borde=.2)
    capa, sombra, trazo = _kit(L, mat(0, -4, 1), 1.); P, C = (.70, .46, .34), (.94, .92, .88)
    capa('M300,216 C360,196 440,200 500,212 C570,216 650,226 700,226 L724,206 C732,206 734,214 730,222 L724,250 C640,258 480,262 300,256 Z', C, .7)
    sombra('M300,236 C420,250 600,244 726,238 L724,250 C640,258 480,262 300,256 Z', (.56, .56, .70), .8)
    capa('M292,214 C330,196 390,198 420,208 C426,226 424,246 416,256 L300,256 Z', P); capa('M330,212 C380,204 440,222 486,226 C492,232 488,240 480,240 C430,240 380,234 336,232 Z', P, 1.1)
    capa('M236,206 C236,190 250,182 266,186 C274,180 280,186 282,196 C292,204 298,214 294,228 C288,246 268,250 252,244 C240,238 234,222 236,206 Z', P, .95)
    capa('M236,212 C220,206 206,218 210,236 C214,254 240,258 262,250 C246,242 238,230 236,212 Z', C, .7); capa('M280,196 C306,186 340,186 366,196 C346,212 316,226 292,228 C296,214 290,204 280,196 Z', C, .6)
    trazo('M254,204 C257,208 262,208 265,205', g=2.4, color=TINTA, d=1.8); trazo('M296,204 C316,200 336,198 354,198', 'M298,212 C314,210 330,206 342,204', 'M430,216 C520,224 620,232 706,232', g=1.8, color=TINTA, d=.6)
    capa('M232,184 C226,166 240,158 250,164 L262,184 C252,180 242,182 236,196 Z', ORO, 1.4)
    linea('M240,300 L236,252', 'M258,300 L258,250', 'M276,300 L280,248', g=5, c=(.50, .34, .26), d=1.3)
    for i in range(9): L.mancha(L.toques([(560 + r.normal(0, 130), 90 + r.normal(0, 40), 26, 10, r.uniform(0, 180))]), ORO, 1., **B)
    fin()


def mar():
    """Dvaraka bajo el agua."""
    L, r, linea, fin = hoja(16, (.66, .82, .84), .9)
    for x, h, w in ((250, 130, 60), (340, 200, 70), (450, 250, 84), (566, 190, 70), (656, 120, 58)):
        forma(L, f'M{x-w/2},{400} L{x-w*.42},{400-h*.62} C{x-w*.6},{400-h*.8} {x-w*.1},{400-h*.86} {x},{400-h} C{x+w*.1},{400-h*.86} {x+w*.6},{400-h*.8} {x+w*.42},{400-h*.62} L{x+w/2},{400} Z', ORO, 1.4)
        linea(f'M{x-w*.42},{400-h*.6} L{x+w*.42},{400-h*.6}', f'M{x-w*.44},{400-h*.35} L{x+w*.44},{400-h*.35}', g=3); L.mancha(L.relleno(elipse(x, 400 - h * .14, w * .14, h * .10)), SEPIA, 1.2, **B)
    linea('M450,152 L450,96', g=4); forma(L, 'M450,98 L506,112 L450,128 Z', ROJO, 1.3)
    agua = L.relleno('M30,214 C200,196 300,232 450,214 C600,196 720,232 870,212 L870,430 L30,430 Z')
    L.mancha(agua, (.42, .68, .78), .95, tiembla=2, sangrado=1, borde=.4, varia=.4)
    for i in range(6):
        y = 226 + i * 34
        L.mancha(L.trazo(*[f'M{x},{y+8} Q{x+44},{y-16} {x+88},{y+8}' for x in range(20 + (i % 2) * 44, 860, 88)], g=8), AZUL, .6 + i * .12, **B)
    for x, y, s in ((170, 320, 1), (760, 300, -1), (720, 366, -1)):
        forma(L, 'M-30,0 C-14,-16 12,-14 26,0 C12,14 -14,16 -30,0 Z M22,0 L42,-13 L40,13 Z', ROJO, 1.1, mat(x, y, 1, espejo=s > 0)); L.mancha(L.relleno(elipse(x + 18 * s, y - 2, 2.6, 2.6)), TINTA, 2, tiembla=0, borde=0)
    fin()


def marcha():
    """Yudhishthira y el perro suben solos."""
    L, r, linea, fin = hoja(17, (.80, .84, .94), .9)
    for cx, w, h in ((200, 210, 210), (430, 250, 290), (700, 240, 350), (840, 150, 210)):
        forma(L, f'M{cx-w},400 L{cx-w*.5},{400-h*.5} L{cx-w*.34},{400-h*.54} L{cx},{400-h} L{cx+w*.2},{400-h*.7} L{cx+w*.5},{400-h*.44} L{cx+w},400 Z', NIEVE, .55)
        L.mancha(L.relleno(f'M{cx},{400-h} L{cx+w*.2},{400-h*.7} L{cx+w*.5},{400-h*.44} L{cx+w},400 L{cx+w*.2},400 L{cx-w*.06},{400-h*.5} L{cx+w*.04},{400-h*.7} Z'), (.50, .60, .78), .8, tiembla=3, sangrado=2, borde=.1)
    L.mancha(L.relleno('M30,404 C200,392 330,372 470,330 C560,302 640,300 700,310 C790,330 850,380 880,404 Z'), (.90, .92, .98), 1., tiembla=2, borde=.7)
    capa, sombra, trazo = _kit(L, mat(470, 334, .94), .9); P = (.66, .42, .30)
    trazo('M50,-128 L60,6', g=5, color=(.44, .28, .20), d=1.4)
    capa('M-18,-96 C-30,-60 -32,-24 -30,2 L30,-4 C30,-40 24,-72 16,-96 Z', (.90, .52, .24), 1.2); capa('M-16,-104 L14,-104 L18,-84 L-20,-84 Z', P)
    capa('M8,-92 C24,-84 40,-80 52,-84 C58,-82 56,-74 50,-73 C32,-68 14,-74 2,-80 Z', P, 1.1)
    capa('M-16,-126 C-14,-146 6,-152 18,-142 C24,-136 24,-128 28,-122 L23,-119 C22,-108 14,-104 2,-104 C-10,-106 -17,-114 -16,-126 Z', P); capa('M20,-140 C8,-142 -2,-134 -4,-118 C-8,-108 -16,-108 -18,-116 C-24,-140 -8,-156 8,-154 C16,-152 22,-146 20,-140 Z', (.62, .60, .64), .9)
    trazo('M14,-128 C17,-126 20,-126 22,-128', g=2, color=TINTA, d=1.8); trazo('M-6,-84 C-14,-50 -14,-20 -12,0', 'M8,-84 C10,-50 12,-24 12,-2', g=1.8)
    # el perro
    capa, sombra, trazo = _kit(L, mat(338, 372, .80), .8); D = (.62, .40, .24)
    trazo('M-52,-44 C-78,-50 -84,-74 -70,-88', g=9, color=D, d=1.8)
    capa('M-54,-46 C-40,-60 10,-58 34,-58 C44,-66 50,-84 66,-86 L70,-98 L80,-86 C92,-84 100,-76 112,-72 C114,-64 104,-60 92,-60 C82,-56 72,-50 64,-36 L66,0 L54,0 L48,-26 L38,-22 L34,2 L22,2 L22,-24 C0,-20 -20,-22 -32,-24 L-36,0 L-48,0 L-46,-22 L-58,2 L-70,0 C-62,-18 -60,-32 -54,-46 Z', D, 1.3)
    L.mancha(L.relleno(elipse(84, -75, 3, 3), elipse(111, -69, 3.6, 3), m=mat(338, 372, .80)), TINTA, 2.2, tiembla=0, borde=0)
    L.mancha(L.toques([(60 + i * 33, 404 - i * 1.6 - (i / 9) ** 3 * 26, 13, 6, -8) for i in range(9)]), (.50, .58, .76), .9, tiembla=.5, borde=0)
    L.reserva(L.toques([(r.uniform(40, 860), r.uniform(20, 390), q := r.uniform(4, 9), q, 0) for _ in range(70)]), .85, color=(1, 1, 1), tiembla=0, sangrado=.7)
    fin()


MINIATURAS = {'parva-1': origen, 'parva-2': salon, 'parva-6': carro, 'parva-12': flechas, 'parva-16': mar, 'parva-17': marcha}
