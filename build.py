#!/usr/bin/env python3
"""Construit le site Blue Sky dans le dossier public/ à partir des fichiers de data/.

Les textes se modifient dans Pages CMS (app.pagescms.org), qui écrit dans data/*.json.
Netlify lance ce script à chaque modification (voir netlify.toml).
"""
import json, os, re, shutil, unicodedata
from email.utils import formatdate
from html import escape
from urllib.parse import quote

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, 'public')
# Adresse publique du site (Netlify fournit URL pendant la construction).
BASE = os.environ.get('URL', 'https://blueskyagence.com').rstrip('/')


def lire(nom):
    with open(os.path.join(ICI, 'data', nom + '.json'), encoding='utf-8') as f:
        return json.load(f)


def e(v):
    """Échappe un texte saisi dans le CMS (garde les retours à la ligne)."""
    return escape(str(v or '')).replace('\n', '<br>')


def img(chemin):
    """Chemin d'une image envoyée dans le CMS."""
    c = str(chemin or '').strip()
    if not c:
        return ''
    if c.startswith(('http://', 'https://', '/')):
        return c
    return '/' + c


def lien(v):
    v = str(v or '').strip()
    if v.lower().startswith(('javascript:', 'data:')):
        return '#'
    return escape(v, quote=True)


SITE = lire('site')
WA_NUM = ''.join(ch for ch in str(SITE.get('whatsapp_numero', '')) if ch.isdigit())
WA = f'https://wa.me/{WA_NUM}'
TEL = e(SITE.get('whatsapp_affiche'))
MAIL = e(SITE.get('email'))

ICONES = {
    'facebook': ('Facebook', '<path fill="currentColor" d="M14 8h3V4h-3c-2.8 0-4 1.9-4 4.3V10H7v4h3v8h4v-8h3l1-4h-4V8.6c0-.4.3-.6.6-.6z"/>'),
    'instagram': ('Instagram', '<rect x="3" y="3" width="18" height="18" rx="5" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="12" cy="12" r="4" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="17.3" cy="6.7" r="1.3" fill="currentColor"/>'),
    'linkedin': ('LinkedIn', '<path fill="currentColor" d="M4 9h3v11H4zM5.5 4a1.75 1.75 0 1 1 0 3.5 1.75 1.75 0 0 1 0-3.5zM10 9h3v1.6c.5-.9 1.7-1.8 3.4-1.8 3.2 0 3.6 2.1 3.6 4.8V20h-3v-5.6c0-1.3 0-3-1.9-3s-2.1 1.4-2.1 2.9V20h-3z"/>'),
    'tiktok': ('TikTok', '<path fill="currentColor" d="M16 3c.4 2.3 1.9 3.8 4 4v3.2c-1.5 0-2.9-.5-4-1.2V15a6 6 0 1 1-6-6v3.3a2.7 2.7 0 1 0 2.7 2.7V3z"/>'),
    'youtube': ('YouTube', '<path fill="currentColor" fill-rule="evenodd" d="M6 5h12a4 4 0 0 1 4 4v6a4 4 0 0 1-4 4H6a4 4 0 0 1-4-4V9a4 4 0 0 1 4-4zm4 4v6l5-3z"/>'),
    'whatsapp': ('WhatsApp', '<path fill="currentColor" d="M12 2a10 10 0 0 0-8.6 15.1L2 22l5-1.3A10 10 0 1 0 12 2zm0 2a8 8 0 1 1-4.1 14.9l-.3-.2-3 .8.8-2.9-.2-.3A8 8 0 0 1 12 4zm-3.2 4c-.2 0-.5 0-.7.3-.3.3-1 1-1 2.4s1 2.8 1.2 3c.1.2 2 3.1 4.9 4.3 2.4 1 2.9.8 3.4.7.5 0 1.7-.7 1.9-1.4.2-.7.2-1.2.2-1.4l-.5-.3-1.9-.9c-.3-.1-.5-.1-.7.1l-.9 1.1c-.2.2-.3.2-.6.1-.3-.1-1.2-.4-2.2-1.4-.8-.7-1.4-1.6-1.5-1.9-.2-.3 0-.4.1-.6l.5-.5.3-.5v-.5l-.9-2.1c-.2-.5-.4-.5-.6-.5z"/>'),
    'x': ('X', '<path d="M4 4l16 16M20 4L4 20" stroke="currentColor" stroke-width="2.4" stroke-linecap="round"/>'),
}


def reseaux(cls='social'):
    out = []
    liste = dict(SITE.get('reseaux') or {})
    if WA_NUM:
        liste['whatsapp'] = WA
    for k, u in liste.items():
        u = str(u or '').strip()
        if not u or k not in ICONES:
            continue
        if not u.startswith('http'):
            u = 'https://' + u
        nom, svg = ICONES[k]
        out.append(f'<a href="{lien(u)}" target="_blank" rel="noopener" aria-label="Blue Sky sur {nom}" title="{nom}"><svg viewBox="0 0 24 24" width="20" height="20" aria-hidden="true">{svg}</svg></a>')
    return f'<div class="{cls}">{"".join(out)}</div>' if out else ''


# ---------- préparation du dossier ----------
if os.path.isdir(OUT):
    shutil.rmtree(OUT)
shutil.copytree(os.path.join(ICI, 'static'), OUT)
if os.path.isdir(os.path.join(ICI, 'images')):
    shutil.copytree(os.path.join(ICI, 'images'), os.path.join(OUT, 'images'), dirs_exist_ok=True)
shutil.copy(os.path.join(ICI, 'modeles', 'style.css'), os.path.join(OUT, 'style.css'))
cit = [[c.get('texte', ''), c.get('auteur', '')] for c in lire('citations').get('citations', []) if c.get('texte')]
js = open(os.path.join(ICI, 'modeles', 'site.js'), encoding='utf-8').read()
js = js.replace('__CITATIONS__', json.dumps(cit, ensure_ascii=False)).replace('__WA__', WA_NUM)
open(os.path.join(OUT, 'site.js'), 'w', encoding='utf-8').write(js)


def write(nom, html):
    open(os.path.join(OUT, nom), 'w', encoding='utf-8').write(html)


# ---------- éléments communs ----------
def head(title, desc):
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:site_name" content="Blue Sky">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{BASE}/logo-blue-sky.png">
<link rel="icon" href="/logo-blue-sky.png">
<link rel="alternate" type="application/rss+xml" title="Blue Sky : News et offres" href="/flux.xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Poppins:wght@500;600;700;800&family=Figtree:wght@400;500;600;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/style.css">
</head>
<body>
'''


def nav(cur):
    def a(href, label, key, cls=''):
        c = f' class="{cls}"' if cls else ''
        cu = ' aria-current="page"' if key == cur else ''
        return f'<a href="{href}"{c}{cu}>{label}</a>'
    ag = ' cur' if cur == 'agence' else ''
    premiere = cit[0] if cit else ['', '']
    return f'''<div class="topbar">
  <div class="wrap">
    <nav class="nav" aria-label="Menu principal">
      <a class="logo" href="index.html" aria-label="Blue Sky, accueil"><img src="/logo-blue-sky-blanc.png" alt="Blue Sky" width="160" height="66"><small>Agence Média<br>&amp; Événementiel</small></a>
      <button class="burger" type="button" aria-expanded="false" aria-controls="menu">Menu</button>
      <ul class="menu" id="menu">
        <li>{a('index.html', 'Accueil', 'accueil')}</li>
        <li class="has-sub{ag}"><button class="sub-t" type="button" aria-expanded="false">Agence</button>
          <ul class="submenu">
            <li><a href="agence.html#genese">Genèse et Histoire</a></li>
            <li><a href="agence.html#equipage">Équipage</a></li>
          </ul>
        </li>
        <li>{a('prestations.html', 'Nos prestations', 'prestations')}</li>
        <li>{a('clients-partenaires.html', 'Clients et Partenaires', 'clients')}</li>
        <li>{a('news.html', 'News', 'news')}</li>
        <li>{a('contact.html', 'Contact', 'contact', 'm-contact')}</li>
      </ul>
    </nav>
  </div>
  <div class="quote-bar" aria-label="Citation du jour">
    <span class="lab">Citation du jour</span>
    <div class="track"><span class="run" id="citation"><em>« {e(premiere[0])} »</em><span class="who">— {e(premiere[1])}</span></span></div>
  </div>
</div>
'''


FOOT = f'''<footer>
  <div class="wrap">
    <span class="fl"><img src="/logo-blue-sky.png" alt="Blue Sky" height="34">© 2026 Blue Sky · Agence Média &amp; Événementiel</span>
    {reseaux()}
    <span><a href="fidelite.html">Avantage Fidélité</a> · <a href="{WA}">{TEL}</a> · <a href="mailto:{MAIL}">{MAIL}</a></span>
  </div>
</footer>
<script src="/site.js"></script>
</body>
</html>
'''


def page_head(kicker, title, text):
    return f'''<header class="page-head">
  <div class="wrap">
    <div class="kicker">{e(kicker)}</div>
    <h1>{e(title)}</h1>
    <p>{e(text)}</p>
  </div>
</header>
'''


# ---------- Accueil ----------
acc = SITE.get('accueil', {})
opps = ''.join(f'<li><a href="{lien(o.get("lien")) or "#"}"><b>{e(o.get("titre"))}</b>{" : " + e(o.get("texte")) if o.get("texte") else ""}</a></li>'
               for o in lire('opportunites').get('opportunites', []))
write('index.html', head('Blue Sky Agence · Média & Événementiel à Abidjan', acc.get('texte', '')) + nav('accueil') + f'''
<header class="hero">
  <canvas id="sky" aria-hidden="true"></canvas>
  <div class="wrap">
    <div class="hero-grid">
      <div class="hero-body">
        <div class="kicker" style="color:var(--cyan)">{e(acc.get('surtitre'))}</div>
        <h1>{e(acc.get('titre'))} <span>{e(acc.get('titre_couleur'))}</span></h1>
        <p>{e(acc.get('texte'))}</p>
      </div>
      <div class="visuals" aria-label="Nos prestations en images">
        <figure class="v1"><img src="/img/media.svg" alt="Média : micro et journal"><figcaption>Média</figcaption></figure>
        <figure class="v2"><img src="/img/evenement.svg" alt="Conférences de presse"><figcaption>Conférences</figcaption></figure>
        <figure class="v3"><img src="/img/mariage.svg" alt="Mariages"><figcaption>Mariages</figcaption></figure>
        <figure class="v4"><img src="/img/editions.svg" alt="Éditions"><figcaption>Éditions</figcaption></figure>
      </div>
    </div>
    <div class="cta">
      <a class="btn sun big" href="contact.html">{e(acc.get('bouton_devis'))}</a>
      <a class="btn ghost big" href="fidelite.html">{e(acc.get('bouton_fidelite'))}</a>
    </div>
  </div>
</header>

<section class="ticker" aria-label="Opportunités à saisir">
  <h2 class="lab">Opportunités à saisir</h2>
  <div class="track">
    <div class="run">
      <ul>{opps}</ul>
      <ul aria-hidden="true">{opps}</ul>
    </div>
  </div>
</section>
''' + FOOT)


# ---------- Agence ----------
AG = lire('agence')


def initiales(nom):
    p = [x for x in str(nom).split() if x[:1].isalpha()]
    return ''.join(x[0] for x in p[:2]).upper() or '?'


def data_img(m):
    c = img(m.get('photo'))
    return f' data-img="{lien(c)}"' if c else ''


def contacts(m):
    out = []
    w = ''.join(ch for ch in str(m.get('whatsapp', '')) if ch.isdigit())
    if w:
        out.append(f'<li><a href="https://wa.me/{w}">WhatsApp</a></li>')
    if m.get('email'):
        out.append(f'<li><a href="mailto:{lien(m["email"])}">{e(m["email"])}</a></li>')
    return f'<ul class="contacts">{"".join(out)}</ul>' if out else ''


membres = lire('equipe').get('membres', [])
lead, crew = (membres[0], membres[1:]) if membres else (None, [])
lead_html = ''
if lead:
    lead_html = f'''<div class="lead person">
        <div class="photo"{data_img(lead)}><span>{e(initiales(lead.get('nom')))}</span></div>
        <div>
          <h3>{e(lead.get('nom'))}</h3>
          <div class="role">{e(lead.get('fonction'))}</div>
          <p>{e(lead.get('presentation'))}</p>
          {contacts(lead)}
        </div>
      </div>'''
crew_html = '\n        '.join(f'''<article class="person">
          <div class="photo"{data_img(m)}><span>{e(initiales(m.get('nom')))}</span></div>
          <h3>{e(m.get('nom'))}</h3>
          <div class="role">{e(m.get('fonction'))}</div>
          <p>{e(m.get('presentation'))}</p>
          {contacts(m)}
        </article>''' for m in crew)
histoire = ''.join(f'<p>{e(p)}</p>' for p in AG.get('histoire', []) if p)
dates = ''.join(f'<li><b>{e(d.get("annee"))}</b>{e(d.get("texte"))}</li>' for d in AG.get('dates', []))
write('agence.html', head("L'agence · Blue Sky", AG.get('intro', '')) + nav('agence') + page_head("L'agence", AG.get('titre'), AG.get('intro')) + f'''
<main>
  <section class="sec" id="genese">
    <div class="wrap">
      <div class="sec-head"><div class="kicker">Genèse et Histoire</div><h2>{e(AG.get('histoire_titre'))}</h2></div>
      <div class="prose">{histoire}</div>
      {'<ol class="timeline">' + dates + '</ol>' if dates else ''}
    </div>
  </section>

  <section class="sec" id="equipage">
    <div class="wrap">
      <div class="sec-head"><div class="kicker">Équipage</div><h2>{e(AG.get('equipe_titre'))}</h2></div>
      {lead_html}
      <div class="crew">
        {crew_html}
      </div>
    </div>
  </section>
</main>
''' + FOOT)


# ---------- Prestations ----------
PR = lire('prestations')


def services(lst):
    return '\n        '.join(f'<article class="svc"><span class="n">{i:02d}</span><h3>{e(s.get("titre"))}</h3><p>{e(s.get("texte"))}</p></article>'
                             for i, s in enumerate(lst, 1))


livres = lire('livres').get('livres', [])
mail_cmd = SITE.get('email_commandes') or SITE.get('email')


def livre(b, i):
    cov = img(b.get('couverture'))
    if cov:
        cover = f'<div class="cover" style="background:#0A1233 url(\'{lien(cov)}\') center/cover"></div>'
    else:
        coul = b.get('couleur') or '#14233A'
        if not (coul.startswith('#') and len(coul) in (4, 7)):
            coul = '#14233A'
        cover = f'<div class="cover" style="background:{coul}"><span class="a">Isaac Krouman</span><span class="t">{e(b.get("titre"))}</span><span class="g">{e(b.get("genre"))}</span></div>'
    btn = ''
    if b.get('bouton'):
        sujet = quote('Commande - ' + str(b.get('titre', '')))
        btn = f'<a class="btn dark" href="mailto:{lien(mail_cmd)}?subject={sujet}">{e(b["bouton"])}</a>'
    ok = ' ok' if b.get('disponible') else ''
    return f'''<article class="book">
          {cover}
          <span class="status{ok}">{e(b.get('statut'))}</span>
          <h3>{e(b.get('titre'))}</h3>
          <p>{e(b.get('description'))}</p>
          {btn}
        </article>'''


med, evt = PR.get('media', {}), PR.get('evenementiel', {})
write('prestations.html', head('Nos prestations · Blue Sky', PR.get('intro', '')) + nav('prestations') + page_head('Nos prestations', PR.get('titre'), PR.get('intro')) + f'''<main>
  <section class="pole" id="media">
    <div class="wrap">
      <div class="pole-head"><div><div class="kicker">Pôle 1</div><h2>Média</h2></div><p>{e(med.get('texte'))}</p></div>
      <div class="services">
        {services(med.get('services', []))}
      </div>
    </div>
  </section>
  <section class="pole events" id="evenementiel">
    <div class="wrap">
      <div class="pole-head"><div><div class="kicker">Pôle 2</div><h2>Événementiel</h2></div><p>{e(evt.get('texte'))}</p></div>
      <div class="services">
        {services(evt.get('services', []))}
      </div>
    </div>
  </section>
  <section class="editions" id="editions">
    <div class="wrap">
      <div class="pole-head"><div><div class="kicker">Pôle 3</div><h2>Éditions</h2></div><p>{e(PR.get('editions_texte'))}</p></div>
      <div class="books">
        {''.join(livre(b, i) for i, b in enumerate(livres))}
      </div>
    </div>
  </section>
  <section class="cta-end">
    <div class="wrap"><h2>Un projet en tête ?</h2><a class="btn sun big" href="contact.html">Demander gratuitement un devis</a></div>
  </section>
</main>
''' + FOOT)


# ---------- Fidélité ----------
FI = lire('fidelite')
packs = FI.get('packages', [])


def pack(p):
    star = bool(p.get('mis_en_avant'))
    li = ''.join(f'<li>{e(x)}</li>' for x in p.get('contenu', []) if x)
    return f'''<article class="pack{' star' if star else ''}">
          <span class="tag">{e(p.get('etiquette'))}</span>
          <h3>{e(p.get('nom'))}</h3>
          <p class="for">{e(p.get('pour_qui'))}</p>
          <ul>{li}</ul>
          <div class="price">Prix : {e(p.get('prix'))}</div>
          <a class="btn {'sun' if star else 'dark'}" href="contact.html?prestation={quote(str(p.get('nom', '')))}">Je choisis ce pack</a>
        </article>'''


perks = ''.join(f'<div class="perk"><div class="ic">{e(a.get("icone"))}</div><h3>{e(a.get("titre"))}</h3><p>{e(a.get("texte"))}</p></div>' for a in FI.get('avantages', []))
write('fidelite.html', head('Votre avantage Fidélité · Blue Sky', FI.get('intro', '')) + nav('fidelite') + page_head('Votre avantage Fidélité', FI.get('titre'), FI.get('intro')) + f'''
<main>
  <section class="sec">
    <div class="wrap">
      <div class="sec-head"><div class="kicker">Vos avantages</div><h2>Ce que la fidélité vous apporte</h2></div>
      <div class="perks">{perks}</div>
    </div>
  </section>
  <section class="sec" id="packages">
    <div class="wrap">
      <div class="sec-head"><div class="kicker">Nos packages</div><h2>Choisissez votre formule</h2><p>{e(FI.get('packages_texte'))}</p></div>
      <div class="packs">
        {''.join(pack(p) for p in packs)}
      </div>
    </div>
  </section>
</main>
''' + FOOT)


# ---------- Clients ----------
CL = lire('clients')
cl = CL.get('clients', [])
cases = []
for c in cl:
    inner = f'<img src="{lien(img(c.get("logo")))}" alt="{e(c.get("nom"))}" style="max-width:100%;max-height:100%;object-fit:contain">' if c.get('logo') else e(c.get('nom'))
    if c.get('lien'):
        inner = f'<a href="{lien(c["lien"])}" style="display:flex;align-items:center;justify-content:center;width:100%;height:100%">{inner}</a>'
    cases.append(f'<div style="border-style:solid">{inner}</div>')
if not cases:
    cases = [f'<div>Logo {i}<br>à ajouter</div>' for i in range(1, 5)]
write('clients-partenaires.html', head('Clients et Partenaires · Blue Sky', CL.get('intro', '')) + nav('clients') + page_head('Clients et Partenaires', 'Ils nous font confiance.', CL.get('intro')) + f'''
<main>
  <section class="sec">
    <div class="wrap">
      <div class="sec-head"><div class="kicker">Nos clients</div><h2>Références</h2></div>
      <div class="logos">
        {''.join(cases)}
      </div>
      <div class="band">
        <div><h3>Devenir partenaire</h3><p style="margin:6px 0 0;color:var(--muted)">Médias, prestataires, lieux d'événements : travaillons ensemble.</p></div>
        <a class="btn dark big" href="contact.html?prestation=Autre%20demande">Nous écrire</a>
      </div>
    </div>
  </section>
</main>
''' + FOOT)


# ---------- News ----------
def ancre(t):
    t = unicodedata.normalize('NFKD', str(t or '')).encode('ascii', 'ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+', '-', t).strip('-') or 'article'


def article(a):
    im = img(a.get('image'))
    vis_style = f' style="background:#010D49 url(\'{lien(im)}\') center/cover"' if im else ''
    more = f'<a href="{lien(a["lien"])}" style="font-weight:700;color:var(--sky)">En savoir plus →</a>' if a.get('lien') else ''
    return f'''<article class="post{' has-img' if im else ''}" id="{ancre(a.get('titre'))}"><div class="vis"{vis_style}><span>{e(a.get('categorie'))}</span></div><div class="txt"><time>{e(a.get('date'))}</time><h3>{e(a.get('titre'))}</h3><p>{e(a.get('texte'))}</p>{more}</div></article>'''


write('news.html', head('News · Blue Sky', "L'actualité de Blue Sky.") + nav('news') + page_head('News', "L'actualité de Blue Sky.", 'Nos nouveautés, nos événements et nos publications.') + f'''
<main>
  <section class="sec">
    <div class="wrap">
      <div class="news">
        {''.join(article(a) for a in lire('news').get('articles', []))}
      </div>
    </div>
  </section>
</main>
''' + FOOT)


# ---------- Contact ----------
def opts(lst, key):
    return ''.join(f'<option>{e(x.get(key))}</option>' for x in lst if x.get(key))


write('contact.html', head('Contact · Blue Sky', 'Contactez Blue Sky et demandez gratuitement un devis.') + nav('contact') + f'''<main>
  <section class="devis" id="devis">
    <div class="wrap">
      <div>
        <div class="kicker">Devis gratuit</div>
        <h1 style="font-size:clamp(36px,5vw,60px);font-weight:800">Parlons de votre <span style="color:var(--cyan)">projet.</span></h1>
        <p style="color:#C3D3EA;max-width:44ch">Décrivez votre besoin. Le formulaire prépare votre message, que vous envoyez ensuite sur WhatsApp.</p>
        <dl>
          <div><dt>WhatsApp</dt><dd><a href="{WA}">{TEL}</a></dd></div>
          <div><dt>E-mail</dt><dd><a href="mailto:{MAIL}">{MAIL}</a></dd></div>
          <div><dt>Adresse</dt><dd>{e(SITE.get('adresse'))}</dd></div>
          {('<div><dt>Suivez-nous</dt><dd>' + reseaux('social light') + '</dd></div>') if reseaux() else ''}
        </dl>
      </div>
      <form id="devisForm" novalidate>
        <div class="row2">
          <div><label for="nom">Nom</label><input id="nom" name="nom" autocomplete="name" required></div>
          <div><label for="tel">Téléphone</label><input id="tel" name="tel" type="tel" autocomplete="tel"></div>
        </div>
        <div>
          <label for="service">Prestation</label>
          <select id="service" name="service">
            <optgroup label="Média">{opts(med.get('services', []), 'titre')}</optgroup>
            <optgroup label="Événementiel">{opts(evt.get('services', []), 'titre')}</optgroup>
            <optgroup label="Packages Fidélité">{opts(packs, 'nom')}</optgroup>
            <option>Autre demande</option>
          </select>
        </div>
        <div><label for="msg">Votre besoin</label><textarea id="msg" name="msg" placeholder="Date, lieu, nombre de personnes, délai…"></textarea></div>
        <a class="btn sun" id="sendLink" href="{WA}">Préparer mon message WhatsApp</a>
        <p class="form-note">WhatsApp s'ouvre avec votre message déjà rédigé : il ne reste qu'à l'envoyer.</p>
      </form>
    </div>
  </section>
</main>
''' + FOOT)

# ---------- Flux RSS (publication automatique sur Facebook) ----------
def absolu(v):
    v = str(v or '').strip()
    if not v or v.lower().startswith(('javascript:', 'data:')):
        return ''
    if v.startswith(('http://', 'https://')):
        return v
    return BASE + '/' + v.lstrip('/')


def x(v):
    return escape(str(v or ''), quote=True)


def item(titre, texte, lien_page, guid, image=''):
    im = absolu(image)
    desc = x(texte)
    encl = ''
    if im:
        desc = x(f'<p><img src="{x(im)}" alt=""></p>') + desc
        ext = im.rsplit('.', 1)[-1].lower()
        mime = {'png': 'image/png', 'webp': 'image/webp', 'gif': 'image/gif'}.get(ext, 'image/jpeg')
        encl = f'<enclosure url="{x(im)}" length="0" type="{mime}"/>'
    return f'''  <item>
    <title>{x(titre)}</title>
    <link>{x(lien_page)}</link>
    <guid isPermaLink="false">{x(guid)}</guid>
    <description>{desc}</description>{encl}
  </item>
'''


items = []
for a in lire('news').get('articles', []):
    if not a.get('titre'):
        continue
    t = a['titre']
    items.append(item(t, a.get('texte') or t, absolu(a.get('lien')) or f'{BASE}/news.html#{ancre(t)}', 'news-' + ancre(t), a.get('image')))
for o in lire('opportunites').get('opportunites', []):
    if not o.get('titre'):
        continue
    t = o['titre']
    items.append(item(f"{t} : {o.get('texte') or ''}".strip(' :'), 'Toutes les infos sur notre site.', absolu(o.get('lien')) or BASE + '/', 'offre-' + ancre(t + ' ' + str(o.get('texte') or ''))))

open(os.path.join(OUT, 'flux.xml'), 'w', encoding='utf-8').write(f'''<?xml version="1.0" encoding="utf-8"?>
<rss version="2.0">
<channel>
  <title>Blue Sky : News et offres</title>
  <link>{BASE}/</link>
  <description>L'actualité et les offres de Blue Sky, agence Média et Événementiel.</description>
  <language>fr</language>
  <lastBuildDate>{formatdate(usegmt=True)}</lastBuildDate>
{''.join(items)}</channel>
</rss>
''')

print('Site construit dans', OUT)
