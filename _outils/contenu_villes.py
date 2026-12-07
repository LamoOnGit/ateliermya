# -*- coding: utf-8 -*-
"""
Pages « Institut de beauté près de … » (institut-beaute/<slug>.html).
Une page par commune voisine, avec un texte propre à chaque ville : on ne
duplique pas, Google pénalise les pages identiques où seul le nom change.

Coordonnées : centre approximatif de chaque commune (distance à vol d'oiseau,
arrondie, jusqu'à l'institut). rer=True : la commune a une gare sur la même
branche du RER C que Sainte-Geneviève-des-Bois.
"""

INSTITUT_GEO = (48.6369, 2.3403)

VILLES = [
dict(
    slug="saint-michel-sur-orge", nom="Saint-Michel-sur-Orge", cp="91240", geo=(48.6347, 2.3110), rer=True,
    focus="head-spa",
    intro="Vous habitez Saint-Michel-sur-Orge et cherchez un institut où l’on prend vraiment le temps ? L’Atelier Mya est juste à côté, à Sainte-Geneviève-des-Bois : un institut réservé aux femmes, où chaque soin est réalisé par Myriam, du début à la fin.",
    texte="Entre deux semaines chargées, le Head Spa est le soin que l’on conseille le plus pour décrocher : massage du cuir chevelu aux huiles, shampoing relaxant, modelage sous la colonne d’eau chaude. Une vraie pause, à quelques minutes de chez vous.",
    faq=("Où faire un Head Spa près de Saint-Michel-sur-Orge ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois, juste à côté de Saint-Michel-sur-Orge. Cinq rituels sont proposés, de 45 min à 1 h 30, à partir de 70 €, sur réservation en ligne."),
),
dict(
    slug="morsang-sur-orge", nom="Morsang-sur-Orge", cp="91390", geo=(48.6611, 2.3503), rer=False,
    focus="kobido",
    intro="À Morsang-sur-Orge, l’institut le plus proche pour un vrai soin du visage japonais est à deux pas : L’Atelier Mya vous reçoit à Sainte-Geneviève-des-Bois, dans un cocon calme et réservé aux femmes.",
    texte="Le Kobido, massage facial japonais traditionnel, travaille en profondeur les muscles du visage pour un teint plus lumineux et des traits reposés. Une séance d’essai de 30 min existe, idéale pour découvrir le soin avant de se lancer dans une cure.",
    faq=("Où faire un massage Kobido près de Morsang-sur-Orge ?", "L’Atelier Mya propose le Kobido à Sainte-Geneviève-des-Bois, tout près de Morsang-sur-Orge : modelage de 30 min (50 €), 1 h (90 €), Kobido Signature (1 h 15) et cure de 5 séances."),
),
dict(
    slug="fleury-merogis", nom="Fleury-Mérogis", cp="91700", geo=(48.6347, 2.3622), rer=False,
    focus="drainage-lymphatique",
    intro="Fleury-Mérogis partage son code postal avec Sainte-Geneviève-des-Bois : L’Atelier Mya est donc tout près de chez vous. Un institut de beauté et de bien-être réservé aux femmes, sur rendez-vous, avec une seule praticienne, Myriam.",
    texte="Jambes lourdes, sensation de gonflement, envie de légèreté : le drainage lymphatique brésilien, réalisé à la main, relance la circulation et dégonfle dès la première séance. Pour un effet durable, une cure de 5 ou 10 séances est proposée.",
    faq=("Où faire un drainage lymphatique près de Fleury-Mérogis ?", "À L’Atelier Mya, 24 Av. Charlie Chaplin à Sainte-Geneviève-des-Bois (91700), le même code postal que Fleury-Mérogis. Séance d’1 h à 90 €, cures de 5 ou 10 séances."),
),
dict(
    slug="villemoisson-sur-orge", nom="Villemoisson-sur-Orge", cp="91360", geo=(48.6667, 2.3333), rer=False,
    focus="maderotherapie",
    intro="Depuis Villemoisson-sur-Orge, quelques minutes suffisent pour rejoindre L’Atelier Mya, à Sainte-Geneviève-des-Bois. Un institut intimiste, réservé aux femmes, où chaque rendez-vous est un moment pour vous.",
    texte="La madérothérapie, massage aux instruments en bois, cible la cellulite et remodèle la silhouette zone par zone. Les résultats se construisent séance après séance : c’est pourquoi l’institut propose des cures de 5 et 10 séances, à un tarif dégressif.",
    faq=("Où faire de la madérothérapie près de Villemoisson-sur-Orge ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois, à quelques minutes de Villemoisson-sur-Orge. Séance d’1 h sur une zone à 85 €, cure de 5 séances à 400 € et de 10 séances à 700 €."),
),
dict(
    slug="bretigny-sur-orge", nom="Brétigny-sur-Orge", cp="91220", geo=(48.6080, 2.3070), rer=True,
    focus="head-spa",
    intro="Vous êtes à Brétigny-sur-Orge et le Head Spa vous fait de l’œil ? L’Atelier Mya, à Sainte-Geneviève-des-Bois, propose cinq rituels du cuir chevelu, d’une pause de 45 minutes au rituel Excellence d’1 h 30.",
    texte="Massage du cuir chevelu aux huiles, shampoing relaxant, modelage sous la colonne d’eau chaude et vapeur : chaque rituel est une vraie déconnexion. Pour une première fois, le Rituel Découverte (45 min) permet de tester ; pour un vrai lâcher-prise, le Prestige ou l’Excellence.",
    faq=("Y a-t-il un Head Spa près de Brétigny-sur-Orge ?", "Oui : L’Atelier Mya, à Sainte-Geneviève-des-Bois, à quelques kilomètres de Brétigny-sur-Orge. Rituels de 45 min à 1 h 30, de 70 € à 130 €, réservation en ligne 24h/24."),
),
dict(
    slug="savigny-sur-orge", nom="Savigny-sur-Orge", cp="91600", geo=(48.6797, 2.3497), rer=True,
    focus="drainage-lymphatique-visage",
    intro="De Savigny-sur-Orge, L’Atelier Mya est à un court trajet, à Sainte-Geneviève-des-Bois. Un institut réservé aux femmes, sans cabine à la chaîne : une seule praticienne, Myriam, et le temps qu’il faut pour chaque soin.",
    texte="Visage gonflé au réveil, traits fatigués : le drainage lymphatique du visage dégonfle et redessine l’ovale en 30 minutes. Il se combine très bien avec le drainage du corps dans une séance d’1 h 30.",
    faq=("Où faire un drainage lymphatique du visage près de Savigny-sur-Orge ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois : drainage du visage de 30 min à 70 €, ou corps + visage en 1 h 30 à 140 €."),
),
dict(
    slug="viry-chatillon", nom="Viry-Châtillon", cp="91170", geo=(48.6711, 2.3747), rer=False,
    focus="masque-led",
    intro="Habitante de Viry-Châtillon ? L’Atelier Mya vous accueille à Sainte-Geneviève-des-Bois pour des soins visage, corps et cheveux, dans un institut réservé aux femmes, sur rendez-vous uniquement.",
    texte="Pour un coup d’éclat rapide, le masque LED (luminothérapie) se fait seul en 20 minutes, ou en option après un autre soin. Une parenthèse courte, à glisser facilement dans une journée bien remplie.",
    faq=("Où faire une séance de masque LED près de Viry-Châtillon ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois : séance « Booster éclat & régénération » de 20 min à 30 €, ou 15 € en option après un soin. Le masque LED est interdit pendant la grossesse."),
),
dict(
    slug="epinay-sur-orge", nom="Épinay-sur-Orge", cp="91360", geo=(48.6733, 2.3253), rer=True,
    focus="kobido",
    intro="Depuis Épinay-sur-Orge, rejoignez L’Atelier Mya à Sainte-Geneviève-des-Bois pour un soin pensé pour vous : un institut de beauté réservé aux femmes, où Myriam réalise elle-même chaque rendez-vous.",
    texte="Le Kobido est le soin des visages fatigués : un massage japonais rythmé, des pressions précises et des lissages qui raffermissent et illuminent. En cure de 5 séances, les effets s’installent dans la durée.",
    faq=("Où faire un Kobido près d’Épinay-sur-Orge ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois, tout près d’Épinay-sur-Orge. Modelages de 30 min à 1 h 15, à partir de 50 €, et cure de 5 séances d’1 h à 400 €."),
),
dict(
    slug="le-plessis-pate", nom="Le Plessis-Pâté", cp="91220", geo=(48.6103, 2.3236), rer=False,
    focus="drainage-jambes-legeres",
    intro="Au Plessis-Pâté, pas besoin d’aller loin pour un vrai moment de soin : L’Atelier Mya est à Sainte-Geneviève-des-Bois, à quelques minutes. Institut réservé aux femmes, sur rendez-vous.",
    texte="Les journées debout ou assise laissent les jambes lourdes : le drainage jambes légères (45 min) cible les pieds, les mollets et les cuisses pour retrouver de la légèreté. Un soin particulièrement apprécié quand il fait chaud.",
    faq=("Où soulager des jambes lourdes près du Plessis-Pâté ?", "À L’Atelier Mya, à Sainte-Geneviève-des-Bois : drainage jambes légères de 45 min à 70 €. En cas de phlébite, de varices importantes ou de doute, demandez d’abord l’avis de votre médecin."),
),
dict(
    slug="longpont-sur-orge", nom="Longpont-sur-Orge", cp="91310", geo=(48.6417, 2.2939), rer=False,
    focus="head-spa",
    intro="De Longpont-sur-Orge, L’Atelier Mya est tout proche, à Sainte-Geneviève-des-Bois. Un institut de bien-être intimiste, réservé aux femmes, pour un Head Spa, un Kobido, un drainage ou une séance de madérothérapie.",
    texte="Vous ne savez pas quel soin choisir ? Le quiz « Quel soin pour moi ? » vous oriente en 4 questions, et la carte cadeau permet d’offrir un ou plusieurs soins sur une même carte.",
    faq=("Quel institut de beauté choisir près de Longpont-sur-Orge ?", "L’Atelier Mya, à Sainte-Geneviève-des-Bois, est un institut réservé aux femmes où Myriam réalise elle-même chaque soin : Head Spa, Kobido, drainage lymphatique brésilien, madérothérapie et masque LED, sur rendez-vous."),
),
]
