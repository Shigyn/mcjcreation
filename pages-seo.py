# MCJ Creation : genere les pages SEO a partir de index.html (en-tete, pied et sections reutilises),
# plus sitemap.xml, robots.txt et 404.html.
# Usage : python -I pages-seo.py   (relancer apres toute modification de index.html)
import io, json, os, re

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://shigyn.github.io/mcjcreation/'
DOSSIER = '/mcjcreation/'       # chemin du site sur GitHub Pages (pour la page 404)
APERCU = True                   # False a la mise en ligne : robots.txt ouvert

# Ancres de l'accueil qui deviennent des pages dediees
MENU = {'#personnalisation': 'personnalisation/', '#noel': 'noel/', '#marches': 'marches/'}
# Ancres qui restent sur l'accueil (depuis une sous-page : ../#ancre)
ANCRES_ACCUEIL = ('#deco', '#realisations', '#contact', '#commande', '#pour-qui', '#faq')
ETIQUETTE = 'etiquette-mono'
CTA = '<a class="bouton bouton-jaune" href="tel:+33610627728">Appeler : 06 10 62 77 28</a>'
BOUTON_404 = 'bouton bouton-jaune'

FAQ_PERSO = [
    ('Que peut-on personnaliser chez MCJ Création ?', 'Des t-shirts, sweats, maillots, gilets et casquettes (flocage et sublimation), des objets en bois, verre ou métal (impression UV), et des pièces cousues main comme les coussins, chemins de table ou chaussons.'),
    ('Peut-on commander une seule pièce ?', 'Oui : un prénom sur un t-shirt ou une plaque de naissance unique, comme une série de maillots pour tout un club ou des casquettes pour une équipe.'),
    ('Faut-il fournir le logo ?', 'Si vous l’avez, envoyez-le. Sinon, une photo ou une idée suffit : Christelle vous propose un rendu avec le prix avant de lancer la fabrication.'),
]
FAQ_NOEL = [
    ('Quels cadeaux de Noël personnalisés proposez-vous ?', 'Des boules de Noël au prénom, des chaussons, des calendriers de l’Avent en tissu, des serviettes et chemins de table, des dessous de verre, des mugs et des coussins de fête.'),
    ('Quand faut-il commander pour Noël ?', 'Le plus tôt possible : chaque pièce est faite à la main. Contactez Christelle dès que vous avez votre idée.'),
    ('Peut-on récupérer sa commande sur un marché ?', 'Oui : sur un marché, en main propre, ou par envoi.'),
]
FAQ_MARCHES = [
    ('Où trouver MCJ Création ?', 'Sur les marchés de Noël, de créateurs et artisanaux du Var et des Bouches-du-Rhône. Les prochaines dates sont sur cette page et sur Instagram.'),
    ('Que trouve-t-on sur le stand ?', 'De la déco faite main en résine et bois flotté, des dessins, des idées cadeaux personnalisées. On peut aussi y passer commande.'),
    ('Vous organisez un marché ?', 'Contactez Christelle au 06 10 62 77 28 ou par e-mail à mcjcreation83@gmail.com.'),
]

PAGES = [
    dict(chemin='personnalisation/', titre='Flocage, impression UV et couture personnalisés : t-shirts, maillots, casquettes | MCJ Création',
         description='T-shirts et maillots floqués, casquettes et tenues pro au logo, prénoms pailletés, plaques de naissance imprimées sur bois : personnalisation à l’unité ou en série, Var et Bouches-du-Rhône.',
         sur='Personnalisation', h1='Personnalisation textile et objets, à votre image',
         intro='Un prénom, un logo, une photo : sur un t-shirt, une casquette, un gilet ou une plaque en bois, à l’unité ou pour toute une équipe.',
         blocs=[('section', 'personnalisation', None), ('section', 'realisations', None), ('section', 'pour-qui', None)], faq=FAQ_PERSO, fil='Personnalisation'),
    dict(chemin='noel/', titre='Cadeaux de Noël personnalisés : boules, chaussons, calendriers de l’Avent | MCJ Création',
         description='Boules de Noël au prénom, chaussons, calendriers de l’Avent en tissu, chemins de table, dessous de verre, mugs et coussins : des cadeaux de Noël personnalisés, faits main.',
         sur='Noël', h1='Cadeaux de Noël personnalisés, faits main',
         intro='Un prénom, un message, une couleur : des cadeaux et une déco de fête qui ne ressemblent à aucun autre.',
         blocs=[('section', 'noel', None), ('section', 'commande', None)], faq=FAQ_NOEL, fil='Noël'),
    dict(chemin='marches/', titre='Mes prochains marchés de Noël et de créateurs | MCJ Création',
         description='Les prochains marchés de MCJ Création dans le Var et les Bouches-du-Rhône : déco en résine et bois flotté, dessins, cadeaux personnalisés et commandes sur place.',
         sur='Mes marchés', h1='Retrouvez-moi sur les marchés',
         intro='Venez voir les créations en vrai, et passer commande pour une personnalisation.',
         blocs=[('section', 'marches', None), ('section', 'deco', None), ('section', 'contact', None)], faq=FAQ_MARCHES, fil='Mes marchés'),
]

NL = '\n'

# ------------------------------------------------------------------ outils
def element(html, tag, ident):
    m = re.search(r'<%s\b[^>]*\bid="%s"[^>]*>' % (tag, re.escape(ident)), html)
    if not m:
        raise SystemExit('introuvable : %s#%s' % (tag, ident))
    pos, prof = m.end(), 1
    motif = re.compile(r'<(/?)%s\b' % tag)
    while prof:
        n = motif.search(html, pos)
        prof += -1 if n.group(1) else 1
        pos = n.end()
    return html[m.start():html.index('>', pos) + 1]

def pages_cibles():
    return set(v.split('#')[0] for v in MENU.values())

def reecrire_liens(bloc, prefixe):
    """Ancres devenues pages -> prefixe + page ; pages deja relatives -> prefixe + page ; ancres de l'accueil -> prefixe + ancre."""
    for ancre, page in MENU.items():
        bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, page))
    if prefixe:
        for page in pages_cibles():
            bloc = re.sub(r'href="(?!\.\./|https?:)%s' % re.escape(page), 'href="%s%s' % (prefixe, page), bloc)
        for ancre in ANCRES_ACCUEIL:
            bloc = bloc.replace('href="%s"' % ancre, 'href="%s%s"' % (prefixe, ancre))
        bloc = bloc.replace('href="#haut"', 'href="%s"' % prefixe)
    return bloc

def faq_html(faq):
    items = (NL + '      ').join('<details class="revele"><summary>%s</summary><p>%s</p></details>' % (q, a) for q, a in faq)
    return ('  <section class="faq">' + NL + '    <h2 class="faq-titre revele">Questions fréquentes</h2>' + NL
            + '    <div class="faq-liste">' + NL + '      ' + items + NL + '    </div>' + NL + '  </section>')

def jsonld(o):
    return '<script type="application/ld+json">%s</script>' % json.dumps(o, ensure_ascii=False)

def ecrire(chemin, texte):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    io.open(chemin, 'w', encoding='utf-8', newline='').write(texte)

# ------------------------------------------------------------------ accueil
src = io.open(os.path.join(ICI, 'index.html'), encoding='utf-8').read()
tete = src[src.index('<header class="tete"'):src.index('</header>') + 9]
accueil = src.replace(tete, reecrire_liens(tete, ''))
if 'rel="canonical"' not in accueil:
    accueil = accueil.replace('<meta name="description"', '<link rel="canonical" href="%s">' % SITE + NL + '<meta name="description"', 1)
ecrire(os.path.join(ICI, 'index.html'), accueil)
src = accueil

head = src[:src.index('</head>')]
head = re.sub(r'<script type="application/ld\+json">.*?</script>\n?', '', head, flags=re.S)
head = re.sub(r'<link rel="canonical" href="[^"]*">\n?', '', head)
corps_debut = src[src.index('<body>'):src.index('<main id="haut">')]
corps_fin = src[src.index('</main>'):]

def entete_page(titre, description, canonical, prefixe_css):
    h = head
    h = re.sub(r'<title>.*?</title>', '<title>%s</title>' % titre, h)
    h = re.sub(r'<meta name="description" content="[^"]*">', '<meta name="description" content="%s">' % description, h)
    h = re.sub(r'<meta property="og:title" content="[^"]*">', '<meta property="og:title" content="%s">' % titre, h)
    h = re.sub(r'<meta property="og:description" content="[^"]*">', '<meta property="og:description" content="%s">' % description, h)
    if canonical:
        h = h.replace('<meta name="description"', '<link rel="canonical" href="%s">' % canonical + NL + '<meta name="description"', 1)
    return re.sub(r'href="style\.css', 'href="%sstyle.css' % prefixe_css, h)

# ------------------------------------------------------------------ sous-pages
for p in PAGES:
    r = '../'
    h = entete_page(p['titre'], p['description'], SITE + p['chemin'], r)
    ld = [
        {'@context': 'https://schema.org', '@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': 1, 'name': 'Accueil', 'item': SITE},
            {'@type': 'ListItem', 'position': 2, 'name': p['fil'], 'item': SITE + p['chemin']}]},
        {'@context': 'https://schema.org', '@type': 'FAQPage', 'mainEntity': [
            {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}} for q, a in p['faq']]},
    ]
    h += NL.join(jsonld(o) for o in ld) + NL

    debut = reecrire_liens(corps_debut, r)
    actuelle = 'href="%s%s"' % (r, p['chemin'])
    debut = debut.replace(actuelle, actuelle + ' aria-current="page"', 1)

    blocs = []
    for tag, ident, enveloppe in p['blocs']:
        b = element(src, tag, ident)
        b = ('  <section class="%s">' % enveloppe + NL + '    ' + b + NL + '  </section>') if enveloppe else '  ' + b
        blocs.append(reecrire_liens(b, r))

    entete = ('  <nav class="ariane" aria-label="Fil d’Ariane"><a href="%s">Accueil</a><span aria-current="page">%s</span></nav>' % (r, p['fil']) + NL
              + '  <header class="page-entete">' + NL
              + '    <p class="%s">%s</p>' % (ETIQUETTE, p['sur']) + NL
              + '    <h1>%s</h1>' % p['h1'] + NL
              + '    <p>%s</p>' % p['intro'] + NL
              + '    ' + CTA + NL + '  </header>')
    fin = corps_fin.replace('src="app.js', 'src="%sapp.js' % r)
    blocs = [b.replace('src="photos/', 'src="%sphotos/' % r) for b in blocs]
    html = (h + '</head>' + NL + debut + '<main id="haut">' + NL + entete + NL + NL
            + (NL + NL).join(blocs) + NL + NL + faq_html(p['faq']) + NL + fin)
    ecrire(os.path.join(ICI, p['chemin'], 'index.html'), html)

# ------------------------------------------------------------------ sitemap, robots, 404
urls = [SITE] + [SITE + p['chemin'] for p in PAGES]
ecrire(os.path.join(ICI, 'sitemap.xml'),
       '<?xml version="1.0" encoding="UTF-8"?>' + NL + '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">' + NL
       + NL.join('  <url><loc>%s</loc></url>' % u for u in urls) + NL + '</urlset>' + NL)

robots = ('# Apercu : site cache aux moteurs. A la mise en ligne, mettre APERCU = False dans pages-seo.py.' + NL
          + 'User-agent: *' + NL + 'Disallow: /' + NL) if APERCU else ('User-agent: *' + NL + 'Allow: /' + NL)
ecrire(os.path.join(ICI, 'robots.txt'), robots + NL + 'Sitemap: %ssitemap.xml' % SITE + NL)

h404 = entete_page('Page introuvable | ' + re.search(r'<title>(.*?)</title>', head).group(1).split(' : ')[0],
                   'Cette page n’existe pas ou a changé d’adresse.', None, DOSSIER)
if '<meta name="robots"' not in h404:
    h404 = h404.replace('<title>', '<meta name="robots" content="noindex">' + NL + '<title>', 1)
debut404 = reecrire_liens(corps_debut, DOSSIER)
html404 = (h404 + '</head>' + NL + debut404 + '<main id="haut">' + NL
           + '  <header class="page-entete page-404">' + NL
           + '    <p class="%s">Erreur 404</p>' % ETIQUETTE + NL
           + '    <h1>Cette page n’existe pas</h1>' + NL
           + '    <p>Le lien est peut-être ancien, ou la page a changé d’adresse.</p>' + NL
           + '    <a class="%s" href="%s">Revenir à l’accueil</a>' % (BOUTON_404, DOSSIER) + NL
           + '  </header>' + NL + corps_fin.replace('src="app.js', 'src="%sapp.js' % DOSSIER))
ecrire(os.path.join(ICI, '404.html'), html404)
print('%d pages + accueil, sitemap.xml, robots.txt, 404.html' % len(PAGES))
