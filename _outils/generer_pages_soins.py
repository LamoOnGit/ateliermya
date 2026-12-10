# -*- coding: utf-8 -*-
"""
Génère toutes les pages "éditoriales" du site à partir des fichiers de contenu :
  • soins/*.html            pages prestations       (contenu_soins.py)
  • soins/index.html        soins & tarifs + quiz
  • journal/*.html          articles                (contenu_journal.py)
  • assets/catalogue.js     catalogue pour le navigateur (quiz, carte cadeau)
  • supabase/functions/_shared/catalogue.json   catalogue pour les fonctions serveur (vérif. des prix)
  • sitemap.xml

Usage (depuis la racine du projet) :
    python3 _outils/generer_pages_soins.py
"""
import json, os, re, sys, math, datetime, urllib.parse, html as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from contenu_soins import (SOINS, PLANITY, U, CONTRE_COMMUNES, OBJECTIFS,  # noqa: E402
                           NON_OFFRABLES, AVANT_APRES, MYRIAM)
from contenu_journal import ARTICLES  # noqa: E402
from contenu_villes import VILLES, INSTITUT_GEO  # noqa: E402
import avis_google as AG  # noqa: E402


# ─── Avis Google (seule source d'avis du site) ──────────────────────────────
def note_fr():
    return f"{AG.NOTE:.1f}".replace(".", ",") if AG.NOTE else ""


def etoiles(n=None):
    n = round(n or AG.NOTE or 5)
    return "★" * n + "☆" * (5 - n)


def resume_avis(court=False):
    """« 4,9 / 5 · 87 avis Google » — ou un simple lien si la note n'est pas encore renseignée."""
    if AG.NOTE and AG.NOMBRE:
        return f"{note_fr()} · {AG.NOMBRE} avis" if court else f"{note_fr()} / 5 · {AG.NOMBRE} avis Google"
    return "Avis Google" if court else "Nos avis Google"

# ⚠️ Domaine définitif du site : à changer ici le jour où le nom de domaine est
# branché (ex. https://lateliermyaparis.fr), puis relancer le script.
SITE = "https://lateliermya.fr"
TODAY = datetime.date.today().isoformat()
YEAR = datetime.date.today().year
BY_SLUG = {s["slug"]: s for s in SOINS}
R = "../"  # toutes les pages générées sont à un niveau de profondeur
EXT = 'target="_blank" rel="noopener"'

LIBELLES = {
    "head-spa": ("le Head Spa", "Head Spa"),
    "kobido": ("le Kobido", "Kobido"),
    "drainage-lymphatique": ("le drainage lymphatique", "drainage lymphatique"),
    "drainage-lymphatique-visage": ("le drainage du visage", "drainage visage"),
    "drainage-jambes-legeres": ("le drainage jambes légères", "drainage jambes légères"),
    "maderotherapie": ("la madérothérapie", "séance de madérothérapie"),
    "masque-led": ("le masque LED", "soin LED"),
}
MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]

def fonts(r=""):
    """Police hébergée sur le site (plus de requête bloquante vers Google Fonts)."""
    face = ("@font-face{{font-family:'Bricolage Grotesque';font-style:normal;font-weight:300 700;font-display:swap;"
            "src:url({r}assets/fonts/bricolage-{s}.woff2) format('woff2');unicode-range:{u}}}")
    return (f'<link rel="preload" href="{r}assets/fonts/bricolage-latin.woff2" as="font" type="font/woff2" crossorigin>\n<style>'
            + face.format(r=r, s="latin-ext", u="U+0100-02BA,U+02BD-02C5,U+02C7-02CC,U+02CE-02D7,U+02DD-02FF,U+1D00-1DBF,U+1E00-1E9F,U+1EF2-1EFF,U+2020,U+20A0-20AB,U+20AD-20C4,U+2113,U+2C60-2C7F,U+A720-A7FF")
            + face.format(r=r, s="latin", u="U+0000-00FF,U+0131,U+0152-0153,U+02BB-02BC,U+02C6,U+02DA,U+02DC,U+0304,U+0308,U+0329,U+2000-206F,U+20AC,U+2122,U+2191,U+2193,U+2212,U+2215,U+FEFF,U+FFFD")
            + "</style>")


def typo_inline():
    """assets/typo.css copié dans la page (évite une requête bloquante de plus)."""
    with open(os.path.join(ROOT, "assets", "typo.css"), encoding="utf-8") as fh:
        css = re.sub(r"/\*.*?\*/", "", fh.read(), flags=re.S)
    return "<style>" + re.sub(r"\s*\n\s*", "", css) + "</style>"


FAVICON = "data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 40 40'%3E%3Ccircle cx='20' cy='20' r='19' fill='%23F5F1EA'/%3E%3Cg fill='none' stroke='%238B5A43' stroke-width='1.6'%3E%3Cellipse cx='20' cy='14' rx='5.5' ry='8' transform='rotate(0 20 20)'/%3E%3Cellipse cx='20' cy='14' rx='5.5' ry='8' transform='rotate(120 20 20)'/%3E%3Cellipse cx='20' cy='14' rx='5.5' ry='8' transform='rotate(240 20 20)'/%3E%3C/g%3E%3Ccircle cx='20' cy='20' r='2' fill='%23C4856A'/%3E%3C/svg%3E"

# Verrou de préprod — à retirer à la mise en ligne (mettre LOCK = "")
LOCK = """<!-- ─── Verrou d'accès temporaire (préprod uniquement, pas une vraie sécurité) ─── -->
<div id="siteLockOverlay" style="position:fixed;inset:0;z-index:99999;background:#37291D;color:#FDFAF7;display:flex;align-items:center;justify-content:center;font-family:sans-serif;">
  <div style="text-align:center;max-width:320px;padding:2rem">
    <div style="font-size:0.75rem;letter-spacing:0.15em;text-transform:uppercase;color:#C4856A;margin-bottom:1rem">Site en cours de développement</div>
    <input type="text" id="siteLockUser" placeholder="Nom d'utilisateur" autocomplete="off" style="width:100%;padding:0.7rem 1rem;border-radius:6px;border:none;margin-bottom:0.6rem;font-size:0.95rem;box-sizing:border-box">
    <input type="password" id="siteLockInput" placeholder="Mot de passe" style="width:100%;padding:0.7rem 1rem;border-radius:6px;border:none;margin-bottom:0.8rem;font-size:0.95rem;box-sizing:border-box">
    <button type="button" id="siteLockBtn" style="width:100%;padding:0.7rem;border-radius:999px;border:none;background:#8B5A43;color:#FDFAF7;cursor:pointer;font-size:0.85rem;letter-spacing:0.05em;text-transform:uppercase">Entrer</button>
    <div id="siteLockError" style="color:#E8A0A0;font-size:0.78rem;margin-top:0.7rem;display:none">Identifiants incorrects</div>
  </div>
</div>
<script>
(function () {
  var SITE_USERNAME = 'lamoagency';
  var SITE_PASSWORD = 'OHrmZRRp06_eqyGV';
  try { if (sessionStorage.getItem('mya_site_unlocked') === '1') { document.getElementById('siteLockOverlay').remove(); return; } } catch (e) {}
  function tryUnlock() {
    if (document.getElementById('siteLockUser').value === SITE_USERNAME && document.getElementById('siteLockInput').value === SITE_PASSWORD) {
      try { sessionStorage.setItem('mya_site_unlocked', '1'); } catch (e) {}
      document.getElementById('siteLockOverlay').remove();
    } else { document.getElementById('siteLockError').style.display = 'block'; }
  }
  document.getElementById('siteLockBtn').addEventListener('click', tryUnlock);
  document.getElementById('siteLockInput').addEventListener('keydown', function (e) { if (e.key === 'Enter') tryUnlock(); });
  document.getElementById('siteLockUser').addEventListener('keydown', function (e) { if (e.key === 'Enter') document.getElementById('siteLockInput').focus(); });
})();
</script>"""


# ─── Utilitaires ────────────────────────────────────────────────────────────
def euros(n):
    return f"{n} €"


def img(photo, w, absolute=False):
    """Photo de l'institut ("@nom", dans assets/photos/) ou photo Unsplash (identifiant)."""
    if photo.startswith("@"):
        path = f"assets/photos/{photo[1:]}{'-800' if w <= 800 else ''}.webp"
        return f"{SITE}/{path}" if absolute else f"{R}{path}"
    return U.format(photo, w)


def minutes(duree):
    if "×" in duree:
        n, d = duree.split("×")
        return int(n.strip()) * minutes(d.strip())
    h = re.search(r"(\d+)\s*h(?:\s*(\d+))?", duree)
    if h:
        return int(h.group(1)) * 60 + int(h.group(2) or 0)
    return int(re.search(r"(\d+)", duree).group(1))


def date_fr(iso):
    y, m, d = iso.split("-")
    return f"{int(d)} {MOIS[int(m) - 1]} {y}"


def plage_durees(s):
    d = []
    for f in s["formules"]:
        if "×" not in f["duree"] and f["duree"] not in d:
            d.append(f["duree"])
    return d[0] if len(d) == 1 else f"{d[0]} – {d[-1]}"


def formule_id(s, i):
    return f"{s['slug']}-{i + 1}"


def provider():
    return {"@type": "BeautySalon", "@id": SITE + "/#institut", "name": "L'Atelier Mya", "url": SITE + "/",
            "telephone": "+33638467414",
            "address": {"@type": "PostalAddress", "streetAddress": "24 Av. Charlie Chaplin", "postalCode": "91700",
                        "addressLocality": "Sainte-Geneviève-des-Bois", "addressRegion": "Île-de-France", "addressCountry": "FR"}}


# ─── Gabarit commun ─────────────────────────────────────────────────────────
def icons(prefix):
    """Favicons et manifeste (fichiers générés dans assets/icons/)."""
    return (f'<link rel="icon" href="{prefix}favicon.ico" sizes="32x32">\n'
            f'<link rel="icon" type="image/svg+xml" href="{prefix}assets/icons/favicon.svg">\n'
            f'<link rel="apple-touch-icon" href="{prefix}assets/icons/apple-touch-icon.png">\n'
            f'<link rel="manifest" href="{prefix}site.webmanifest">')


def head(title, meta, canonical, og_img, jsonld, og_type="website", og_alt="L’Atelier Mya, institut de beauté à Sainte-Geneviève-des-Bois (91)"):
    ld = "\n".join(f'<script type="application/ld+json">\n{json.dumps(j, ensure_ascii=False, indent=1)}\n</script>' for j in jsonld)
    return f"""<!DOCTYPE html>
<html lang="fr" class="no-js">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{title}</title>
<meta name="description" content="{meta}">
<meta name="robots" content="index, follow, max-image-preview:large">
<link rel="canonical" href="{canonical}">
<link rel="alternate" hreflang="fr-FR" href="{canonical}">
<link rel="alternate" hreflang="x-default" href="{canonical}">
{icons(R)}
<meta property="og:type" content="{og_type}">
<meta property="og:site_name" content="L'Atelier Mya">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{meta}">
<meta property="og:image" content="{og_img}">
<meta property="og:image:alt" content="{og_alt}">
<meta property="og:url" content="{canonical}">
<meta property="og:locale" content="fr_FR">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{title}">
<meta name="twitter:description" content="{meta}">
<meta name="theme-color" content="#FAF6F1">
{fonts(R)}
<link rel="stylesheet" href="{R}assets/site.css">
<link rel="stylesheet" href="{R}assets/composants.css">
{typo_inline()}
{ld}
</head>
<body>
{LOCK}
"""


ACCROCHES = {"head-spa": "Rituel du cuir chevelu", "kobido": "Massage facial japonais",
             "drainage-lymphatique": "Méthode brésilienne", "drainage-lymphatique-visage": "Visage dégonflé",
             "drainage-jambes-legeres": "Jambes lourdes", "maderotherapie": "Silhouette & cellulite",
             "masque-led": "Éclat du teint"}


def nav(active):
    """Barre de navigation unique, identique sur toutes les pages (accueil compris)."""
    def cur(k):
        return ' aria-current="page"' if k == active else ""
    soins_actif = active == "soins" or active in BY_SLUG
    items = "\n".join(
        f'''          <a class="snav-soin" href="{R}soins/{s['slug']}.html"{cur(s['slug'])}>
            <img src="{R}assets/photos/{s['img'][0][1:]}-800.webp" alt="{s['nom_court']} à L’Atelier Mya" width="52" height="52" loading="lazy">
            <span><b>{s['nom_court']}</b><small>{ACCROCHES[s['slug']]} · dès {min(f['prix'] for f in s['formules'])} €</small></span>
          </a>''' for s in SOINS)
    chevron = '<svg viewBox="0 0 12 12" aria-hidden="true"><path d="M2 4.5 6 8.5 10 4.5" fill="none" stroke="currentColor" stroke-width="1.5"/></svg>'
    return f"""
<header class="snav" id="siteNav">
  <a class="snav-logo" href="{R}index.html" aria-label="L'Atelier Mya, accueil">L'Atelier <em>Mya</em></a>
  <nav aria-label="Navigation principale">
    <ul class="snav-links" id="snavLinks">
      <li class="snav-has-menu">
        <button type="button" class="snav-trigger{' is-active' if soins_actif else ''}" aria-expanded="false" aria-controls="snavSoins">Soins {chevron}</button>
        <div class="snav-menu" id="snavSoins">
          <div class="snav-menu-inner">
            <div class="snav-menu-grid">
{items}
            </div>
            <div class="snav-menu-foot">
              <a href="{R}soins/index.html"{cur('soins')}>Tous les soins &amp; tarifs →</a>
              <a href="{R}soins/quel-soin-choisir.html"{cur('quiz')}>Quel soin pour moi ?</a>
            </div>
          </div>
        </div>
      </li>
      <li><a href="{R}soins/index.html#tarifs">Tarifs</a></li>
      <li><a href="{R}index.html#myriam">L’institut</a></li>
      <li><a href="{R}journal/index.html"{cur('journal')}>Journal</a></li>
      <li><a href="{R}carte-cadeau.html"{cur('carte-cadeau')}>Carte cadeau</a></li>
    </ul>
  </nav>
  <div class="snav-right">
    <a class="snav-cta" href="{PLANITY}" {EXT}>Réserver</a>
    <button class="snav-burger" type="button" aria-label="Ouvrir le menu" aria-expanded="false" aria-controls="snavLinks"><span></span><span></span><span></span></button>
  </div>
</header>
"""


def zones_footer():
    return " · ".join(f'<a href="{R}institut-beaute/{v["slug"]}.html">{v["nom"]}</a>' for v in sorted(VILLES, key=lambda v: v["nom"]))


def footer():
    soins = "\n".join(f'          <li><a href="{R}soins/{s["slug"]}.html">{s["nom_court"]}</a></li>' for s in SOINS)
    return f"""
<footer>
  <div class="wrap">
    <div class="footer-top">
      <div>
        <div class="footer-logo">L'Atelier <em>Mya</em></div>
        <p><a href="{R}index.html" style="color:inherit">Institut de beauté en Essonne (91)</a>, réservé aux femmes, à Sainte-Geneviève-des-Bois : Head Spa, Kobido, drainage lymphatique et madérothérapie.</p>
        <p>24 Av. Charlie Chaplin<br>91700 Sainte-Geneviève-des-Bois<br><a href="tel:+33638467414" style="color:inherit">06&nbsp;38&nbsp;46&nbsp;74&nbsp;14</a></p>
        <p class="open-now" data-open-now></p>
      </div>
      <div>
        <h2 class="footer-title">Soins</h2>
        <ul>
{soins}
        </ul>
      </div>
      <div>
        <h2 class="footer-title">L'Institut</h2>
        <ul>
          <li><a href="{R}index.html">Accueil</a></li>
          <li><a href="{R}soins/index.html">Soins &amp; tarifs</a></li>
          <li><a href="{R}soins/quel-soin-choisir.html">Quel soin pour moi ?</a></li>
          <li><a href="{R}journal/index.html">Le journal</a></li>
          <li><a href="{R}institut-beaute/index.html">Près de chez vous</a></li>
          <li><a href="{R}carte-cadeau.html">Offrir une carte cadeau</a></li>
          <li><a href="{PLANITY}" {EXT}>Prendre rendez-vous</a></li>
        </ul>
      </div>
      <div>
        <h2 class="footer-title">Horaires</h2>
        <ul class="hours">
          <li>Lun, mar, jeu, ven : 9h – 20h</li>
          <li>Mercredi : 10h – 20h</li>
          <li>Samedi : 10h – 19h</li>
          <li>Dimanche : fermé</li>
        </ul>
      </div>
    </div>
    <p class="footer-zones">Institut de beauté près de chez vous : {zones_footer()}</p>
    <div class="footer-bottom">
      <span>© {YEAR} L'Atelier Mya · Sainte-Geneviève-des-Bois (91)</span>
      <span><a href="{R}mentions-legales.html">Mentions légales</a> · <a href="{R}politique-confidentialite.html">Confidentialité</a> · <a href="#" data-cookie-settings>Cookies</a> · <a href="https://www.instagram.com/lateliermyaparis" {EXT}>Instagram</a> · <a href="https://www.tiktok.com/@lateliermyaparis" {EXT}>TikTok</a></span>
    </div>
  </div>
</footer>
"""


def local_block(nom, offrir_href=None, titre_local=None):
    offrir_href = offrir_href or f"{R}carte-cadeau.html"
    return f"""
<section class="sec sec-dark" id="infos">
  <div class="wrap local">
    <div class="reveal">
      <div class="eyebrow eyebrow-light">Votre institut en Essonne</div>
      <h2>{titre_local or ('Votre ' + nom + ' <em>en Essonne (91)</em>')}</h2>
      <p>L’Atelier Mya, institut de beauté et de bien-être en Essonne, vous accueille dans un cocon chaleureux à Sainte-Geneviève-des-Bois (91), à quelques minutes de Saint-Michel-sur-Orge, Morsang-sur-Orge, Villemoisson-sur-Orge, Fleury-Mérogis et Brétigny-sur-Orge. Un institut réservé aux femmes, où chaque soin est réalisé par Myriam, sur rendez-vous.</p>
      <div class="btns" style="margin-top:1.8rem">
        <a class="btn btn-primary" href="{PLANITY}" {EXT}>Réserver en ligne ↗</a>
        <a class="btn btn-ghost" href="{offrir_href}">Offrir ce soin</a>
      </div>
    </div>
    <dl class="local-card reveal">
      <dt>Adresse</dt><dd>24 Av. Charlie Chaplin, 91700 Sainte-Geneviève-des-Bois</dd>
      <dt>Horaires</dt><dd>Lun, mar, jeu, ven 9h–20h · Mer 10h–20h · Sam 10h–19h<br><span class="open-now" data-open-now></span></dd>
      <dt>Téléphone</dt><dd><a href="tel:+33638467414">06&nbsp;38&nbsp;46&nbsp;74&nbsp;14</a></dd>
      <dt>Avis clientes</dt><dd>{(etoiles() + ' ') if AG.NOTE else ''}<a href="{AG.FICHE}" {EXT}>{resume_avis()}</a></dd>
    </dl>
  </div>
</section>
"""


def myriam_mini():
    photo = (f'<img src="{R}{MYRIAM["photo"]}" alt="Myriam, praticienne de L’Atelier Mya" width="96" height="96" loading="lazy">'
             if MYRIAM["photo"] else '<span class="monogram" aria-hidden="true">M</span>')
    return f"""
    <aside class="praticienne reveal">
      {photo}
      <div>
        <div class="eyebrow">Votre praticienne</div>
        <p><strong>Myriam</strong> vous accueille seule, sur rendez-vous, et réalise elle-même chacun des soins de l’institut. Avant chaque séance, elle prend le temps d’échanger avec vous pour adapter le soin à vos besoins.</p>
        <a href="{R}#myriam" class="link">Découvrir L’Atelier Mya →</a>
      </div>
    </aside>"""


def avis_section(slug):
    """Avis Google liés au soin (sinon avis généraux), 3 maximum."""
    items = [x for x in AG.AVIS if x.get("soin") == slug] or [x for x in AG.AVIS if not x.get("soin")]
    items = items[:3]
    if not items:
        return ""
    cards = "\n".join(f"""      <figure class="avis reveal">
        <div class="avis-stars" role="img" aria-label="{x.get('note', 5)} étoiles sur 5">{etoiles(x.get('note', 5))}</div>
        <blockquote>« {H.escape(x['texte'])} »</blockquote>
        <figcaption>{H.escape(x['auteur'])} · Avis Google · {H.escape(x['date'])}</figcaption>
      </figure>""" for x in items)
    note = (f"Note Google de l’institut : <strong>{note_fr()} / 5</strong> sur {AG.NOMBRE} avis. " if AG.NOTE and AG.NOMBRE else "")
    return f"""
<section class="sec" id="avis">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Elles l’ont testé</div>
      <h2>Ce qu’en disent <em>nos clientes</em></h2>
      <p>{note}<a href="{AG.FICHE}" {EXT} class="link">Lire tous les avis Google ↗</a></p>
    </div>
    <div class="avis-grid m-carousel">
{cards}
    </div>
  </div>
</section>
"""


def avant_apres_section(slug):
    items = AVANT_APRES.get(slug)
    if not items:
        return ""
    sliders = "\n".join(f"""      <figure class="ba reveal" data-ba>
        <div class="ba-frame">
          <img src="{R}{apres}" alt="Après — {H.escape(leg)}" loading="lazy">
          <div class="ba-before"><img src="{R}{avant}" alt="Avant — {H.escape(leg)}" loading="lazy"></div>
          <input class="ba-range" type="range" min="0" max="100" value="50" aria-label="Comparer avant et après">
          <span class="ba-tag ba-tag-l">Avant</span><span class="ba-tag ba-tag-r">Après</span>
        </div>
        <figcaption>{H.escape(leg)}</figcaption>
      </figure>""" for avant, apres, leg in items)
    return f"""
<section class="sec sec-alt" id="avant-apres">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Résultats</div>
      <h2>Avant <em>&amp; après</em></h2>
      <p>Photos de clientes de l’institut, publiées avec leur accord. Les résultats varient d’une personne à l’autre.</p>
    </div>
    <div class="ba-grid">
{sliders}
    </div>
  </div>
</section>
"""


def scripts(extra=""):
    extra = extra.replace('"></script>', '" defer></script>')  # tout en « defer » : rien ne bloque l'affichage
    return (f'<script src="{R}assets/config.js" defer></script>\n{extra}'
            f'<script src="{R}assets/site.js" defer></script>\n</body>\n</html>\n')


# ─── Pages soins ────────────────────────────────────────────────────────────
def formule_html(s, f, i):
    tag = f'<span class="formule-tag">{f["tag"]}</span>' if f.get("tag") else ""
    items = "".join(f"<li>{x}</li>" for x in f.get("items", []))
    note = f'<p class="note">{f["note"]}</p>' if f.get("note") else ""
    fid = formule_id(s, i)
    if f.get("lien"):
        ctas = f'<a class="formule-cta" href="{R}soins/{f["lien"]}.html">Voir le soin →</a>'
    else:
        offrir = "" if fid in NON_OFFRABLES else f'<a class="formule-cta formule-cta-alt" href="{R}carte-cadeau.html?f={fid}">Offrir</a>'
        ctas = f'<a class="formule-cta" href="{PLANITY}" {EXT}>Réserver →</a>{offrir}'
    return f"""      <article class="formule{' star' if f.get('star') else ''} reveal" id="formule-{i+1}">
        {tag}
        <div class="formule-top">
          <h3>{f['nom']}</h3>
          <div class="formule-price"><b>{euros(f['prix'])}</b><span>{f['duree']}</span></div>
        </div>
        <p>{f['desc']}</p>
        <ul>{items}</ul>
        {note}
        <div class="formule-ctas">{ctas}</div>
      </article>"""


def related_cards(slugs, level="h3"):
    out = []
    for sl in slugs:
        r = BY_SLUG[sl]
        mini = min(f["prix"] for f in r["formules"])
        out.append(f"""      <a class="rel-card reveal" href="{R}soins/{sl}.html">
        <img src="{img(r['img'][0], 600)}" alt="{r['img'][1]}" loading="lazy" width="600" height="750">
        <div class="rel-card-body">
          <{level}>{r['nom_court']}</{level}>
          <p>{r['carte']}</p>
          <span class="more">Dès {euros(mini)} · Découvrir →</span>
        </div>
      </a>""")
    return "\n".join(out)


def articles_lies(slug):
    arts = [a for a in ARTICLES if a["soin"] == slug]
    if not arts:
        return ""
    lis = "".join(f'<li><a href="{R}journal/{a["slug"]}.html">{a["titre"]}</a></li>' for a in arts)
    return f'<div class="panel reveal" style="margin-top:1.4rem"><h3>À lire dans le journal</h3><ul class="links-list">{lis}</ul></div>'


def page_soin(s):
    url = f"{SITE}/soins/{s['slug']}.html"
    mini = min(f["prix"] for f in s["formules"])
    jsonld = [
        {"@context": "https://schema.org", "@type": "Service", "name": s["nom"], "serviceType": s["nom_court"],
         "url": url, "description": s["meta"], "image": img(s["img"][0], 1200, True),
         "provider": provider(), "areaServed": [{"@type": "City", "name": "Sainte-Geneviève-des-Bois"}, {"@type": "AdministrativeArea", "name": "Essonne"}],
         "hasOfferCatalog": {"@type": "OfferCatalog", "name": s["nom"],
                             "itemListElement": [{"@type": "Offer", "name": f["nom"], "price": str(f["prix"]), "priceCurrency": "EUR",
                                                  "url": PLANITY, "itemOffered": {"@type": "Service", "name": f["nom"]}} for f in s["formules"]]}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Soins & tarifs", "item": SITE + "/soins/"},
            {"@type": "ListItem", "position": 3, "name": s["nom_court"], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in s["faq"]]},
    ]
    formules = "\n".join(formule_html(s, f, i) for i, f in enumerate(s["formules"]))
    histoire = "\n".join(f"      <p>{p}</p>" for p in s["histoire"])
    reperes = "".join(f"<li><b>{a}</b>{b}</li>" for a, b in s["reperes"])
    bienfaits = "\n".join(f"""      <div class="benefit reveal"><div class="benefit-ico">{i+1}</div><h3>{t}</h3><p>{d}</p></div>""" for i, (t, d) in enumerate(s["bienfaits"]))
    deroule = "\n".join(f"""      <div class="step reveal"><h3>{t}</h3><p>{d}</p></div>""" for t, d in s["deroule"])
    pour_qui = "".join(f"<li>{x}</li>" for x in s["pour_qui"])
    conseils = "".join(f"<li>{x}</li>" for x in s["conseils"])
    contre = "".join(f"<li>{x}</li>" for x in s["contre"] + CONTRE_COMMUNES)
    faq = "\n".join(f"""    <details class="reveal"><summary>{q}</summary><p>{a}</p></details>""" for q, a in s["faq"])
    offrir_href = f"{R}carte-cadeau.html?soin={s['slug']}"

    html = head(s["title"], s["meta"], url, img(s["img"][0], 1200, True), jsonld, og_alt=s["img"][1])
    html += nav(s["slug"])
    html += f"""
<main>
<section class="svc-hero">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{R}soins/index.html">Soins &amp; tarifs</a><span aria-hidden="true">/</span><span>{s['nom_court']}</span></nav>
      <div class="eyebrow">{s['eyebrow']}</div>
      <h1>{s['h1']}<small>{s['h1_small']}</small></h1>
      <p class="lead">{s['lead']}</p>
      <div class="facts">
        <div class="fact"><b>Dès {euros(mini)}</b><span>Tarif</span></div>
        <div class="fact"><b>{plage_durees(s)}</b><span>Durée</span></div>
        {f'<div class="fact"><b>{note_fr()} ★</b><span>{AG.NOMBRE} avis Google</span></div>' if AG.NOTE and AG.NOMBRE else '<div class="fact"><b>Sur RDV</b><span>Réservée aux femmes</span></div>'}
      </div>
      <div class="btns">
        <a class="btn btn-primary" href="{PLANITY}" {EXT}>Réserver ce soin ↗</a>
        <a class="btn btn-ghost" href="{offrir_href}">Offrir ce soin</a>
      </div>
    </div>
    <div class="svc-visual">
      <img src="{img(s['img'][0], 900)}" alt="{s['img'][1]}" width="900" height="1125" fetchpriority="high" sizes="(max-width:800px) 92vw, 480px">
      {f'<div class="svc-badge"><b>{note_fr()}</b><div><span class="stars">{etoiles()}</span><br>{AG.NOMBRE} avis Google</div></div>' if AG.NOTE and AG.NOMBRE else ''}
    </div>
  </div>
</section>

<section class="sec" id="formules">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Formules &amp; tarifs</div>
      <h2>Choisissez <em>votre formule</em></h2>
      <p>Réservation en ligne 24h/24, paiement sur place. Chaque formule peut aussi être offerte en carte cadeau.</p>
    </div>
    <div class="formules n{len(s['formules'])}">
{formules}
    </div>
{myriam_mini()}
  </div>
</section>
{avis_section(s['slug'])}{avant_apres_section(s['slug'])}
<section class="sec sec-alt" id="histoire">
  <div class="wrap split">
    <div class="split-aside reveal">
      <div class="eyebrow">Histoire du soin</div>
      <h2>{s['histoire_titre']}</h2>
      <p class="quote">« {s['citation']} »</p>
    </div>
    <div class="prose reveal">
{histoire}
      <ul class="timeline">{reperes}</ul>
    </div>
  </div>
</section>

<section class="sec" id="bienfaits">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Les bienfaits</div>
      <h2>Ce que {LIBELLES[s['slug']][0]} <em>vous apporte</em></h2>
    </div>
    <div class="benefits m-carousel" style="--n:{len(s['bienfaits'])}">
{bienfaits}
    </div>
  </div>
</section>

<section class="sec sec-dark" id="deroule">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow eyebrow-light">Votre séance</div>
      <h2>Comment se déroule <em>le soin</em></h2>
    </div>
    <div class="steps" style="--n:{len(s['deroule'])}">
{deroule}
    </div>
  </div>
</section>

<section class="sec" id="pour-qui">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Bon à savoir</div>
      <h2>Pour qui, et <em>comment s’y préparer</em></h2>
    </div>
    <div class="cols2">
      <div class="panel reveal"><h3>Ce soin est fait pour vous si…</h3><ul>{pour_qui}</ul></div>
      <div class="panel reveal"><h3>Nos conseils</h3><ul>{conseils}</ul></div>
    </div>
    <div class="panel warn reveal" id="contre-indications" style="margin-top:1.4rem">
      <h3>Contre-indications</h3>
      <p>Merci de lire ces informations avant de réserver. En cas de doute, un avis médical est recommandé ; vous pouvez aussi appeler l’institut au <a href="tel:+33638467414">06&nbsp;38&nbsp;46&nbsp;74&nbsp;14</a>.</p>
      <ul class="cols-list">{contre}</ul>
    </div>
    {articles_lies(s['slug'])}
  </div>
</section>

<section class="sec sec-alt" id="faq">
  <div class="wrap">
    <div class="sec-head center reveal">
      <div class="eyebrow">Questions fréquentes</div>
      <h2>Vos questions sur <em>{LIBELLES[s['slug']][0]}</em></h2>
    </div>
    <div class="faq">
{faq}
    </div>
  </div>
</section>

<section class="sec" id="autres-soins">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">À découvrir aussi</div>
      <h2>Soins <em>complémentaires</em></h2>
      <p><a href="{R}soins/index.html" class="link">Voir tous les soins et tarifs →</a> · <a href="{R}soins/quel-soin-choisir.html" class="link">Quel soin est fait pour moi ?</a></p>
    </div>
    <div class="related m-carousel m-carousel-sm">
{related_cards(s['lies'])}
    </div>
  </div>
</section>
{local_block(LIBELLES[s['slug']][1], offrir_href)}
</main>
{footer()}
<div class="mobile-book" role="complementary" aria-label="Réservation rapide"><span>{s['nom_court']}<br><b>dès {euros(mini)}</b></span><a href="{PLANITY}" {EXT}>Réserver</a></div>
"""
    html += scripts()
    return html


# ─── Page soins & tarifs (+ quiz) ───────────────────────────────────────────
def quiz_section():
    return """
<section class="sec" id="quiz">
  <div class="wrap">
    <div class="quiz reveal" data-quiz>
      <noscript><p>Activez JavaScript pour utiliser le quiz, ou appelez l’institut au 06 38 46 74 14 pour être conseillée.</p></noscript>
    </div>
  </div>
</section>
"""


def page_hub():
    url = SITE + "/soins/"
    title = "Soins & tarifs – Institut de beauté Essonne (91) | L’Atelier Mya"
    meta = "Soins et tarifs de L’Atelier Mya, institut de beauté à Sainte-Geneviève-des-Bois (91) : Head Spa dès 70 €, Kobido dès 50 €, drainage, madérothérapie, LED."
    groups = []
    for s in SOINS:
        rows = "\n".join(f"""        <div class="price-row"><div class="price-row-name">{f['nom']}<small>{f['desc']}</small></div><div class="price-row-dur">{f['duree']}</div><div class="price-row-price">{euros(f['prix'])}</div></div>"""
                         for f in s["formules"] if not f.get("lien"))
        groups.append(f"""      <div class="price-group reveal" id="{s['slug']}">
        <div class="price-group-head"><h2 class="serif price-group-title">{s['nom']}</h2><a href="{s['slug']}.html">Le soin en détail →</a></div>
{rows}
      </div>""")
    jsonld = [
        {"@context": "https://schema.org", "@type": "ItemList", "name": "Soins de L'Atelier Mya",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": s["nom"], "url": f"{SITE}/soins/{s['slug']}.html"} for i, s in enumerate(SOINS)]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Soins & tarifs", "item": url}]},
    ]
    html = head(title, meta, url, img(SOINS[0]["img"][0], 1200, True), jsonld)
    html += nav("soins")
    html += f"""
<main>
<section class="svc-hero svc-hero-simple">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><span>Soins &amp; tarifs</span></nav>
      <div class="eyebrow">La carte des soins</div>
      <h1>Soins &amp; tarifs <em>de votre institut de beauté</em><small>L’Atelier Mya, à Sainte-Geneviève-des-Bois en Essonne (91)</small></h1>
      <p class="lead">Head Spa, Kobido, drainage lymphatique brésilien, madérothérapie et luminothérapie : retrouvez chaque soin en détail, son histoire, ses bienfaits et toutes ses formules. Réservation en ligne 24h/24, paiement sur place.</p>
      <div class="btns" style="margin-top:2rem">
        <a class="btn btn-primary" href="quel-soin-choisir.html">Quel soin pour moi ?</a>
        <a class="btn btn-ghost" href="#tarifs">Voir les tarifs</a>
      </div>
    </div>
  </div>
</section>

<section class="sec" style="padding-top:2rem">
  <div class="wrap">
    <span class="m-hint">Faites défiler →</span>
    <div class="related n4 m-carousel m-carousel-sm">
{related_cards([s['slug'] for s in SOINS], level='h2')}
    </div>
  </div>
</section>
<section class="sec sec-alt" id="tarifs">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Tarifs</div>
      <h2>Toutes les <em>formules</em></h2>
      <p>Tarifs en vigueur, identiques à ceux de la réservation en ligne. Chaque soin peut être <a href="{R}carte-cadeau.html" class="link">offert en carte cadeau</a>, valable 6 mois (12 mois pour les cures).</p>
    </div>
{chr(10).join(groups)}
  </div>
</section>
{local_block('soin', titre_local='Votre institut de beauté <em>en Essonne (91)</em>')}
</main>
{footer()}
"""
    html += scripts(f'<script src="{R}assets/catalogue.js"></script>\n')
    return html


# ─── Page « Quel soin choisir ? » (quiz) ───────────────────────────────────
GUIDE_ENVIES = [
    ("Me détendre profondément", "Le stress s’accumule, vous dormez mal, vous avez besoin de déconnecter.",
     [("head-spa", "le rituel japonais du cuir chevelu, la détente absolue"), ("kobido", "un massage du visage enveloppant et très relaxant")]),
    ("Un visage plus frais et lumineux", "Teint terne, traits tirés, envie d’un effet bonne mine naturel.",
     [("kobido", "le lifting naturel japonais, pour des traits plus toniques"), ("drainage-lymphatique-visage", "dégonfle et désengorge le visage"),
      ("masque-led", "la luminothérapie, en complément pour l’éclat")]),
    ("Affiner ma silhouette", "Cellulite, rétention d’eau, sensation de lourdeur sur le corps.",
     [("maderotherapie", "le massage aux outils en bois, qui travaille la cellulite"), ("drainage-lymphatique", "la méthode brésilienne, qui dégonfle et redessine")]),
    ("Soulager mes jambes", "Jambes lourdes, gonflées en fin de journée, chevilles qui marquent.",
     [("drainage-jambes-legeres", "un drainage ciblé sur les jambes, effet légèreté immédiat"), ("drainage-lymphatique", "pour un travail complet du corps")]),
]
FAQ_QUIZ = [
    ("Comment fonctionne le quiz ?", "Quatre questions suffisent : votre envie du moment, une séance ou un programme, le temps dont vous disposez et votre budget. Le quiz vous propose ensuite les soins de L’Atelier Mya les plus adaptés, avec leur durée et leur prix, et un lien pour réserver directement."),
    ("Je suis enceinte, quel soin choisir ?", "Le Head Spa est possible à partir du 2ᵉ trimestre (au 1er sur avis médical). La luminothérapie (masque LED) est en revanche interdite pendant toute la grossesse. En cas de doute, appelez l’institut avant de réserver."),
    ("C’est ma première fois en institut, par quoi commencer ?", "Le Head Spa ou le Kobido sont parfaits pour découvrir : ce sont des soins doux, très relaxants, sans aucune préparation. Myriam prend le temps de vous expliquer chaque étape."),
    ("Et si j’hésite encore ?", "Appelez l’institut au 06 38 46 74 14 : Myriam vous conseillera selon vos envies et votre peau. Vous pouvez aussi offrir le choix avec une carte cadeau."),
]


def page_quiz():
    url = SITE + "/soins/quel-soin-choisir.html"
    title = "Quel soin choisir ? Le quiz beauté | L’Atelier Mya, Essonne (91)"
    meta = "Head Spa, Kobido, drainage, madérothérapie ou LED ? Répondez à 4 questions et découvrez le soin fait pour vous à L’Atelier Mya, Sainte-Geneviève-des-Bois (91)."
    noms = {s["slug"]: s["nom_court"] for s in SOINS}
    envies = "\n".join(f"""      <div class="benefit reveal"><div class="benefit-ico">{i + 1}</div><h3>{t}</h3><p>{d}</p>
        <ul class="guide-soins">{"".join(f'<li><a href="{slug}.html" class="link">{noms[slug]}</a> : {why}</li>' for slug, why in soins)}</ul></div>"""
                       for i, (t, d, soins) in enumerate(GUIDE_ENVIES))
    faq = "\n".join(f"""    <details class="reveal"><summary>{q}</summary><p>{a}</p></details>""" for q, a in FAQ_QUIZ)
    jsonld = [
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Soins & tarifs", "item": SITE + "/soins/"},
            {"@type": "ListItem", "position": 3, "name": "Quel soin choisir ?", "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in FAQ_QUIZ]},
    ]
    html = head(title, meta, url, img(SOINS[0]["img"][0], 1200, True), jsonld)
    html += nav("quiz")
    html += f"""
<main>
<section class="svc-hero svc-hero-simple">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><a href="index.html">Soins</a><span aria-hidden="true">/</span><span>Quel soin choisir ?</span></nav>
      <div class="eyebrow">Le quiz beauté</div>
      <h1>Quel soin <em>choisir ?</em><small>4 questions pour trouver le soin fait pour vous à L’Atelier Mya, en Essonne (91)</small></h1>
      <p class="lead">Head Spa, Kobido, drainage lymphatique, madérothérapie ou masque LED : chaque soin répond à une envie différente. Répondez au quiz, on vous dit lequel vous ira le mieux, avec sa durée et son prix.</p>
    </div>
  </div>
</section>
{quiz_section()}
<section class="sec sec-alt" id="guide">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">Le guide</div>
      <h2>Le bon soin <em>selon votre envie</em></h2>
      <p>Pas envie de faire le quiz ? Voici les soins que Myriam conseille le plus souvent, selon ce que vous recherchez.</p>
    </div>
    <div class="benefits guide-envies" style="--n:{len(GUIDE_ENVIES)}">
{envies}
    </div>
  </div>
</section>
<section class="sec" id="questions">
  <div class="wrap">
    <div class="sec-head reveal"><div class="eyebrow">Questions fréquentes</div><h2>Vous hésitez <em>encore ?</em></h2></div>
    <div class="faq">
{faq}
    </div>
    <p style="margin-top:2rem"><a href="index.html" class="link">Voir tous les soins et tarifs →</a> · <a href="{R}carte-cadeau.html" class="link">Offrir une carte cadeau →</a></p>
  </div>
</section>
{local_block('soin', titre_local='Votre institut de beauté <em>en Essonne (91)</em>')}
</main>
{footer()}
"""
    html += scripts(f'<script src="{R}assets/catalogue.js"></script>\n')
    return html


# ─── Journal ────────────────────────────────────────────────────────────────
def bloc_html(b):
    kind, val = b
    if kind == "h2":
        return f"<h2>{val}</h2>"
    if kind == "p":
        return f"<p>{val}</p>"
    if kind == "ul":
        return "<ul>" + "".join(f"<li>{x}</li>" for x in val) + "</ul>"
    if kind == "note":
        return f'<p class="article-note">{val}</p>'
    raise ValueError(kind)


def page_article(a):
    url = f"{SITE}/journal/{a['slug']}.html"
    s = BY_SLUG[a["soin"]]
    mini = min(f["prix"] for f in s["formules"])
    jsonld = [
        {"@context": "https://schema.org", "@type": "Article", "headline": a["titre"], "description": a["meta"],
         "image": img(a["img"], 1200, True), "datePublished": a["date"], "dateModified": a["date"], "inLanguage": "fr-FR",
         "mainEntityOfPage": url, "about": {"@type": "Thing", "name": s["nom"]},
         "author": {"@type": "Person", "name": "Myriam", "jobTitle": "Praticienne en soins de bien-être", "worksFor": {"@id": SITE + "/#institut"}, "url": SITE + "/#myriam"},
         "publisher": {"@type": "Organization", "name": "L'Atelier Mya", "url": SITE + "/", "logo": {"@type": "ImageObject", "url": SITE + "/assets/icons/icon-512.png"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Journal", "item": SITE + "/journal/"},
            {"@type": "ListItem", "position": 3, "name": a["titre"], "item": url}]},
    ]
    corps = "\n      ".join(bloc_html(b) for b in a["blocs"])
    autres = sorted(sorted((x for x in ARTICLES if x["slug"] != a["slug"]), key=lambda x: x["date"], reverse=True), key=lambda x: x["soin"] != a["soin"])[:3]
    autres_html = "\n".join(f"""      <a class="article-card reveal" href="{x['slug']}.html">
        <img src="{img(x['img'], 600)}" alt="{x['titre']}" loading="lazy" width="600" height="380">
        <div><span class="article-meta">{date_fr(x['date'])} · {x['lecture']}</span><h3>{x['titre']}</h3></div>
      </a>""" for x in autres)
    html = head(a["title"], a["meta"], url, img(a["img"], 1200, True), jsonld, og_type="article", og_alt=a["titre"])
    html += nav("journal")
    html += f"""
<main>
<article>
  <header class="article-hero">
    <div class="wrap wrap-narrow">
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{R}journal/index.html">Journal</a><span aria-hidden="true">/</span><span>{s['nom_court']}</span></nav>
      <div class="eyebrow">{s['nom_court']} · {a['lecture']} de lecture</div>
      <h1>{a['titre']}</h1>
      <p class="lead">{a['chapo']}</p>
      <p class="article-meta">Par Myriam, L’Atelier Mya · <time datetime="{a['date']}">{date_fr(a['date'])}</time></p>
    </div>
    <div class="wrap"><img class="article-cover" src="{img(a['img'], 1400)}" alt="{a['titre']} — L’Atelier Mya, Sainte-Geneviève-des-Bois" width="1400" height="700" fetchpriority="high"{(' style="object-position:' + a['cadrage'] + '"') if a.get('cadrage') else ''}></div>
  </header>
  <div class="wrap wrap-narrow">
    <div class="article-body prose">
      {corps}
    </div>
    <aside class="article-cta">
      <div>
        <div class="eyebrow">À l’institut</div>
        <h2>{s['nom']}</h2>
        <p>{s['carte']} Dès {euros(mini)}, à Sainte-Geneviève-des-Bois.</p>
      </div>
      <div class="btns">
        <a class="btn btn-primary" href="{R}soins/{s['slug']}.html">Découvrir le soin</a>
        <a class="btn btn-ghost" href="{PLANITY}" {EXT}>Réserver ↗</a>
      </div>
    </aside>
  </div>
</article>
<section class="sec sec-alt">
  <div class="wrap">
    <div class="sec-head reveal"><div class="eyebrow">Le journal</div><h2>À lire <em>aussi</em></h2></div>
    <div class="article-grid">
{autres_html}
    </div>
  </div>
</section>
</main>
{footer()}
"""
    html += scripts()
    return html


def page_journal():
    url = SITE + "/journal/"
    title = "Conseils beauté & bien-être – Le journal de L’Atelier Mya"
    meta = "Les conseils de Myriam, praticienne à Sainte-Geneviève-des-Bois (91) : Head Spa et grossesse, drainage post-partum, madérothérapie, Kobido ou Gua Sha."
    cards = "\n".join(f"""      <a class="article-card reveal" href="{a['slug']}.html">
        <img src="{img(a['img'], 700)}" alt="{a['titre']}" loading="lazy" width="700" height="440">
        <div><span class="article-meta">{BY_SLUG[a['soin']]['nom_court']} · {date_fr(a['date'])} · {a['lecture']}</span><h2>{a['titre']}</h2><p>{a['chapo'][:150].rsplit(' ', 1)[0]}…</p></div>
      </a>""" for a in sorted(ARTICLES, key=lambda x: x["date"], reverse=True))
    jsonld = [{"@context": "https://schema.org", "@type": "Blog", "name": "Le journal de L'Atelier Mya", "url": url,
               "blogPost": [{"@type": "BlogPosting", "headline": a["titre"], "url": f"{SITE}/journal/{a['slug']}.html", "datePublished": a["date"]} for a in ARTICLES]}]
    html = head(title, meta, url, img(ARTICLES[0]["img"], 1200, True), jsonld)
    html += nav("journal")
    html += f"""
<main>
<section class="svc-hero svc-hero-simple">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><span>Journal</span></nav>
      <div class="eyebrow">Le journal</div>
      <h1>Conseils &amp; <em>réponses</em><small>Les questions qu’on me pose le plus souvent à l’institut</small></h1>
    </div>
  </div>
</section>
<section class="sec" style="padding-top:1rem">
  <div class="wrap">
    <div class="article-grid">
{cards}
    </div>
  </div>
</section>
{local_block('soin')}
</main>
{footer()}
"""
    html += scripts()
    return html


# ─── Pages « Institut de beauté près de … » ────────────────────────────────
ADRESSE = "24 Av. Charlie Chaplin, 91700 Sainte-Geneviève-des-Bois"


def distance_km(a, b):
    lat = math.radians((a[0] + b[0]) / 2)
    dx = (b[1] - a[1]) * 111.32 * math.cos(lat)
    dy = (b[0] - a[0]) * 110.57
    return math.hypot(dx, dy)


def km(v):
    return max(2, round(distance_km(v["geo"], INSTITUT_GEO)))


def direction(v):
    """Direction de l'institut vue depuis la ville."""
    lat = math.radians(v["geo"][0])
    dx = (INSTITUT_GEO[1] - v["geo"][1]) * math.cos(lat)
    dy = INSTITUT_GEO[0] - v["geo"][0]
    ang = (math.degrees(math.atan2(dx, dy)) + 360) % 360
    return ["au nord", "au nord-est", "à l’est", "au sud-est", "au sud", "au sud-ouest", "à l’ouest", "au nord-ouest"][int((ang + 22.5) // 45) % 8]


def itineraire(v):
    return ("https://www.google.com/maps/dir/?api=1&origin=" + urllib.parse.quote(f"{v['nom']} {v['cp']}")
            + "&destination=" + urllib.parse.quote("L'Atelier Mya, " + ADRESSE))


def voisines(v, n=4):
    return sorted((x for x in VILLES if x["slug"] != v["slug"]), key=lambda x: distance_km(x["geo"], v["geo"]))[:n]


def de(v):
    n = v["nom"]
    if n.startswith("Le "):
        return "du " + n[3:]
    if n[0] in "AEIOUÉÈÊ":
        return "d’" + n
    return "de " + n


def page_ville(v):
    url = f"{SITE}/institut-beaute/{v['slug']}.html"
    d, sens = km(v), direction(v)
    focus = BY_SLUG[v["focus"]]
    ordre = [v["focus"]] + [s["slug"] for s in SOINS if s["slug"] != v["focus"]]
    title = f"Institut de beauté près {de(v)} ({v['cp'][:2]})"
    if len(title) <= 44:
        title += " | L’Atelier Mya"
    autres = [x["nom_court"] for x in SOINS if x["slug"] in ("head-spa", "kobido", "drainage-lymphatique", "maderotherapie") and x["slug"] != v["focus"]]
    meta = f"Institut de beauté pour femmes à {d} km {de(v)}, à Sainte-Geneviève-des-Bois : {focus['nom_court']}, {', '.join(autres[:2])}… Réservation en ligne."
    if len(meta) > 158:
        meta = f"Institut de beauté à {d} km {de(v)} (Sainte-Geneviève-des-Bois) : {focus['nom_court']}, {', '.join(autres[:2])}… Réservez en ligne."
    acces = (f"L’institut se trouve à environ <strong>{d} km {sens} {de(v)}</strong>, au 24 avenue Charlie Chaplin, à Sainte-Geneviève-des-Bois : quelques minutes en voiture selon la circulation.")
    if v["rer"]:
        acces += f" Sans voiture, {v['nom']} et Sainte-Geneviève-des-Bois sont sur la même ligne du RER C."
    faq = [
        v["faq"],
        (f"Combien de temps pour venir {de(v)} à L’Atelier Mya ?",
         f"L’institut est à environ {d} km {de(v)}, soit quelques minutes en voiture selon la circulation."
         + (" La commune est aussi reliée à Sainte-Geneviève-des-Bois par le RER C." if v["rer"] else "")
         + " Le bouton « Itinéraire » de cette page calcule le trajet depuis chez vous."),
        (f"L’institut accueille-t-il les clientes {de(v)} sur rendez-vous ?",
         "Oui, uniquement sur rendez-vous, réservable en ligne 24h/24 sur Planity ou par téléphone au 06 38 46 74 14. L’institut est réservé aux femmes, ouvert du lundi au samedi (fermé le dimanche)."),
        (f"Peut-on offrir un soin à une habitante {de(v)} ?",
         "Oui : la carte cadeau se commande en ligne, réunit un ou plusieurs soins, et peut être envoyée directement par email à la personne, à la date de votre choix. Elle est valable 6 mois (12 mois avec une cure)."),
    ]
    jsonld = [
        {"@context": "https://schema.org", "@type": "WebPage", "name": title, "url": url, "description": meta,
         "about": {"@id": SITE + "/#institut"}, "inLanguage": "fr-FR",
         "spatialCoverage": {"@type": "City", "name": v["nom"], "address": {"@type": "PostalAddress", "postalCode": v["cp"], "addressLocality": v["nom"], "addressCountry": "FR"}}},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Près de chez vous", "item": SITE + "/institut-beaute/"},
            {"@type": "ListItem", "position": 3, "name": v["nom"], "item": url}]},
        {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in faq]},
    ]
    faq_html = "\n".join(f"""    <details class="reveal"><summary>{q}</summary><p>{a}</p></details>""" for q, a in faq)
    autour = " · ".join(f'<a class="link" href="{x["slug"]}.html">{x["nom"]}</a>' for x in voisines(v))
    html = head(title, meta, url, img(focus["img"][0], 1200, True), jsonld, og_alt=f"L’Atelier Mya, institut de beauté près {de(v)}")
    html += nav("secteur")
    html += f"""
<main>
<section class="svc-hero svc-hero-simple">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><a href="{R}institut-beaute/index.html">Près de chez vous</a><span aria-hidden="true">/</span><span>{v['nom']}</span></nav>
      <div class="eyebrow">{v['nom']} · {v['cp']}</div>
      <h1>Institut de beauté <em>près {de(v)}</em><small>À {d} km, à Sainte-Geneviève-des-Bois (91)</small></h1>
      <p class="lead">{v['intro']}</p>
      <div class="btns" style="margin-top:2rem">
        <a class="btn btn-primary" href="{PLANITY}" {EXT}>Réserver en ligne ↗</a>
        <a class="btn btn-ghost" href="{itineraire(v)}" {EXT}>Itinéraire depuis {v['nom']} ↗</a>
      </div>
    </div>
  </div>
</section>

<section class="sec" style="padding-top:2rem">
  <div class="wrap">
    <div class="sec-head reveal">
      <div class="eyebrow">À découvrir</div>
      <h2>{focus['nom_court']} <em>et tous les soins</em></h2>
      <p>{v['texte']}</p>
    </div>
    <span class="m-hint">Faites défiler →</span>
    <div class="related n4 m-carousel m-carousel-sm">
{related_cards(ordre)}
    </div>
    <p style="margin-top:1.6rem"><a class="link" href="{R}soins/index.html">Tous les soins et tarifs</a> · <a class="link" href="{R}soins/quel-soin-choisir.html">Quel soin pour moi ? (quiz)</a> · <a class="link" href="{R}carte-cadeau.html">Offrir une carte cadeau</a></p>
  </div>
</section>

<section class="sec sec-alt">
  <div class="wrap wrap-narrow">
    <div class="sec-head reveal">
      <div class="eyebrow">Accès</div>
      <h2>Venir depuis <em>{v['nom']}</em></h2>
    </div>
    <div class="prose reveal">
      <p>{acces}</p>
      <p>Les rendez-vous se prennent en ligne 24h/24 sur Planity ou au <a class="link" href="tel:+33638467414">06&nbsp;38&nbsp;46&nbsp;74&nbsp;14</a>. Paiement sur place par carte bancaire, espèces ou Wero.</p>
      <p>L’institut accueille aussi les clientes des communes voisines : {autour}.</p>
    </div>
  </div>
</section>

<section class="sec faq" id="faq">
  <div class="wrap wrap-narrow">
    <div class="sec-head reveal"><div class="eyebrow">Questions fréquentes</div><h2>Vous venez <em>{de(v)}</em></h2></div>
{faq_html}
  </div>
</section>
{local_block('soin', titre_local='Votre institut <em>à ' + str(d) + ' km ' + de(v) + '</em>')}
</main>
{footer()}
"""
    html += scripts()
    return html


def page_secteur():
    url = SITE + "/institut-beaute/"
    title = "Institut de beauté près de chez vous en Essonne (91)"
    meta = "Institut de beauté à Sainte-Geneviève-des-Bois, à quelques minutes de Saint-Michel, Morsang, Brétigny, Savigny, Viry-Châtillon et Fleury-Mérogis."
    villes = sorted(VILLES, key=km)
    cards = "\n".join(f"""      <a class="price-row reveal" href="{x['slug']}.html" style="text-decoration:none;color:inherit"><div class="price-row-name">{x['nom']}<small>{x['cp']} · institut à environ {km(x)} km {direction(x)}</small></div><div class="price-row-price">→</div></a>""" for x in villes)
    jsonld = [
        {"@context": "https://schema.org", "@type": "ItemList", "name": "Communes autour de L'Atelier Mya",
         "itemListElement": [{"@type": "ListItem", "position": i + 1, "name": x["nom"], "url": f"{SITE}/institut-beaute/{x['slug']}.html"} for i, x in enumerate(villes)]},
        {"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Près de chez vous", "item": url}]},
    ]
    html = head(title, meta, url, img("@enseigne-latelier-mya", 1200, True), jsonld)
    html += nav("secteur")
    html += f"""
<main>
<section class="svc-hero svc-hero-simple">
  <div class="wrap">
    <div>
      <nav class="crumbs" aria-label="Fil d'Ariane"><a href="{R}index.html">Accueil</a><span aria-hidden="true">/</span><span>Près de chez vous</span></nav>
      <div class="eyebrow">Essonne (91)</div>
      <h1>Un institut de beauté <em>près de chez vous</em><small>À Sainte-Geneviève-des-Bois, au cœur de la vallée de l’Orge</small></h1>
      <p class="lead">L’Atelier Mya reçoit les femmes de Sainte-Geneviève-des-Bois et de toutes les communes voisines pour un Head Spa, un Kobido, un drainage lymphatique, une séance de madérothérapie ou de masque LED. Choisissez votre ville pour voir l’accès et les soins.</p>
    </div>
  </div>
</section>
<section class="sec" style="padding-top:1rem">
  <div class="wrap wrap-narrow">
    <div class="price-group">
{cards}
    </div>
  </div>
</section>
{local_block('soin', titre_local='Votre institut de beauté <em>en Essonne (91)</em>')}
</main>
{footer()}
"""
    html += scripts()
    return html


# ─── Catalogue (quiz + cartes cadeaux + vérification serveur) ──────────────
def catalogue():
    formules = []
    for s in SOINS:
        for i, f in enumerate(s["formules"]):
            if f.get("lien"):
                continue  # doublon d'une formule présentée sur une autre page
            fid = formule_id(s, i)
            formules.append(dict(
                id=fid, soin=s["slug"], famille=s["nom_court"], nom=f["nom"], duree=f["duree"],
                minutes=minutes(f["duree"]), prix=f["prix"], cure="×" in f["duree"], seances=(int(f["duree"].split("×")[0].strip()) if "×" in f["duree"] else 1),
                offrable=fid not in NON_OFFRABLES, objectifs=OBJECTIFS.get(fid, []),
                desc=re.sub(r"<[^>]+>", "", f["desc"]), url=f"soins/{s['slug']}.html#formule-{i+1}",
                img=(f"assets/photos/{s['img'][0][1:]}-800.webp" if s["img"][0].startswith("@") else img(s["img"][0], 600))))
    familles = [dict(slug=s["slug"], nom=s["nom"], nom_court=s["nom_court"], url=f"soins/{s['slug']}.html") for s in SOINS]
    return dict(genere_le=TODAY, familles=familles, formules=formules)


def sitemap():
    """lastmod réel pour les articles (Google ignore un lastmod toujours égal à aujourd'hui), images principales déclarées."""
    def u(loc, prio, freq, mod=TODAY, imgs=()):
        im = "".join(f"\n    <image:image><image:loc>{i}</image:loc></image:image>" for i in imgs)
        return f"  <url>\n    <loc>{loc}</loc>\n    <lastmod>{mod}</lastmod>\n    <changefreq>{freq}</changefreq>\n    <priority>{prio}</priority>{im}\n  </url>"
    urls = [u(SITE + "/", "1.0", "weekly", imgs=[img("@massage-visage-mains", 1200, True), img("@cabine-soin-institut", 1200, True), img("@myriam-portrait", 1200, True)]),
            u(SITE + "/soins/", "0.9", "monthly"),
            u(SITE + "/soins/quel-soin-choisir.html", "0.7", "monthly")]
    urls += [u(f"{SITE}/soins/{s['slug']}.html", "0.8", "monthly", imgs=[img(s["img"][0], 1200, True)]) for s in SOINS]
    urls += [u(SITE + "/journal/", "0.6", "weekly", mod=max(a["date"] for a in ARTICLES))]
    urls += [u(f"{SITE}/journal/{a['slug']}.html", "0.6", "yearly", mod=a["date"], imgs=[img(a["img"], 1200, True)]) for a in ARTICLES]
    urls += [u(SITE + "/carte-cadeau.html", "0.7", "monthly")]
    urls += [u(SITE + "/institut-beaute/", "0.6", "monthly")]
    urls += [u(f"{SITE}/institut-beaute/{v['slug']}.html", "0.6", "monthly") for v in VILLES]
    return ('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" '
            'xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">\n' + "\n".join(urls) + "\n</urlset>\n")


def llms_txt():
    """Résumé lisible par les assistants IA (ChatGPT, Perplexity, Gemini…) : https://llmstxt.org"""
    out = ["# L'Atelier Mya", "",
           "> Institut de beauté et de bien-être réservé aux femmes à Sainte-Geneviève-des-Bois (Essonne, 91). "
           "Head Spa, Kobido, drainage lymphatique brésilien, madérothérapie et masque LED, réalisés par une seule praticienne, Myriam. "
           + (f"Note Google : {note_fr()}/5 sur {AG.NOMBRE} avis. " if AG.NOTE and AG.NOMBRE else "") + "Sur rendez-vous uniquement.", "",
           "- Adresse : 24 Av. Charlie Chaplin, 91700 Sainte-Geneviève-des-Bois",
           "- Téléphone : 06 38 46 74 14",
           "- Horaires : lundi, mardi, jeudi, vendredi 9h–20h ; mercredi 10h–20h ; samedi 10h–19h ; fermé le dimanche",
           f"- Réservation en ligne : {PLANITY}",
           "- Paiement sur place : carte bancaire, espèces, Wero",
           "- Communes proches : " + ", ".join(v["nom"] for v in sorted(VILLES, key=km)), "",
           "## Soins et tarifs", ""]
    for s in SOINS:
        fs = "; ".join(f"{f['nom']} ({f['duree']}, {f['prix']} €)" for f in s["formules"] if not f.get("lien"))
        out.append(f"- [{s['nom']}]({SITE}/soins/{s['slug']}.html) : {fs}")
    out += ["", "## Carte cadeau", "",
            f"- [Offrir une carte cadeau]({SITE}/carte-cadeau.html) : un ou plusieurs soins (jusqu'à 6) sur une même carte, envoyée par email avec QR code ; valable 6 mois, 12 mois avec une cure.",
            "", "## Conseils (journal)", ""]
    out += [f"- [{a['titre']}]({SITE}/journal/{a['slug']}.html)" for a in sorted(ARTICLES, key=lambda x: x["date"], reverse=True)]
    out += ["", "## Pages utiles", "",
            f"- [Tous les soins et tarifs]({SITE}/soins/)",
            f"- [Quel soin choisir ? (quiz)]({SITE}/soins/quel-soin-choisir.html)",
            f"- [Institut de beauté près de chez vous]({SITE}/institut-beaute/)", ""]
    return "\n".join(out)


def page_gabarit(name):
    """Pages racine écrites à la main (_outils/gabarits/) : on y injecte menu, pied de page, verrou."""
    global R
    old, R = R, ""
    try:
        with open(os.path.join(ROOT, "_outils", "gabarits", name), encoding="utf-8") as fh:
            s = fh.read()
        return (s.replace("<!--LOCK-->", LOCK).replace("<!--NAV-->", nav(name.replace(".html", "")))
                 .replace("<!--FOOTER-->", footer()).replace("<!--FONTS-->", fonts(""))
                 .replace('<link rel="stylesheet" href="assets/typo.css">', typo_inline())
                 .replace("<!--FAVICON-->", FAVICON).replace("<!--ICONS-->", icons(R)).replace("<!--SITE-->", SITE))
    finally:
        R = old


def injecter_nav_accueil():
    """Remplace la navigation de index.html par la navigation commune."""
    global R
    path = os.path.join(ROOT, "index.html")
    with open(path, encoding="utf-8") as fh:
        h = fh.read()
    old, R = R, ""
    try:
        bloc = "<!--NAV-START-->" + nav("accueil") + "<!--NAV-END-->"
    finally:
        R = old
    h = re.sub(r"<!--NAV-START-->.*?<!--NAV-END-->", lambda m: bloc, h, flags=re.S)
    h = re.sub(r"<!--FONTS-START-->.*?<!--FONTS-END-->", lambda m: "<!--FONTS-START-->" + fonts("") + "<!--FONTS-END-->", h, flags=re.S)
    h = re.sub(r"<!--TYPO-START-->.*?<!--TYPO-END-->", lambda m: "<!--TYPO-START-->" + typo_inline() + "<!--TYPO-END-->", h, flags=re.S)
    hero = (f'<a class="hero-rating" href="#avis"><span>{etoiles()}</span><b>{note_fr()}</b> · {AG.NOMBRE} avis Google</a>'
            if AG.NOTE and AG.NOMBRE else '<a class="hero-rating" href="#avis"><span>★★★★★</span>Les avis Google de nos clientes</a>')
    h = re.sub(r"<!--NOTE-HERO-START-->.*?<!--NOTE-HERO-END-->", lambda m: "<!--NOTE-HERO-START-->" + hero + "<!--NOTE-HERO-END-->", h, flags=re.S)
    mob = f"<b>★ {resume_avis(court=True)} Google</b>" if AG.NOTE and AG.NOMBRE else "<b>Sur rendez-vous</b>"
    h = re.sub(r"<!--NOTE-MOB-START-->.*?<!--NOTE-MOB-END-->", lambda m: "<!--NOTE-MOB-START-->" + mob + "<!--NOTE-MOB-END-->", h, flags=re.S)
    h = images_adaptatives(h)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(h)
    print("index.html (navigation)")


_LARGEURS = {}


def _largeur(fichier):
    """Largeur en pixels d'une photo (lue dans l'en-tête WebP, sans dépendance)."""
    if fichier not in _LARGEURS:
        try:
            with open(os.path.join(ROOT, "assets", "photos", fichier), "rb") as fh:
                d = fh.read(30)
            if d[12:16] == b"VP8 ":
                w = int.from_bytes(d[26:28], "little") & 0x3FFF
            elif d[12:16] == b"VP8L":
                w = (int.from_bytes(d[21:23], "little") & 0x3FFF) + 1
            else:  # VP8X
                w = int.from_bytes(d[24:27], "little") + 1
        except OSError:
            w = 0
        _LARGEURS[fichier] = w
    return _LARGEURS[fichier]


TAILLES_PAR_CLASSE = {
    "soin-img": "(max-width:800px) 65vw, 260px",
    "intro-img-main": "(max-width:800px) 70vw, 560px",
    "rituel-card-img": "(max-width:800px) 75vw, 380px",
    "article-cover": "(max-width:800px) 92vw, 1120px",
}


def images_adaptatives(page):
    """Ajoute srcset/sizes aux photos de l'institut : le téléphone charge la version 400, 600 ou 800 px."""
    def repl(m):
        tag, pre, nom = m.group(0), m.group(1), m.group(2)
        if "srcset=" in tag:
            return tag
        cands = []
        for suffixe in ("-400", "-500", "-600", "-800", ""):
            w = _largeur(nom + suffixe + ".webp")
            if w and all(w > c[1] for c in cands):
                cands.append((f"{pre}{nom}{suffixe}.webp", w))
        if len(cands) < 2:
            return tag
        if "sizes=" not in tag:
            cls = re.search(r'class="([^"]+)"', tag)
            larg = re.search(r'width="(\d+)"', tag)
            if cls and cls.group(1) in TAILLES_PAR_CLASSE:
                taille = TAILLES_PAR_CLASSE[cls.group(1)]
            elif larg and int(larg.group(1)) <= 120:
                taille = larg.group(1) + "px"
            else:
                taille = "(max-width:800px) 60vw, 400px"
            tag = tag[:-1] + f' sizes="{taille}">'
        srcset = ", ".join(f"{u} {w}w" for u, w in cands)
        return tag[:-1] + f' srcset="{srcset}">'
    return re.sub(r'<img\b[^>]*?\ssrc="([^"]*?assets/photos/)([a-z0-9-]+?)(?:-800)?\.webp"[^>]*>', repl, page)


def write(rel, content):
    if rel.endswith(".html"):
        content = images_adaptatives(content)
    path = os.path.join(ROOT, rel)
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        fh.write(content)
    print(rel)


if __name__ == "__main__":
    for s in SOINS:
        write(f"soins/{s['slug']}.html", page_soin(s))
    write("soins/index.html", page_hub())
    write("soins/quel-soin-choisir.html", page_quiz())
    write("journal/index.html", page_journal())
    write("institut-beaute/index.html", page_secteur())
    for v in VILLES:
        write(f"institut-beaute/{v['slug']}.html", page_ville(v))
    for a in ARTICLES:
        write(f"journal/{a['slug']}.html", page_article(a))
    cat = catalogue()
    write("assets/catalogue.js", "// Généré par _outils/generer_pages_soins.py — ne pas modifier à la main\nwindow.MYA_CATALOGUE = "
          + json.dumps(cat, ensure_ascii=False, indent=1) + ";\n")
    write("supabase/functions/_shared/catalogue.json", json.dumps(cat, ensure_ascii=False, indent=1) + "\n")
    for g in sorted(os.listdir(os.path.join(ROOT, "_outils", "gabarits"))):
        if g.endswith(".html"):
            write(g, page_gabarit(g))
    injecter_nav_accueil()
    write("assets/avis-data.js", "// Généré depuis _outils/avis_google.py — ne pas modifier à la main\nwindow.MYA_AVIS = "
          + json.dumps(dict(note=AG.NOTE, nombre=AG.NOMBRE, fiche=AG.FICHE, laisser=getattr(AG, "LAISSER_AVIS", ""),
                            avis=[dict(auteur=x["auteur"], texte=x["texte"], date=x["date"], note=x.get("note", 5),
                                       soin=(BY_SLUG[x["soin"]]["nom_court"] if x.get("soin") else "")) for x in AG.AVIS if x.get("accueil")]),
                       ensure_ascii=False, indent=1) + ";\n")
    write("sitemap.xml", sitemap())
    write("llms.txt", llms_txt())
