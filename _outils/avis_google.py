# -*- coding: utf-8 -*-
"""
Avis clientes : UNIQUEMENT les avis Google (fiche Google Maps de l'institut).
Seul endroit à modifier : la note, le nombre d'avis et les avis affichés sur
tout le site (accueil, pages soins, bandeau, barre mobile, blocs « infos »).

Si la clé Google Maps et le Place ID sont renseignés dans assets/config.js,
l'accueil affiche en plus les avis Google en direct (5 derniers, API Google).

AVIS : copier les avis mot pour mot depuis Google Maps (prénom + initiale
comme sur Google). soin = slug de la page soin (head-spa, kobido,
drainage-lymphatique, drainage-lymphatique-visage, drainage-jambes-legeres,
maderotherapie, masque-led) ou None pour un avis général.
"""

NOTE = None      # ex. 4.9   (note affichée sur Google Maps)
NOMBRE = None    # ex. 87    (nombre d'avis Google)

# Lien vers la fiche Google (bouton « Tous les avis Google »)
FICHE = "https://www.google.com/maps/search/?api=1&query=L%27Atelier+Mya+24+Av.+Charlie+Chaplin+91700+Sainte-Genevi%C3%A8ve-des-Bois"

AVIS = [
    # dict(auteur="Camille D.", texte="…", date="novembre 2026", note=5, soin="head-spa"),
]
