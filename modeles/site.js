/* Les citations viennent de data/citations.json (modifiables dans Pages CMS). */
var CITATIONS = __CITATIONS__;

(function(){
  // Citation du jour
  var q = document.getElementById('citation');
  if (q && CITATIONS.length) {
    var d = new Date(), start = new Date(d.getFullYear(), 0, 0);
    var day = Math.floor((d - start) / 86400000);
    var c = CITATIONS[day % CITATIONS.length];
    var em = document.createElement('em'); em.textContent = '« ' + c[0] + ' »';
    var who = document.createElement('span'); who.className = 'who'; who.textContent = '— ' + c[1];
    q.textContent = ''; q.appendChild(em); q.appendChild(who);
  }

  // Menu mobile
  var b = document.querySelector('.burger'), m = document.querySelector('.menu');
  if (b && m) b.addEventListener('click', function(){
    var o = m.classList.toggle('open'); b.setAttribute('aria-expanded', o ? 'true' : 'false');
  });
  document.querySelectorAll('.has-sub > button').forEach(function(t){
    t.addEventListener('click', function(){
      var li = t.parentNode, o = li.classList.toggle('open'); t.setAttribute('aria-expanded', o ? 'true' : 'false');
    });
  });

  // Photos : on cache les initiales quand la photo existe
  document.querySelectorAll('.photo[data-img]').forEach(function(p){
    var i = new Image();
    i.onload = function(){ p.style.setProperty('--img', 'url("' + p.dataset.img + '")'); p.classList.add('has-img'); };
    i.src = p.dataset.img;
  });

  // Formulaire de devis -> WhatsApp
  var f = document.getElementById('devisForm'), a = document.getElementById('sendLink');
  if (f && a) {
    var upd = function(){
      var t = 'Bonjour Blue Sky, je souhaite un devis.\n' +
        'Prestation : ' + f.service.value + '\n' +
        (f.nom.value ? 'Nom : ' + f.nom.value + '\n' : '') +
        (f.tel.value ? 'Téléphone : ' + f.tel.value + '\n' : '') +
        (f.msg.value ? 'Besoin : ' + f.msg.value : '');
      a.href = 'https://wa.me/__WA__?text=' + encodeURIComponent(t);
    };
    f.addEventListener('input', upd); f.addEventListener('change', upd);
    f.addEventListener('submit', function(e){ e.preventDefault(); });
    var s = new URLSearchParams(location.search).get('prestation');
    if (s) for (var k = 0; k < f.service.options.length; k++) if (f.service.options[k].text === s) f.service.selectedIndex = k;
    upd();
  }

  // Ciel animé (accueil)
  var c = document.getElementById('sky');
  if (c) {
    var x = c.getContext('2d'), W, H, clouds = [];
    var still = window.matchMedia('(prefers-reduced-motion: reduce)').matches;
    var size = function(){ W = c.width = c.offsetWidth * devicePixelRatio; H = c.height = c.offsetHeight * devicePixelRatio; };
    size(); addEventListener('resize', size);
    for (var i = 0; i < 9; i++) clouds.push({x: Math.random(), y: .15 + Math.random() * .75, r: .05 + Math.random() * .09, s: .00004 + Math.random() * .00008});
    var draw = function(){
      x.clearRect(0, 0, W, H);
      var g = x.createRadialGradient(W * .86, H * .18, 0, W * .86, H * .18, H * .7);
      g.addColorStop(0, 'rgba(5,182,242,.40)'); g.addColorStop(1, 'rgba(5,182,242,0)');
      x.fillStyle = g; x.fillRect(0, 0, W, H);
      clouds.forEach(function(k){
        var cx = k.x * W, cy = k.y * H, r = k.r * W;
        x.fillStyle = 'rgba(255,255,255,.07)';
        [[0,0,1],[.6,.15,.7],[-.6,.18,.65],[.2,-.3,.6]].forEach(function(p){ x.beginPath(); x.arc(cx + p[0] * r, cy + p[1] * r, r * p[2], 0, 7); x.fill(); });
        if (!still) { k.x += k.s; if (k.x > 1.2) k.x = -.2; }
      });
      if (!still) requestAnimationFrame(draw);
    };
    draw();
  }
})();
