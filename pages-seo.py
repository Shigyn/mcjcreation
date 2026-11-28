# MCJ my creations : genere les pages SEO a partir de index.html (en-tete, pied et sections reutilises),
# plus sitemap.xml, robots.txt et 404.html.
# Usage : python -I pages-seo.py   (relancer apres toute modification de index.html)
import io, json, os, re

ICI = os.path.dirname(os.path.abspath(__file__))
SITE = 'https://shigyn.github.io/mcjcreation/'
DOSSIER = '/mcjcreation/'       # chemin du site sur GitHub Pages (pour la page 404)
APERCU = True                   # False a la mise en ligne : robots.txt ouvert

# Ancres de l'accueil qui deviennent des pages dediees
MENU = {'#creations': 'creations/', '#cadeaux': 'idees-cadeaux/', '#restaurants': 'restaurants/', '#marches': 'marches/'}
# Ancres qui restent sur l'accueil (depuis une sous-page : ../#ancre)
ANCRES_ACCUEIL = ('#galerie', '#commande', '#faq', '#contact')
ETIQUETTE = 'sur-titre'
CTA = '<a class="bouton bouton-plein" href="https://www.instagram.com/m.c.j_my_creations/" target="_blank" rel="noopener">Écrire sur Instagram</a>'
BOUTON_404 = 'bouton bouton-plein'

FAQ_CREA = [
    ('Que crée MCJ my créations ?', 'De la déco en résine (plateaux, vide-poches, porte-encens), des stylos et des figurines en résine, des pièces en bois flotté et résine lumineuse, des dessins encadrés et des jeux faits main.'),
    ('Peut-on choisir les couleurs ?', 'Oui : sur commande, Christelle adapte les couleurs, les paillettes et les inclusions à votre idée ou à votre intérieur.'),
    ('Est-ce que ça fait un bon cadeau ?', 'C’est même fait pour ça : chaque pièce est unique, et un stylo ou une figurine en résine se glisse facilement sous le sapin.'),
]
FAQ_RESTO = [
    ('Qu’est-ce qu’une carte de réservation originale ?', 'Une carte « Réservé » dessinée à la main (une grenouille, une chouette, un toucan…) au lieu d’un modèle standard : elle fait partie de la décoration et fait sourire les clients.'),
    ('Peut-on commander pour tout le restaurant ?', 'Oui, en petite ou en grande série. Un modèle vous est proposé avant de lancer la fabrication.'),
    ('Dans quel secteur ?', 'Christelle est aux Pennes-Mirabeau et travaille avec les restaurants des Bouches-du-Rhône. Pour plus loin, écrivez-lui.'),
]
FAQ_MARCHES = [
    ('Où trouver MCJ my créations ?', 'Sur les marchés de Noël et de créateurs des Bouches-du-Rhône : Trets, Meyreuil et alentours. Les prochaines dates sont sur cette page et sur Instagram.'),
    ('Que trouve-t-on sur le stand ?', 'La déco en résine, le bois flotté, les stylos, les figurines et les dessins. On peut aussi y passer commande.'),
    ('Vous organisez un marché ?', 'Écrivez à Christelle sur Instagram, @m.c.j_my_creations.'),
]
FAQ_CADEAUX = [
    ('Quel cadeau fait main offrir pour Noël ?', 'Un stylo ou une figurine en résine pour un petit cadeau, un plateau ou un bouddha porte-encens pour la déco, une pièce en bois flotté ou un dessin encadré. Ou une pièce sur mesure aux couleurs de la personne.'),
    ('Quand faut-il commander pour Noël ?', 'Le plus tôt possible : la résine demande quelques jours de séchage avant le démoulage et la finition.'),
    ('Peut-on récupérer son cadeau sur un marché ?', 'Oui : sur un des marchés de Noël où Christelle tient un stand, en main propre aux Pennes-Mirabeau, ou par envoi.'),
]

PAGES = [
    dict(chemin='creations/', titre='Déco en résine, stylos, figurines, bois flotté et dessins faits main | MCJ my créations',
         description='Plateaux et porte-encens en résine, stylos et figurines en résine, bois flotté lumineux, dessins encadrés : des pièces uniques faites main aux Pennes-Mirabeau.',
         sur='Créations', h1='Résine, bois flotté et dessins faits main',
         intro='Chaque pièce est coulée, travaillée ou dessinée à la main, et ne se refait jamais tout à fait pareil.',
         blocs=[('section', 'creations', None), ('section', 'galerie', None), ('section', 'commande', None)], faq=FAQ_CREA, fil='Créations'),
    dict(chemin='idees-cadeaux/', titre='Idées cadeaux faits main pour Noël : résine, bois flotté, dessins | MCJ my créations',
         description='Idées cadeaux de Noël faits main près de Marseille et Aix : bouddha porte-encens, plateau et stylos en résine, bois flotté lumineux, figurines, dessins encadrés. Pièces uniques aux Pennes-Mirabeau.',
         sur='Idées cadeaux', h1='Des idées cadeaux faites main, uniques',
         intro='Pour Noël, un anniversaire ou juste pour faire plaisir : une pièce qui n’existe qu’une fois.',
         blocs=[('section', 'cadeaux', None), ('section', 'galerie', None), ('section', 'commande', None)], faq=FAQ_CADEAUX, fil='Idées cadeaux'),
    dict(chemin='restaurants/', titre='Cartes de réservation originales pour restaurants | MCJ my créations',
         description='Des cartes « Réservé » originales, au nom et aux couleurs de votre restaurant, créées à la main aux Pennes-Mirabeau. En petite ou en grande série.',
         sur='Restaurants', h1='Des cartes de réservation à l’image de votre restaurant',
         intro='Une table réservée peut déjà raconter votre maison : au nom, aux couleurs et au style de votre établissement.',
         blocs=[('section', 'restaurants', None), ('section', 'contact', None)], faq=FAQ_RESTO, fil='Restaurants'),
    dict(chemin='marches/', titre='Mes prochains marchés de Noël et de créateurs | MCJ my créations',
         description='Les prochains marchés de MCJ my créations dans les Bouches-du-Rhône : déco en résine, bois flotté, stylos, figurines et dessins, et commandes sur place.',
         sur='Mes marchés', h1='Retrouvez-moi sur les marchés',
         intro='Venez voir les créations en vrai, les toucher, et passer commande.',
         blocs=[('section', 'marches', None), ('section', 'contact', None)], faq=FAQ_MARCHES, fil='Mes marchés'),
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
