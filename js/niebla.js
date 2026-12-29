/* La niebla que Parashara levantó sobre el río. Se aparta con el puntero o con el dedo. */
window.Niebla = function(lienzo){
  'use strict';
  var P = new Pintura(lienzo, 1800, 1350), c = P.c, yo = this, capa = document.createElement('canvas'), cc = capa.getContext('2d'), hueco = document.createElement('canvas'), hc = hueco.getContext('2d');
  var t = 0, alfa = 1, meta = 1, antes = null, cuenta = 0, K = 4;
  P.alMedir = function(){
    var w = capa.width = Math.ceil(P.W * .7), h = capa.height = Math.ceil(P.H * .5); hueco.width = Math.ceil(P.W / K); hueco.height = Math.ceil(P.H / K);
    cc.fillStyle = '#eef2e4f0'; cc.fillRect(0, 0, w, h);
    for(var i = 0; i < 150; i++){
      var x = Math.random() * w, y = Math.random() * h, r = h * (.08 + Math.random() * .2), g = cc.createRadialGradient(x, y, 0, x, y, r), k = i % 3 ? '255,254,246' : '196,214,196';
      g.addColorStop(0, 'rgba(' + k + ',.34)'); g.addColorStop(1, 'rgba(' + k + ',0)'); cc.fillStyle = g; cc.save(); cc.translate(0, y); cc.scale(1, .55); cc.translate(0, -y); cc.fillRect(x - r, y - r, r * 2, r * 2); cc.restore();
    }
  };
  P.pintar = function(dt){
    t += dt; alfa += (meta - alfa) * Math.min(1, dt * 1.3);
    c.save(); c.setTransform(P.d, 0, 0, P.d, 0, 0); c.clearRect(0, 0, P.W, P.H);
    if(alfa > .01){
      c.globalAlpha = alfa; var a = P.W * 1.4, x = Math.sin(t * .045) * P.W * .19 - P.W * .2;
      c.drawImage(capa, x, 0, a, P.H); c.globalAlpha = 1; c.globalCompositeOperation = 'destination-out'; c.drawImage(hueco, 0, 0, P.W, P.H);
    }
    c.restore(); if(meta === 0 && alfa < .01 && P.vivo){ P.andar(false); }
  };
  function abrir(x, y){
    var r = Math.max(60, Math.min(P.W, P.H) * .13) / K, g = hc.createRadialGradient(x / K, y / K, 0, x / K, y / K, r);
    g.addColorStop(0, 'rgba(0,0,0,.5)'); g.addColorStop(1, 'rgba(0,0,0,0)'); hc.fillStyle = g; hc.fillRect(x / K - r, y / K - r, r * 2, r * 2);
  }
  // cuánto se ve ya de la barca y la isla
  function visto(){
    var x0 = Math.max(0, P.ox + 440 * P.esc) / K, x1 = Math.min(P.W, P.ox + 1240 * P.esc) / K, y0 = (P.oy + 760 * P.esc) / K, y1 = Math.min(P.H, P.oy + 1130 * P.esc) / K;
    var d = hc.getImageData(x0, y0, Math.max(1, x1 - x0), Math.max(1, y1 - y0)).data, n = 0; for(var i = 3; i < d.length; i += 16) if(d[i] > 110) n++; return n / (d.length / 16);
  }
  lienzo.addEventListener('pointermove', function(e){
    if(meta === 0) return; var r = lienzo.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top;
    if(antes){ var n = Math.ceil(Math.hypot(x - antes.x, y - antes.y) / 24); for(var i = 1; i <= n; i++) abrir(antes.x + (x - antes.x) * i / n, antes.y + (y - antes.y) * i / n); } else abrir(x, y);
    antes = { x: x, y: y }; if(P.quieto) P.pintar(0);
    if(++cuenta % 8 === 0 && visto() > .6) yo.levantar();
  });
  ['pointerleave', 'pointercancel', 'pointerup'].forEach(function(n){ lienzo.addEventListener(n, function(){ antes = null; }); });
  yo.levantar = function(){ if(meta === 0) return; meta = 0; if(P.quieto){ alfa = 0; P.pintar(0); } yo.alLevantar && yo.alLevantar(); };
  yo.bajar = function(){ hc.clearRect(0, 0, hueco.width, hueco.height); meta = 1; if(P.quieto){ alfa = 1; P.pintar(0); } else P.andar(true); };
  P.vivo = !P.quieto; P.listo();
};
