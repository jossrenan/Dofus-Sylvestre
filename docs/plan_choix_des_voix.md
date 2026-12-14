# Plan : choisir la bonne voix pour chaque personnage

Objectif : qu'un PNJ ait une voix **cohérente** (sexe, âge, carrure, nature), **stable** d'une
rencontre à l'autre, et **distincte** de celle des PNJ qu'on entend à côté de lui.
Règle du projet : aucune supposition. Chaque donnée a une source, et la page affiche cette source.

## 1. Les données à réunir

### Côté personnage

| Donnée | Source | Fiabilité mesurée | Sert à |
|---|---|---|---|
| Nom | OCR du bandeau de la bulle | lu à 4 tailles sur 4 ; fautes possibles, corrigées par rattachement et vote | identifier le PNJ |
| Sexe | **Données du jeu** (`gender` de DofusDB : 1 = femme, 0 = homme ou valeur par défaut, 2 = esprit, objet ou créature) | 275/275 accords avec l'apparence pour les PNJ humanoïdes | voix d'homme ou de femme |
| Sexe (autres sources) | lore du projet (citation), choix de l'utilisateur | explicite | compléter ou corriger le jeu |
| Nature | apparence (`look`) : `{1|…}` = humanoïde, sinon créature ; `gender` = 2 : esprit ou objet | donnée du jeu | humain ou créature |
| Carrure | apparence : taille en % (`{5471|||260}` = 260 %) | donnée du jeu | voix plus grave pour un grand personnage |
| Humeur | humeur de chaque message (`messageNpcMoodId`) | donnée du jeu ; signification des valeurs à établir | ton et vitesse (plus tard) |
| Texte exact | messages du PNJ (DofusDB), retrouvés à partir de l'OCR | à mesurer sur les bulles exportées | lire sans faute d'OCR, didascalies sûres |

Ordre de priorité pour le sexe : **ton choix > lore explicite > données du jeu > inconnu**.
« Inconnu » donne la voix par défaut, jamais un sexe deviné.

### Côté voix

| Donnée | Source | État |
|---|---|---|
| Sexe | métadonnées du corpus, sinon hauteur mesurée | 142 sûres sur 156 ; 14 à confirmer à l'écoute |
| Registre (grave, moyen, aigu) | hauteur médiane mesurée | fait |
| Accent d'origine | origine de la voix | fait |
| **Qualité** | écoute (note de 1 à 5) | **manque** : une voix ratée gâche tout |
| **Âge apparent** (jeune, adulte, âgé) | écoute | **manque** |
| Exclusion | écoute | possible via `voix_corrections.json`, sans outil pour le faire |

## 2. Comment choisir une voix (score)

1. Filtre strict : même sexe (et voix « sûre », de qualité ≥ 3, non exclue).
2. Score : registre conforme à la carrure (grand → grave), âge conforme si connu, qualité,
   voix française plutôt qu'accentuée.
3. Distinction : pénalité si la voix sert déjà à un autre PNJ, et plus forte s'il a été entendu récemment.
4. Stabilité : une fois attribuée, la voix ne change plus, sauf changement de sexe ou de ton choix.

## 3. Les étapes

1. **Fiche PNJ depuis les données du jeu** : sexe, nature et carrure via DofusDB, appelé par le
   serveur local à la demande, avec cache sur disque et peu de requêtes (pas d'aspiration de la base).
   *Fait dans cette étape.*
2. **Texte exact** : retrouver le message du PNJ à partir de l'OCR et le lire tel quel (humeur incluse).
   *Fait dans cette étape* (repli sur l'OCR si rien ne correspond assez).
3. **Score de choix** avec la carrure (registre) et la distinction. *Fait dans cette étape* (registre et distinction).
4. **Atelier d'écoute des voix** : écouter chaque voix et noter sexe, âge, qualité ou exclusion,
   enregistré dans `voix_corrections.json`. *Fait* : les notes servent au choix (qualité ≥ 4 d'abord,
   1 et 2 écartées, âge du PNJ réglable dans le tableau).
5. **Humeur → ton** : établir la signification des humeurs, puis varier vitesse et intonation.
6. **Mesure** : sur les bulles exportées pendant une vraie partie, taux de PNJ identifiés, de
   textes exacts retrouvés et de corrections faites à la main. On améliore ce qui coûte le plus.

## 4. Limites connues

- DofusDB ne publie aucune condition d'utilisation de son API (vérifié). Usage retenu : à la demande,
  avec cache, faible volume. Les textes appartiennent à Ankama : le cache reste local (hors git).
- Plusieurs PNJ portent le même nom (6 « Draconiros »). On garde le sexe majoritaire et on signale
  les désaccords.
- `gender` = 0 sur une créature peut être la valeur par défaut : on l'affiche « homme (probable) ».
