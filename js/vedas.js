/* Un río de sílabas revueltas que Vyasa separa en cuatro. Cada cauce lleva, en orden,
   las primeras palabras de su Veda. Corre de derecha a izquierda para poder leerlo. */
window.Vedas = function(lienzo){
  'use strict';
  var P = new Pintura(lienzo, 1800, 1350), c = P.c, yo = this, t = 0, s = 0, meta = 0, activo = -1;
  var RIOS = [560, 742, 924, 1106], UNO = 833, VEL = [64, 74, 56, 68], TAM = 60;   // igual que pintura/escenas.py
  var TEXTOS = [
    'अ ग्नि मी ळे / पु रो हि तं / य ज्ञ स्य / दे व मृ त्वि जम्',
    'इ षे / त्वो र्जे / त्वा / वा य व / स्थ',
    'अ ग्न / आ / या हि / वी त ये / गृ णा नो / ह व्य दा त ये',
    'ये / त्रि ष प्ताः / प रि य न्ति / वि श्वा / रू पा णि / बि भ्र तः'
  ];
  var silabas = [], largos = [];
  function repartir(){
    silabas = []; c.save(); c.setTransform(1, 0, 0, 1, 0, 0); c.font = TAM + 'px Gotu';
    TEXTOS.forEach(function(tx, k){
      var x = 0; do { tx.split(' ').forEach(function(q){ if(q === '/'){ x += 34; return; } var w = c.measureText(q).width; silabas.push({ q: q, k: k, x: x + w / 2, r: Math.random(), a: Math.random() * 6.28, j: Math.random() - .5, s: 0 }); x += w + 5; }); x += 190; } while(x < 2100); largos[k] = x;
    });
    c.restore();
  }
  P.pintar = function(dt){
    t += dt; if(P.quieto) s = meta; else s += Math.max(-dt / 2.6, Math.min(dt / 2.6, meta - s));
    P.borrar(); c.textAlign = 'center'; c.textBaseline = 'middle'; c.font = TAM + 'px Gotu';
    var i0 = P.izq() - 60, i1 = P.der() + 60;
    silabas.forEach(function(g){
      var L = largos[g.k], u = Math.max(0, Math.min(1, s * 1.7 - g.r * .7)); u = u * u * (3 - 2 * u);
      var x = ((g.x - t * VEL[g.k]) % L + L) % L - 120 + g.j * 90 * (1 - u); if(x < i0 || x > i1) return;
      var a = Math.max(0, Math.min(1, (x - 1500) / 300)); a = a * a * (3 - 2 * a);
      var y1 = (RIOS[g.k] + 24 * Math.sin(x / 210 + g.k * 1.7)) * (1 - a) + UNO * a, y0 = UNO + 16 * Math.sin(x / 330) + (g.r - .5) * 400 + Math.sin(t * .8 + g.a) * 9;
      var y = y0 + (y1 - y0) * u + Math.sin(t * 1.4 + x / 90) * 3, on = activo === g.k;
      c.save(); c.translate(x, y); c.rotate((1 - u) * Math.sin(g.a + t * .3) * .8); c.globalAlpha = activo < 0 || on ? .92 : .38;
      c.fillStyle = on ? '#8f1608' : '#0c3442'; if(on) c.scale(1.12, 1.12); c.fillText(g.q, 0, 4); c.restore();
    });
  };
  yo.separar = function(si){ meta = si ? 1 : 0; if(P.quieto) P.pintar(0); };
  yo.sonar = function(k){ activo = k; if(!P.vivo) P.pintar(0); };
  repartir(); P.vivo = !P.quieto; P.listo();
  if(document.fonts) document.fonts.load(TAM + 'px Gotu', 'अग्नि').then(function(){ repartir(); P.pintar(0); });
};
