(function(){
  'use strict';
  var $ = function(i){ return document.getElementById(i); };
  var quieto = matchMedia('(prefers-reduced-motion: reduce)').matches;
  function foco(id){ return function(){ return parseFloat(getComputedStyle($(id)).getPropertyValue('--foco')) / 100 || .5; }; }
  function acorde(n, ms, v){ if(Musica.activa()) n.forEach(function(g, k){ setTimeout(function(){ Musica.nota(g, v || .2); }, k * ms); }); }

  /* ── música ── */
  function musica(si){
    if(si) si = Musica.reproducir(); else Musica.pausar();
    $('musica').setAttribute('aria-pressed', !!si);
    $('entrar').textContent = si ? 'Silenciar el río' : 'Escuchar el río';
  }
  [$('musica'), $('entrar')].forEach(function(b){ b.addEventListener('click', function(){ musica(!Musica.activa()); }); });

  /* ── barcas ── */
  if(!matchMedia('(max-aspect-ratio: 9/10)').matches) new Barcas($('cieloLlegada'), { ancho: 2200, alto: 1300, desde: -120, hasta: 1010, lejos: 905, talla: .95, vel: 26, cada: 34 });
  var rio = new Barcas($('barcas'), { ancho: 2000, alto: 1300, foco: foco('gracias'), desde: 900, hasta: 2120, lejos: 935, talla: .62, vel: 30, cada: 30 });

  /* ── la niebla ── */
  var niebla = new Niebla($('niebla')), sinNiebla = false;
  niebla.alLevantar = function(){ sinNiebla = true; $('nieblaEstado').textContent = 'Una barca, una isla y un niño que ya camina'; $('levantar').textContent = 'Que vuelva la niebla'; acorde([0, 1, 3, 5], 240); };
  $('levantar').addEventListener('click', function(){
    if(!sinNiebla) return niebla.levantar();
    sinNiebla = false; niebla.bajar(); $('nieblaEstado').textContent = 'Pasa la mano por la niebla'; this.textContent = 'Levantar la niebla';
  });

  /* ── los cuatro Vedas ── */
  var vedas = new Vedas($('silabas')), cuadro = $('cuadroVedas'), separado = false, canto = null, relojV = 0, oyendo = null;
  function separar(si){
    separado = si; vedas.separar(si); cuadro.classList.toggle('separado', si); $('separarlos').setAttribute('aria-pressed', si);
    $('separarlos').textContent = si ? 'Volver a mezclarlo' : 'Separar el río'; if(si) acorde([-1, 0, 2, 3], 300);
  }
  $('separarlos').addEventListener('click', function(){ if(separado) callar(); separar(!separado); });
  // '-' larga, 'u' breve; el Rig usa sus tres tonos: grave, medio y agudo
  function pauta(s){ return s.split(' ').map(function(p){ return { larga: p[0] === '-', nota: +p.slice(1) }; }); }
  var CANTOS = [
    { s: '--1 u0 -1 -0 u-1 -0 u1 -0 --1 -0 u1 u-1 u0 --1 u0 -1', o: { corte: 8, paso: .25 } },
    { s: 'u0 -0 -0 -0 -1 -0 u0 u0 u0 --1', o: { corte: 10, paso: .2 } },
    { s: '-5 u4 -3 -4 u5 -6 u5 -3 u3 -4 -3 -2 u1 -2 u1 -0', o: { corte: 8, paso: .42 } },
    { s: '-0 u1 -1 -0 u0 u1 -2 u1 -1 -0 -1 -2 u1 u1 u0 -0', o: { corte: 8, paso: .26 } }
  ];
  function callar(){ clearTimeout(relojV); if(canto) canto.detener(); canto = null; vedas.sonar(-1); if(oyendo) oyendo.setAttribute('aria-pressed', 'false'); oyendo = null; }
  Array.from($('cauces').querySelectorAll('button')).forEach(function(b, k){
    b.setAttribute('aria-pressed', 'false');
    b.addEventListener('click', function(){
      var era = oyendo === b; callar(); if(era) return; parar(); if(!separado) separar(true);
      canto = Musica.recitar(pauta(CANTOS[k].s), CANTOS[k].o); if(!canto) return;
      oyendo = b; b.setAttribute('aria-pressed', 'true'); vedas.sonar(k); relojV = setTimeout(callar, canto.fin * 1000 + 900);
    });
  });

  /* ── el dictado ── */
  var dictado = new Dictado($('dictado')), dicta = false, est = $('dictadoEstado'), bd = $('dictar');
  dictado.alRespirar = function(a){ var m = $('aliento'); m.firstElementChild.style.transform = 'scaleX(' + a + ')'; m.classList.toggle('poco', a < .3); m.setAttribute('aria-valuenow', Math.round(a * 100)); };
  dictado.alEscribir = function(n){ if(Musica.activa()) Musica.nota([0, 1, 2, 3, 4][n % 5], .12); };
  dictado.alCambiar = function(e){
    bd.disabled = e === 'piensa'; dicta = e === 'escribe' || e === 'piensa';
    est.textContent = { escribe: 'Ganesha escribe sin levantar el colmillo', piensa: 'Ganesha lo piensa. Vyasa respira', corte: 'Vyasa se quedó sin aire y Ganesha dejó de escribir', fin: 'Dieciocho libros. Dicen que tardaron tres años' }[e];
    bd.textContent = dicta ? 'Soltar un verso con nudos' : 'Dictar de nuevo';
    if(e === 'fin'){ dictado.alRespirar(1); acorde([0, 2, 3, 5], 260); }
  };
  bd.addEventListener('click', function(){ if(!dicta) return dictado.empezar(); if(dictado.nudo() && Musica.activa()) Musica.nota(-2, .3); });

  /* ── los que volvieron ── */
  var regreso = new Regreso($('vuelven'), foco('regreso')), noche = $('regreso'), re = $('regresoEstado');
  regreso.alVolver = regreso.alTocar = function(x){ if(Musica.activa()) Musica.nota(Math.max(0, Math.min(9, x / 200 | 0)), .13); };
  regreso.alCompletar = function(){ re.textContent = 'Por una noche estuvieron todos.'; };
  regreso.alAlba = function(){ noche.classList.add('amanece'); re.textContent = 'Al amanecer se despidieron y volvieron al río.'; $('llamar').disabled = false; $('llamar').textContent = 'Llamarlos otra vez'; };
  $('llamar').addEventListener('click', function(){ noche.classList.remove('amanece'); re.textContent = 'Van saliendo del agua.'; if(!quieto) this.disabled = true; regreso.llamar(); });

  /* ── el verso ── */
  var VERSO = [
    ['ऊ|र्ध्व|बा|हु|र्वि|रौ|म्ये|ष', 'ūrdhvabāhur viraumy eṣa', '-3 u3 -4 -5 u5 -5 -4 u3'],
    ['न |च |क|श्चि|च्छृ|णो|ति |मे ।', 'na ca kaścic chṛṇoti me', 'u3 u2 -3 -4 u3 -2 u1 -0'],
    ['ध|र्मा|द|र्थ|श्च |का|म|श्च', 'dharmād arthaś ca kāmaś ca', '-0 -1 -2 -3 u3 -4 -3 u2'],
    ['स |कि|म|र्थं |न |से|व्य|ते ॥', 'sa kimarthaṃ na sevyate', 'u2 u3 -2 -1 u2 -1 u-1 -0']
  ], letras = [], cantoG = null, relojes = [], ondas = [];
  VERSO.forEach(function(v){
    var p = document.createElement('p'), t = document.createElement('small');
    v[0].split('|').forEach(function(q){ var s = document.createElement('span'); s.textContent = q; p.appendChild(s); letras.push(s); });
    t.textContent = v[1]; p.appendChild(t); $('verso').appendChild(p);
  });
  // la voz sale en círculos desde su boca
  var eco = new Pintura($('ecos'), 2000, 1300, foco('grito'));
  eco.pintar = function(dt){
    var c = eco.c; eco.borrar(); ondas = ondas.filter(function(o){
      o.r += dt * 430; var a = 1 - o.r / 1500; if(a <= 0) return false; c.globalAlpha = a * a * .8; c.strokeStyle = '#fff4d2'; c.lineWidth = o.l ? 9 : 4; c.beginPath();
      for(var i = 0; i <= 90; i++){ var g = i / 90 * 6.2832, r = o.r * (1 + .018 * Math.sin(g * 5 + o.f) + .012 * Math.sin(g * 9 - o.f)); c.lineTo(1400 + Math.cos(g) * r, 802 + Math.sin(g) * r); } c.stroke(); return true;
    });
    c.globalAlpha = 1; if(!ondas.length && !cantoG) eco.vivo = false;
  };
  eco.listo();
  function parar(){ relojes.forEach(clearTimeout); relojes = []; if(cantoG) cantoG.detener(); cantoG = null; letras.forEach(function(s){ s.classList.remove('suena'); }); $('oir').textContent = 'Escucharlo'; }
  $('oir').addEventListener('click', function(){
    if(cantoG) return parar();
    callar(); var pt = pauta(VERSO.map(function(v){ return v[2]; }).join(' ')); cantoG = Musica.recitar(pt, { paso: .34, vol: .19 }); if(!cantoG) return;
    this.textContent = 'Detener'; $('gritoEstado').textContent = ''; if(!quieto) eco.andar(true);
    cantoG.tiempos.forEach(function(t, k){ relojes.push(setTimeout(function(){ if(k) letras[k - 1].classList.remove('suena'); letras[k].classList.add('suena'); if(!quieto) ondas.push({ r: 30, l: pt[k].larga, f: k }); }, t * 1000)); });
    relojes.push(setTimeout(function(){ parar(); $('gritoEstado').textContent = 'Hoy lo escuchaste tú.'; }, cantoG.fin * 1000 + 700));
  });

  /* ── la carta ── */
  $('carta').addEventListener('submit', function(e){
    e.preventDefault(); var m = $('mensaje'), t = m.value.trim(); if(!t){ m.focus(); return; }
    rio.soltar(t); m.value = ''; m.placeholder = 'Escribe otro'; $('cartaEstado').textContent = 'Tus palabras van cruzando el Yamuna.';
    if(quieto || innerHeight < 900 || innerWidth < 760) $('barcas').scrollIntoView({ block: 'end', behavior: quieto ? 'auto' : 'smooth' });
    acorde(t.split(/\s+/).slice(0, 14).map(function(p){ return p.length % 7; }), 420, .13);
  });
})();
