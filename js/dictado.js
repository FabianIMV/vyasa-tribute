/* El pacto. Vyasa no puede callar; Ganesha no puede escribir lo que no entiende.
   Un verso difícil hace pensar a Ganesha y, mientras tanto, Vyasa respira. */
window.Dictado = function(lienzo){
  'use strict';
  var P = new Pintura(lienzo, 1800, 1350), c = P.c, yo = this, TOTAL = 18;
  var VOZ = 'ना रा य णं न म स्कृ त्य न रं चै व न रो त्त मम् दे वीं स र स्व तीं चै व त तो ज य मु दी र येत्'.split(' ');
  var A = { x: 772, y: 906 }, B = { x: 862, y: 770 }, D = { x: 958, y: 1064 };
  var estado = 'inicio', aliento = 1, hojas = 0, sil = [], prox = 0, n = 0, piensa = 0, t = 0, nudo = false;
  function hoja(i, k){
    var y = 1300 - i * 7, d = Math.sin(i * 7.3) * 7; c.globalAlpha = k; c.fillStyle = i % 2 ? '#e2c078' : '#d9b368';
    c.beginPath(); c.moveTo(834 + d, y); c.lineTo(966 + d, y - 3); c.lineTo(967 + d, y + 4); c.lineTo(835 + d, y + 7); c.closePath(); c.fill();
    c.strokeStyle = '#7a4f22'; c.lineWidth = 1.1; c.beginPath(); c.moveTo(835 + d, y + 7); c.lineTo(967 + d, y + 4); c.stroke(); c.globalAlpha = 1;
  }
  P.pintar = function(dt){
    t += dt;
    if(estado === 'dicta'){
      if(piensa > 0){ piensa -= dt; aliento = Math.min(1, aliento + dt * .34); if(piensa <= 0) avisar('escribe'); }
      else {
        if(!nudo){ aliento -= dt / 7.5; var h = hojas; hojas = Math.min(TOTAL, hojas + dt / .95); if((h | 0) !== (hojas | 0)) yo.alEscribir && yo.alEscribir(hojas | 0); }
        prox -= dt; if(prox < 0 && !nudo){ prox = .17; sil.push({ q: VOZ[n++ % VOZ.length], t: 0, j: Math.random() - .5 }); }
        if(hojas >= TOTAL){ estado = 'fin'; hojas = TOTAL; avisar('fin'); }
        else if(aliento <= 0){ aliento = 0; estado = 'corte'; avisar('corte'); }
      }
      yo.alRespirar && yo.alRespirar(aliento);
    }
    P.borrar(); for(var i = 0; i < (hojas | 0); i++) hoja(i, 1); if(hojas % 1) hoja(hojas | 0, hojas % 1);
    if(hojas === TOTAL){ c.strokeStyle = '#a8281a'; c.lineWidth = 4; c.beginPath(); c.moveTo(878, 1310); c.lineTo(878, 1176); c.moveTo(922, 1309); c.lineTo(922, 1175); c.stroke(); }
    c.textAlign = 'center'; c.textBaseline = 'middle';
    sil = sil.filter(function(g){
      g.t += dt / (g.nudo ? 1.3 : 1.15); if(g.t >= 1){ if(g.nudo){ nudo = false; if(estado === 'dicta'){ piensa = 3; avisar('piensa'); } } return false; }
      var u = g.t, v = 1 - u, x = v * v * A.x + 2 * u * v * B.x + u * u * D.x, y = v * v * A.y + 2 * u * v * (B.y + g.j * 60) + u * u * D.y;
      c.globalAlpha = Math.min(1, u * 7, v * 6); c.fillStyle = g.nudo ? '#c01f0d' : '#1b2442'; c.font = (g.nudo ? 62 : 38 - u * 12) + 'px Gotu'; c.fillText(g.q, x, y); c.globalAlpha = 1; return true;
    });
    if(piensa > 0 && estado === 'dicta'){       // el nudo le da vueltas sobre la cabeza
      c.save(); c.translate(1078, 742); c.strokeStyle = '#c01f0d'; c.lineWidth = 5; c.lineCap = 'round'; c.globalAlpha = Math.min(1, piensa * 2, (3 - piensa) * 3); c.beginPath();
      var f = piensa / 3; for(i = 0; i <= 150; i++){ var a = i / 150 * 6.283, q = 46 * (.35 + .65 * f); c.lineTo(Math.sin(a * 2 + t) * q * 1.5, Math.sin(a * 3) * q * .62); } c.stroke(); c.restore();
    }
    if(estado !== 'dicta' && !sil.length && P.vivo) P.andar(false);
  };
  function avisar(e){ yo.alCambiar && yo.alCambiar(e); }
  yo.empezar = function(){
    hojas = 0; aliento = 1; piensa = 0; n = 0; sil = []; nudo = false;
    if(P.quieto){ hojas = TOTAL; estado = 'fin'; P.pintar(0); avisar('fin'); return; }
    estado = 'dicta'; avisar('escribe'); P.andar(true);
  };
  yo.nudo = function(){ if(estado !== 'dicta' || nudo || piensa > 0) return false; nudo = true; sil.push({ q: 'कूट', t: 0, j: -.6, nudo: true }); return true; };
  P.listo(); if(document.fonts) document.fonts.load('38px Gotu', 'कूट');
};
