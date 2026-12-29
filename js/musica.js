/* Música generativa con Web Audio, sin archivos.
   · Raga Megh, el de las lluvias: Sa Re ma Pa ni. El día de Vyasa cae en pleno monzón
   · Una voz de cuerda frotada, cercana al sarangi, que se desliza entre notas
   · Tambura pulsada (Karplus-Strong), el Yamuna y algún trueno lejano */
window.Musica = (function(){
  'use strict';
  var SA = 103.83, PULSO = .46, RAGA = [1, 9/8, 4/3, 3/2, 16/9];
  var METROS = [[2,2,1,2,1,2,2,3], [1,1,2,2,1,2,1,4], [2,1,2,2,1,1,2,3], [1,2,1,2,1,2,1,4]];
  var ctx, salida, bus, eco, sonando = false, reloj = null, tTambura = 0, tFrase = 0, tTrueno = 0, paso = 0, verso = 0, grado = 3, cuerdas = {};

  function iniciar(){
    if(ctx) return true;
    var AC = window.AudioContext || window.webkitAudioContext; if(!AC) return false;
    armar(new AC()); return true;
  }
  function armar(contexto){
    ctx = contexto; salida = ctx.createDynamicsCompressor(); salida.threshold.value = -16; salida.ratio.value = 3;
    var g = ctx.createGain(); g.gain.value = 1.15; salida.connect(g); g.connect(ctx.destination);
    eco = ctx.createConvolver(); eco.buffer = sala(4.2); var h = ctx.createGain(); h.gain.value = .6; eco.connect(h); h.connect(salida);
    bus = nuevoBus();
  }
  function nuevoBus(){ var g = ctx.createGain(); g.gain.value = 0; g.connect(salida); g.connect(eco); return g; }
  function sala(s){
    var n = ctx.sampleRate * s | 0, b = ctx.createBuffer(2, n, ctx.sampleRate);
    for(var c = 0; c < 2; c++){ var d = b.getChannelData(c), y = 0; for(var i = 0; i < n; i++){ y += .4 * ((Math.random()*2 - 1) - y); d[i] = y * Math.pow(1 - i/n, 3); } }
    return b;
  }
  function frec(g){ var o = Math.floor(g / 5); return SA * 2 * RAGA[g - o*5] * Math.pow(2, o); }

  function cuerda(f, seg, brillo){
    var k = f.toFixed(1) + '/' + seg + '/' + brillo; if(cuerdas[k]) return cuerdas[k];
    var sr = ctx.sampleRate, n = sr * seg | 0, b = ctx.createBuffer(1, n, sr), d = b.getChannelData(0);
    var per = sr / f, N = Math.floor(per - .5), fr = per - .5 - N, a = (1 - fr) / (1 + fr), l = new Float32Array(N), y = 0, i, m = 0;
    for(i = 0; i < N; i++){ y += brillo * ((Math.random()*2 - 1) - y); l[i] = y; m += y; }
    for(i = 0; i < N; i++) l[i] -= m / N;
    var cae = Math.pow(.001, 1 / (f * seg * .9)), ant = 0, ax = 0, ay = 0, p = 0, max = 0;
    for(i = 0; i < n; i++){ var x = l[p]; d[i] = x; var lp = (x + ant) * .5 * cae; ant = x; var o = a * lp + ax - a * ay; ax = lp; ay = o; l[p] = o; p = (p + 1) % N; if(Math.abs(x) > max) max = Math.abs(x); }
    for(i = 0; i < n; i++) d[i] *= Math.min(1, (n - i) / 2000) / max;
    return cuerdas[k] = b;
  }
  function pulsar(f, t, vol, dest, o){
    o = o || {}; var s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = cuerda(f, o.seg || 3.4, o.brillo || .42);
    g.gain.value = vol; s.connect(g); g.connect(dest); s.start(t);
  }

  /* cuerda frotada: notas [{f, t, d}] en un solo arco, con deslizamiento y un vibrato que llega tarde */
  function frotar(notas, vol, dest){
    var ini = notas[0].t, ult = notas[notas.length - 1], fin = ult.t + ult.d, g = ctx.createGain(), lp = ctx.createBiquadFilter(), vib = ctx.createOscillator(), hondo = ctx.createGain();
    lp.type = 'lowpass'; lp.frequency.value = 2300; lp.Q.value = .4; lp.connect(g); g.connect(dest); g.gain.value = 0;
    var entra = ctx.createGain(); [[520, 6, 1.1], [1150, 5, 2], [2600, 3, 2]].reduce(function(de, q){ var p = ctx.createBiquadFilter(); p.type = 'peaking'; p.frequency.value = q[0]; p.gain.value = q[1]; p.Q.value = q[2]; de.connect(p); return p; }, entra).connect(lp);
    vib.frequency.value = 5.1; vib.connect(hondo); hondo.gain.value = 0;
    [[-4, .5], [5, .4]].forEach(function(q){
      var s = ctx.createOscillator(), k = ctx.createGain(); s.type = 'sawtooth'; s.detune.value = q[0]; k.gain.value = q[1]; hondo.connect(s.detune); s.connect(k); k.connect(entra);
      s.frequency.setValueAtTime(notas[0].f * .945, ini); notas.forEach(function(n, i){ s.frequency.setTargetAtTime(n.f, n.t, i ? .055 : .09); }); s.start(ini); s.stop(fin + 1.2);
    });
    g.gain.setValueAtTime(0, ini);
    notas.forEach(function(n){ g.gain.setTargetAtTime(vol, n.t + .02, .11); g.gain.setTargetAtTime(vol * .66, n.t + n.d * .62, .16); hondo.gain.setTargetAtTime(0, n.t, .05); if(n.d > .7) hondo.gain.setTargetAtTime(16, n.t + .38, .22); });
    g.gain.setTargetAtTime(0, fin, .22); vib.start(ini); vib.stop(fin + 1.2);
    return g;
  }

  function rio(){
    var n = ctx.sampleRate * 6, b = ctx.createBuffer(2, n, ctx.sampleRate);
    for(var c = 0; c < 2; c++){
      var d = b.getChannelData(c), y = 0, z = 0;
      for(var i = 0; i < n; i++){ var w = Math.random()*2 - 1; y += .05 * (w - y); z += .004 * (y - z); d[i] = (y - z) * (.7 + .3 * Math.sin(i / n * 6.283 * 2 + c)); }
      for(i = 0; i < 4000; i++) d[i] = d[i] * i/4000 + d[n - 4000 + i] * (1 - i/4000);
    }
    var s = ctx.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = (n - 4000) / ctx.sampleRate;
    var g = ctx.createGain(); g.gain.value = .19; s.connect(g); g.connect(bus); s.start(); bus.rio = s;
  }
  function trueno(t){
    var n = ctx.sampleRate * 5, b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0), y = 0, z = 0;
    for(var i = 0; i < n; i++){ y += .012 * ((Math.random()*2 - 1) - y); z += .02 * (y - z); var u = i / n; d[i] = z * 7 * Math.pow(Math.sin(Math.PI * Math.pow(u, .45)), 2) * (.6 + .4 * Math.sin(u * 23 + Math.sin(u * 9) * 3)); }
    var s = ctx.createBufferSource(), g = ctx.createGain(); s.buffer = b; g.gain.value = .28; s.connect(g); g.connect(bus); s.start(t);
  }

  function planificar(){
    var hasta = ctx.currentTime + 1.5;
    while(tTambura < hasta){ var i = paso++ % 4; pulsar([SA * .75, SA, SA, SA * .5][i], tTambura, [.10, .085, .085, .12][i], bus, { seg: 5, brillo: .2 }); tTambura += [1.3, 1, 1.3, 2.1][i]; }
    while(tFrase < hasta){
      var metro = METROS[verso % 4], fin = verso % 2, notas = [], t = tFrase;
      metro.forEach(function(d, k){
        if(k === 7) grado = fin ? (verso % 4 === 3 ? 0 : 3) : [1, 2, 3][Math.random() * 3 | 0];
        else grado = Math.max(-2, Math.min(7, grado + [-1, -1, 1, 1, 0, 2, -2][Math.random() * 7 | 0]));
        notas.push({ f: frec(grado), t: t, d: d * PULSO }); t += d * PULSO * (.97 + Math.random() * .06);
      });
      frotar(notas, .075, bus); tFrase = t + (fin ? 3.4 + Math.random() * 3 : .8); verso++;
    }
    if(tTrueno < hasta){ trueno(tTrueno); tTrueno += 34 + Math.random() * 40; }
  }

  function reproducir(){
    if(!iniciar()) return false; ctx.resume(); if(sonando) return true; sonando = true;
    var a = ctx.currentTime + .1; rio(); tTambura = a + .6; tFrase = a + 4.5; tTrueno = a + 16;
    bus.gain.setValueAtTime(0, a); bus.gain.linearRampToValueAtTime(1, a + 2.5);
    planificar(); reloj = setInterval(planificar, 300); return true;
  }
  function pausar(){
    if(!sonando) return; sonando = false; clearInterval(reloj); var v = bus;
    v.gain.cancelScheduledValues(ctx.currentTime); v.gain.setTargetAtTime(0, ctx.currentTime, .35); setTimeout(function(){ v.rio.stop(); v.disconnect(); }, 2200); bus = nuevoBus();
  }
  function atenuar(si){ if(ctx && sonando){ bus.gain.cancelScheduledValues(ctx.currentTime); bus.gain.setTargetAtTime(si ? .25 : 1, ctx.currentTime, .4); } }

  /* sílabas [{larga, nota}] → tiempos en segundos. `o.pausas` sale tras las sílabas que cierran cada parte */
  function recitar(silabas, o){
    if(!iniciar()) return null; o = o || {}; ctx.resume(); atenuar(true);
    var g = ctx.createGain(), t0 = ctx.currentTime, t = t0 + .25, tiempos = [], arco = [], paso = o.paso || .28, corte = o.corte || 8; g.connect(salida); g.connect(eco);
    silabas.forEach(function(s, i){
      var d = (s.larga ? 2 : 1) * paso, cierra = i % corte === corte - 1; tiempos.push(t - t0); if(cierra) d += paso * 1.6;
      if(o.pulsada) pulsar(frec(s.nota), t, .4, g); else arco.push({ f: frec(s.nota), t: t, d: d });
      if(i % corte === 0) pulsar(SA, t, .2, g, { seg: 5, brillo: .2 });
      t += d + (cierra ? .22 : 0); if(arco.length && (cierra || i === silabas.length - 1)){ frotar(arco, o.vol || .15, g); arco = []; }
    });
    return { tiempos: tiempos, fin: t - t0 + .3, detener: function(){ g.gain.setTargetAtTime(0, ctx.currentTime, .06); setTimeout(function(){ g.disconnect(); }, 600); atenuar(false); } };
  }
  function nota(g, vol){ if(iniciar()){ ctx.resume(); pulsar(frec(g), ctx.currentTime + .01, vol || .3, salida); } }

  return { reproducir: reproducir, pausar: pausar, recitar: recitar, nota: nota, activa: function(){ return sonando; } };
})();
