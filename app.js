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

  // les marches passes disparaissent tout seuls (data-date = dernier jour du marche)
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

  // apparitions
  if ('IntersectionObserver' in window && !calme) {
    var io = new IntersectionObserver(function (es) {
      es.forEach(function (e) { if (e.isIntersecting) { e.target.classList.add('est-vu'); io.unobserve(e.target); } });
    }, { rootMargin: '0px 0px -8% 0px' });
    $$('.revele').forEach(function (el) { io.observe(el); });
  } else { $$('.revele').forEach(function (el) { el.classList.add('est-vu'); }); }
})();
