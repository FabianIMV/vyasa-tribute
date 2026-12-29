/* La noche en que los muertos salieron del Ganges. Cada toque en el agua llama a uno. */
window.Regreso = function(lienzo, foco){
  'use strict';
  var P = new Pintura(lienzo, 2000, 1250, foco), c = P.c, yo = this, figuras = [], t = 0, Y0 = 640, Y1 = 1000, moldes = [], pend = [], reloj = 0;
  // siluetas en una caja de 120 × 260, pies en (60, 255)
  var CUERPO = 'M44 74C32 80 28 98 30 122C31 134 36 138 38 132C38 116 40 104 44 98L43 140C36 180 34 222 35 255L57 255L60 176L64 255L86 255C87 222 84 180 77 140L76 98C80 104 82 116 82 132C84 138 89 134 90 122C92 98 88 80 76 74C70 70 67 68 67 64C78 58 80 44 76 34C72 24 48 24 44 34C40 44 42 58 53 64C53 68 50 70 44 74Z';
  var EXTRAS = [
    'M44 34C44 20 52 12 60 0C68 12 76 20 76 34C66 28 54 28 44 34Z M96 20L99 20L101 255L97 255Z M97.500 2L104 22L91 22Z',
    'M50 28C46 18 52 10 60 10C68 10 74 18 70 28Z M94 60C122 90 122 160 94 196L92 193C113 158 113 96 92 63Z M93 62L94 62L94 195L93 195Z',
    'M42 40C36 24 46 14 60 14C74 14 84 24 78 40C68 32 52 32 42 40Z M12 128A20 26 0 1 0 52 128A20 26 0 1 0 12 128Z',
    'M41 34C38 60 34 84 30 110C44 104 48 80 50 60Z M79 34C82 60 86 84 90 110C76 104 72 80 70 60Z M42 36C42 20 78 20 78 36C66 30 54 30 42 36Z'
  ];
  EXTRAS.forEach(function(e){
    var m = document.createElement('canvas'), q = m.getContext('2d'); m.width = 360; m.height = 600; q.scale(2, 2); q.translate(30, 22);
    var g = q.createLinearGradient(0, 0, 0, 258); g.addColorStop(0, '#fffbe6'); g.addColorStop(.45, '#ffe9b4e0'); g.addColorStop(1, '#9fe6d020');
    q.shadowColor = '#ffe7a0'; q.shadowBlur = 34; q.fillStyle = g; var f = new Path2D(CUERPO); f.addPath(new Path2D(e)); q.fill(f); moldes.push(m);
  });
  function nuevo(x, y, vida){ figuras.push({ x: x, y: Math.max(Y0, Math.min(Y1, y)), t: 0, vida: vida, m: Math.random() * 4 | 0, l: Math.random() < .5 ? -1 : 1, f: Math.random() * 6 }); figuras.sort(function(a, b){ return a.y - b.y; }); }
  P.pintar = function(dt){
    t += dt; P.borrar();
    if(pend.length){ reloj -= dt; if(reloj < 0){ var p = pend.shift(); nuevo(p.x, p.y, 13 + pend.length * .17); yo.alVolver && yo.alVolver(p.x); reloj = .17; if(!pend.length) yo.alCompletar && yo.alCompletar(); } }
    figuras = figuras.filter(function(g){
      g.t += dt; var sube = Math.min(1, g.t / 2.6), baja = Math.max(0, (g.t - g.vida) / 3.4); if(baja >= 1) return false;
      var k = (1 - Math.pow(1 - sube, 3)) * (1 - baja * baja), h = 78 + (g.y - Y0) / (Y1 - Y0) * 132, w = h * 180 / 300, x = g.x + Math.sin(t * .5 + g.f) * 2.5;
      c.save(); c.globalAlpha = .5 * k; c.strokeStyle = '#ffeebc'; c.lineWidth = 1.6;
      for(var i = 0; i < 3; i++){ var r = ((t * .32 + g.f + i / 3) % 1); c.globalAlpha = .55 * k * (1 - r); c.beginPath(); c.ellipse(x, g.y, h * (.12 + r * .5), h * (.02 + r * .085), 0, 0, 6.3); c.stroke(); } c.restore();
      function sello(refl){
        c.save(); c.beginPath(); c.rect(x - w, refl ? g.y : g.y - h * 1.3, w * 2, h * 1.3); c.clip(); c.translate(x, g.y); if(refl) c.scale(1, -.7);
        c.scale(g.l, 1); c.globalAlpha = (refl ? .22 : .94) * Math.min(1, k * 1.6) * (.93 + .07 * Math.sin(t * 2 + g.f)); c.drawImage(moldes[g.m], -w / 2, -h * .93 + (1 - k) * h, w, h); c.restore();
      }
      sello(true); sello(false); return true;
    });
    if(!figuras.length && !pend.length && P.vivo){ P.andar(false); }
    else if(yo.marchando && !pend.length && figuras.length && figuras.every(function(g){ return g.t > g.vida; })){ yo.marchando = false; yo.alAlba && yo.alAlba(); }
  };
  function fija(){ figuras.forEach(function(g){ g.t = 3; }); P.pintar(0); }
  lienzo.addEventListener('click', function(e){ var p = P.punto(e); if(p.y < 560 || p.y > 1090) return; nuevo(p.x, p.y, 9); if(P.quieto) fija(); else P.andar(true); yo.alTocar && yo.alTocar(p.x); });
  yo.llamar = function(){
    var a = Math.max(60, P.izq() + 40), b = Math.min(1940, P.der() - 40), n = Math.max(12, Math.min(34, (b - a) / 48 | 0)); figuras = []; pend = [];
    for(var i = 0; i < n; i++){ var y = Y0 + Math.pow((i * .618) % 1, .8) * (Y1 - Y0), x = a + ((i + .5) / n) * (b - a) + (Math.random() - .5) * 26; pend.push({ x: x, y: x < 640 ? Math.min(y, 760) : y }); }
    pend.sort(function(){ return Math.random() - .5; }); yo.marchando = true; reloj = .3;
    if(P.quieto){ pend.forEach(function(p){ nuevo(p.x, p.y, 99); }); pend = []; fija(); yo.alCompletar && yo.alCompletar(); return; }
    P.andar(true);
  };
  P.listo();
};
