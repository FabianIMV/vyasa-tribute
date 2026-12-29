/* Un lienzo puesto encima de una pintura: traduce sus coordenadas (las del .webp) a la pantalla,
   igual que object-fit: cover anclado abajo, y solo anima mientras se ve. */
window.Pintura = function(lienzo, PW, PH, foco){
  'use strict';
  var yo = this, c = lienzo.getContext('2d'), pedido = 0, ant = 0, visible = false;
  yo.c = c; yo.quieto = matchMedia('(prefers-reduced-motion: reduce)').matches; yo.vivo = false; yo.esc = 1;
  yo.medir = function(){
    var d = Math.min(2, devicePixelRatio || 1); yo.W = lienzo.clientWidth; yo.H = lienzo.clientHeight; if(!yo.W) return;
    lienzo.width = yo.W * d; lienzo.height = yo.H * d;
    var f = foco ? foco() : .5; yo.d = d; yo.esc = Math.max(yo.W / PW, yo.H / PH); yo.ox = (yo.W - PW * yo.esc) * f; yo.oy = yo.H - PH * yo.esc;
    yo.poner(c); yo.alMedir && yo.alMedir(); yo.pintar && yo.pintar(0);
  };
  yo.poner = function(q){ q.setTransform(yo.d * yo.esc, 0, 0, yo.d * yo.esc, yo.d * yo.ox, yo.d * yo.oy); };
  yo.borrar = function(q){ q = q || c; q.save(); q.setTransform(1, 0, 0, 1, 0, 0); q.clearRect(0, 0, q.canvas.width, q.canvas.height); q.restore(); };
  // rango horizontal de la pintura que cabe en pantalla
  yo.izq = function(){ return -yo.ox / yo.esc; }; yo.der = function(){ return (yo.W - yo.ox) / yo.esc; };
  yo.punto = function(e){ var r = lienzo.getBoundingClientRect(); return { x: (e.clientX - r.left - yo.ox) / yo.esc, y: (e.clientY - r.top - yo.oy) / yo.esc }; };
  function cuadro(t){ pedido = 0; var dt = Math.min(.05, (t - ant) / 1000 || 0); ant = t; yo.pintar(dt); yo.pedir(); }
  yo.pedir = function(){ if(yo.vivo && visible && !document.hidden && !pedido){ pedido = requestAnimationFrame(cuadro); } };
  yo.andar = function(si){ yo.vivo = si; ant = performance.now(); yo.pedir(); };
  yo.listo = function(){
    new ResizeObserver(yo.medir).observe(lienzo); yo.medir();
    new IntersectionObserver(function(e){ visible = e[e.length - 1].isIntersecting; ant = performance.now(); yo.pedir(); }).observe(lienzo);
    document.addEventListener('visibilitychange', function(){ ant = performance.now(); yo.pedir(); });
  };
};
