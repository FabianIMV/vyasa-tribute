/* Barcas del Yamuna, como la de su madre. Al enviar la carta, cada palabra cruza en una. */
window.Barcas = function(lienzo, o){
  'use strict';
  var P = new Pintura(lienzo, o.ancho, o.alto, o.foco), c = P.c, yo = this, flota = [], prox = 1, t = 0;
  var CASCO = new Path2D('M-66 -19C-50 -8 -22 -6 0 -6C22 -6 50 -8 68 -22C66 -12 60 -1 49 3L-47 3C-58 0 -64 -10 -66 -19Z');
  function barca(b){
    var s = b.s, y = b.y + Math.sin(t * 1.1 + b.f) * 2 * s, a = b.a;
    c.save(); c.globalAlpha = .3 * a; c.translate(b.x, b.y + 5 * s); c.scale(s, -s * .7); c.fillStyle = '#3a2036'; c.fill(CASCO); c.restore();
    c.save(); c.globalAlpha = a; c.translate(b.x, y); c.rotate(Math.sin(t * .9 + b.f) * .025); c.scale(s, s);
    if(b.quien){ c.fillStyle = '#b8432e'; c.beginPath(); c.moveTo(-34, -8); c.quadraticCurveTo(-34, -42, -27, -54); c.quadraticCurveTo(-20, -62, -14, -53); c.quadraticCurveTo(-10, -34, -10, -8); c.fill(); c.strokeStyle = '#4b2c26'; c.lineWidth = 2; c.beginPath(); c.moveTo(-6, -58); c.lineTo(-24, 12); c.stroke(); }
    c.fillStyle = '#5a3328'; c.fill(CASCO); c.strokeStyle = '#2f1a20'; c.lineWidth = 1.6; c.beginPath(); c.moveTo(-66, -19); c.bezierCurveTo(-50, -8, -22, -6, 0, -6); c.bezierCurveTo(22, -6, 50, -8, 68, -22); c.stroke();
    var g = c.createRadialGradient(36, -20, 0, 36, -20, 30); g.addColorStop(0, '#ffe08acc'); g.addColorStop(1, '#ffc05000'); c.fillStyle = g; c.fillRect(4, -52, 64, 64);
    c.fillStyle = '#fff2c0'; c.beginPath(); c.moveTo(36, -10); c.quadraticCurveTo(29, -17, 36, -29 - Math.sin(t * 9 + b.f) * 2); c.quadraticCurveTo(43, -17, 36, -10); c.fill();
    if(b.q){ c.fillStyle = '#3b1f3c'; c.font = '30px Gotu, "Noto Sans Devanagari", sans-serif'; c.textAlign = 'center'; c.fillText(b.q, 0, -36); }
    c.restore();
  }
  P.pintar = function(dt){
    t += dt; P.borrar(); var a = Math.max(o.desde, P.izq() - 80), z = Math.min(o.hasta, P.der() + 90);
    prox -= dt; if(prox < 0 && !P.quieto){ prox = o.cada; if(!flota.some(function(b){ return b.q; })) flota.push({ x: a, x0: a, y: o.lejos, s: o.talla, v: o.vel, f: Math.random() * 6, quien: true }); }
    flota = flota.filter(function(b){
      if(b.espera > 0){ b.espera -= dt; return true; }
      b.x += b.v * dt; b.a = Math.max(0, Math.min(1, (b.x - b.x0) / 90, (z - b.x) / 90)); barca(b); return b.x < z;
    });
  };
  /* reparte las palabras en renglones de agua */
  yo.soltar = function(texto){
    var pal = texto.split(/\s+/), s = Math.max(1, .5 / P.esc), a = Math.max(o.desde, P.izq() - 80), n = 0;
    flota = flota.filter(function(b){ return !b.quien || b.a > .5; });
    if(P.quieto){ P.borrar(); pal.slice(0, 8).forEach(function(q, i){ barca({ q: q, x: a + 180 + (i % 4) * 230 * s, y: 990 + (i / 4 | 0) * 110 * s, s: s, f: i, a: 1 }); }); return 0; }
    pal.forEach(function(q, i){ flota.push({ q: q, x: a, x0: a, y: 975 + [2, 0, 1][i % 3] * 90 * Math.min(1.3, s), s: s * (.8 + [2, 0, 1][i % 3] * .16), v: 118 + (i % 3) * 5, f: i, espera: n }); n += (.55 + q.length * .11) * s; });
    flota.sort(function(x, y){ return x.y - y.y; }); return n * 1000;
  };
  P.vivo = !P.quieto; P.listo(); if(document.fonts) document.fonts.load('30px Gotu', 'Gracias');
};
