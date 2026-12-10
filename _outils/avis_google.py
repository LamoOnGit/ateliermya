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

NOTE = 5.0       # note affichée sur Google Maps (127 avis 5★, 1 avis 4★ au 10/12/2026)
NOMBRE = 128     # nombre d'avis Google (export de la fiche du 10/12/2026)

# Lien vers la fiche Google (bouton « Tous les avis Google »)
PLACE_ID = "ChIJFXcu6ODb2UgRM9maqRlUyMQ"
FICHE = "https://www.google.com/maps/place/?q=place_id:" + PLACE_ID
LAISSER_AVIS = "https://search.google.com/local/writereview?placeid=" + PLACE_ID

# accueil=True : affiché dans le carrousel de l'accueil (dans cet ordre)
AVIS = [
    dict(auteur='Camille P.', date='octobre 2026', note=5, soin='head-spa', accueil=True,
         texte='J’ai reçu une carte cadeau pour mes 30 ans offerte par mes amis et je dois dire que c’était le cadeau parfait. Une première expérience de Head Spa et c’était vraiment parfait ☺️un moment de détente hors du temps et une pause bien méritée qui arrête un peu le rythme du quotidien. Merci encore pour cette parenthèse ✨'),
    dict(auteur='Stephanie A.', date='septembre 2026', note=5, soin='kobido', accueil=True,
         texte='J’ai fait le kobido signature et je recommande à 200% Un vrai moment de détente où on se laisse complètement porter Myriam est une magicienne'),
    dict(auteur='Amélie G.', date='octobre 2026', note=5, soin='drainage-lymphatique', accueil=True,
         texte='Myriam a un don. Je me suis offert un drainage de la tête aux pieds. 1h30 de détente et à la fin je me suis sentie légère moralement et physiquement. Je recommande fortement cette expérience qui permet de se reconnecter à soi. Merci encore.'),
    dict(auteur='Sabrina N.', date='juin 2026', note=5, soin='maderotherapie', accueil=True,
         texte='J’ai fait une séance de Maderothérapie à l’atelier Mya, c’était super. Après la séance j’ai pu voir directement une différence sur mon corps ! Je vous recommande.'),
    dict(auteur='Brook R.', date='juin 2026', note=5, soin=None, accueil=True,
         texte='Très belle expérience ! Je me suis totalement détendue pendant le soin. Myriam est d’une grande douceur et très professionnelle. Un moment de relaxation parfait, je recommande vivement !'),
    dict(auteur='Precillia J.', date='août 2026', note=5, soin='head-spa', accueil=True,
         texte='I N C R O Y A B L E ! Une main de fer dans un gant de velours, Myriam est la fois si douce mais avec la fermeté qu’il faut ! Un moment de détente pour ce Head Spa rituel prestige, je la recommande à 100% et reviendrai !'),
    dict(auteur='Jennifer T.', date='février 2026', note=5, soin='kobido', accueil=True,
         texte="Massage kobido au top. 1h hors du temps entre les mains de fée de myriam. Gentillesse, douceur et expertise: tout ce que j'avais besoin pour bien démarrer le week-end. Merci pour ce moment incroyable. Je recommande fortement ❤️❤️"),
    dict(auteur='Mathilde F.', date='novembre 2026', note=5, soin='drainage-lymphatique-visage', accueil=True,
         texte='J’ai passé un merveilleux moment entre les mains de Myriam pour un drainage lymphatique visage et corps d’1h30. […] Le massage était à la fois relaxant, précis et incroyablement efficace. Je suis ressortie avec une sensation de légèreté immédiate, un corps détendu et un visage visiblement défatigué. […] Je réfléchis même à prendre la cure de 10h !'),
    dict(auteur='Gilda M.', date='mars 2026', note=5, soin=None, accueil=True,
         texte='Un vrai moment de bien-être à l’Atelier Mya. Myriam est au petit soin et trés pro. Tout était parfait : l’accueil, la douceur du soin et l’atmosphère relaxante. Une expérience que je referai sans hésiter. Je recommande a 100%'),
    dict(auteur='Biard J.', date='décembre 2026', note=5, soin=None, accueil=True,
         texte='Une première pour moi j’avais déjà offert en cadeau cette expérience à ma mère et à ma sœur elles étaient ravies, maintenant c’était à mon tour! Très bonne découverte, vrai moment de détente je recommande vivement.'),
    dict(auteur='Aurélie B.', date='septembre 2026', note=5, soin='head-spa', accueil=False,
         texte="J'ai toujours voulu tester le head SPA et c'est chose faite grace a L'atelier Mya. Je recommande vivement. Une expérience au top, on est chouchouté et ça fait un bien fou. Vous pouvez y aller les yeux fermés. Petit bonus, on a des places pour se garer plutot facilement."),
    dict(auteur='Nathalie M.', date='février 2026', note=5, soin='kobido', accueil=False,
         texte='Première expérience du head spa avec massage kobido. Un parfait combo sous les mains expertes de Myriam. Je recommande vivement.'),
    dict(auteur='Celine M.', date='novembre 2026', note=5, soin='drainage-lymphatique', accueil=False,
         texte="Un super moment à l'institut pour un drainage lymphatique , un endroit très cosy , un accueil agréable je recommande vraiment Myriam pour prendre soin de vous dans son institut."),
    dict(auteur='Severine M.', date='août 2026', note=5, soin='drainage-lymphatique', accueil=False,
         texte="J'ai testé à plusieurs reprises le Kobido et drainage lymphatique d'atelier Mya. Je suis enchantée par la qualité de ses soins! C'est vraiment un pur moment de détente....de plus, Myriam nous reçoit dans un vrai petit cocon. J'ai hâte d'y retourner"),
    dict(auteur='Audrey F.', date='octobre 2025', note=5, soin='maderotherapie', accueil=False,
         texte="Je suis allée à L'atelier Mya pour réaliser un soin madero. J'ai été plus que satisfaite du résultat avant/après et du professionnalisme de Myriam. Vraiment je ne regrette pas d'avoir choisi L'atelier Mya. Le lieux cocooning est parfait pour se détendre, et la gentillesse et la douceur de Myriam incroyable 🥰 Je recommande vraiment. Merci encore à Myriam !"),
    dict(auteur='Vanessa A.', date='novembre 2026', note=5, soin=None, accueil=False,
         texte="Merci à mon amie de m'avoir offert cette prestation. Une femme qui vous met à l'aise et très douce. Un vrai moment de détente. Je recommande."),
]
