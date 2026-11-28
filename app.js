(function () {
  var $ = function (s, r) { return (r || document).querySelector(s); };
  var $$ = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  var calme = window.matchMedia('(prefers-reduced-motion: reduce)').matches;

  // en-tete et menu mobile
  var tete = $('[data-tete]'), menu = $('[data-menu]'), burger = $('[data-burger]');
  var hauteur = function () { document.documentElement.style.setProperty('--haut-tete', tete.getBoundingClientRect().bottom + 'px'); };
  addEventListener('scroll', function () { tete.classList.toggle('est-defile', scrollY > 10); hauteur(); }, { passive: true });
  addEventListener('resize', hauteur); hauteur();
  burger.addEventListener('click', function () {
    hauteur();
    var ouvert = menu.classList.toggle('est-ouvert');
    burger.setAttribute('aria-expanded', ouvert);
  });
  $$('a', menu).forEach(function (a) { a.addEventListener('click', function () { menu.classList.remove('est-ouvert'); burger.setAttribute('aria-expanded', false); }); });

  // les marches passes disparaissent tout seuls
  var agenda = $('[data-agenda]');
  if (agenda) {
    var auj = new Date(); auj.setHours(0, 0, 0, 0);
    var restants = 0;
    $$('li[data-date]', agenda).forEach(function (li) {
      var d = new Date(li.getAttribute('data-date') + 'T23:59:59');
      if (d < auj) li.hidden = true; else restants++;
    });
    var vide = $('[data-agenda-vide]');
    if (vide) vide.hidden = restants > 0;
  }

  // ecran de la presse : chauffe, pret, pressage, termine — puis on recommence
  var panneau = $('[data-panneau]');
  if (panneau) {
    var temp = $('[data-temp]', panneau), temps = $('[data-temps]', panneau), etat = $('[data-etat]', panneau),
        voyant = $('[data-voyant]', panneau), barre = $('[data-barre]', panneau), CIBLE = 160, PRESSE = 2400;
    var regler = function (txt, pret) { etat.textContent = txt; voyant.classList.toggle('pret', pret); };
    var animer = function (duree, pas, fin) {
      var t0 = null;
      var tick = function (t) {
        if (t0 === null) t0 = t;
        var k = Math.min(1, (t - t0) / duree);
        pas(k);
        if (k < 1) requestAnimationFrame(tick); else if (fin) fin();
      };
      requestAnimationFrame(tick);
    };
    if (calme) {
      temp.textContent = CIBLE; regler('Prête', true); barre.style.width = '100%';
    } else {
      var cycle = function (depart) {
        regler('Chauffe', false); barre.style.width = '0'; temps.textContent = '15';
        animer(1500, function (k) { temp.textContent = Math.round(depart + (CIBLE - depart) * (1 - Math.pow(1 - k, 3))); }, function () {
          regler('Prête', true);
          setTimeout(function () {
            regler('Pressage', true);
            panneau.classList.remove('presse'); void panneau.offsetWidth; panneau.classList.add('presse');
            animer(PRESSE, function (k) { temps.textContent = Math.ceil(15 * (1 - k)); barre.style.width = (k * 100) + '%'; }, function () {
              regler('Terminé', true);
              setTimeout(function () { if (!document.hidden) cycle(148); else document.addEventListener('visibilitychange', function rep() { document.removeEventListener('visibilitychange', rep); cycle(148); }); }, 5000);
            });
          }, 700);
        });
      };
      var lance = false, demarrer = function () { if (!lance) { lance = true; cycle(20); } };
      if ('IntersectionObserver' in window) {
        new IntersectionObserver(function (es, o) { if (es[0].isIntersecting) { demarrer(); o.disconnect(); } }, { threshold: .3 }).observe(panneau);
      } else demarrer();
    }
  }

  // apparitions
  if ('IntersectionObserver' in window && !calme) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('est-vu'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.revele').forEach(function (el) { io.observe(el); });
  } else { $$('.revele').forEach(function (el) { el.classList.add('est-vu'); }); }
})();
