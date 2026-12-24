# Plan d'amélioration du site (24 décembre 2026)

Point de départ : la page des voix et le lore sont publiés. Le modèle v1 (12 voix) est intégré, avec 9 passes de prononciation. L'audit du 24/12 est corrigé. Le relais des retours est écrit mais pas branché. Le site reste en noindex tant que tu n'as pas testé le modèle en vraie partie.

Chaque lot est court : un lot par fenêtre de quota (plan Pro), et une pause à 95 %. « Toi » = ce que toi seul peux faire, « moi » = ce que je peux lancer.

## 1. Ouvrir les retours (priorité : tout le reste s'appuie dessus)

| Étape | Qui | Détail |
|---|---|---|
| Brancher le relais | toi, 15 min | Compte Cloudflare gratuit, dépôt privé `Dofus-Sylvestre-retours`, jeton GitHub collé dans le secret du Worker (`relais/LISEZ-MOI.md`, pas à pas). Tu me donnes l'adresse du Worker, jamais le jeton. |
| Allumer les envois sur le site | moi, 5 min | `RELAIS = "…"` dans la page des voix : « Signaler », « Bulle non lue », « Écrire un message » et le lien du lore apparaissent. Un essai d'envoi réel, avec ton accord. |
| Outil de tri des retours | moi, 1 lot | Script local (`gh`) qui lit `repliques-`, `bulles-` et `messages-AAAA-MM.txt` du dépôt privé et range les retours : mot mal dit → entrée proposée pour le dictionnaire (vérifiée à l'écoute) ; bulle non lue → image ajoutée au banc des bulles ; message → liste à te montrer. |

## 2. Essai en vraie partie (toi), puis corrections (moi)

Ce que l'audit n'a pas pu vérifier : vraie fenêtre Dofus, fenêtre flottante, vraie boîte de partage, Firefox, téléphone réel, PC tactile, lecteur d'écran.

- **Moi, avant :** une fiche d'essai de 10 minutes, à cocher (surveiller, bulles lues, Pause / Passer, fenêtre flottante, signaler, message, lore lu à voix haute).
- **Toi :** une session de jeu avec la fiche, et les retours envoyés par le site.
- **Moi, après :** correction des défauts trouvés, en un lot.

## 3. Détection des bulles (outil)

- **Banc des bulles** (moi, 1 lot) : jeu d'images de vraies bulles (tes captures, puis les « Bulle non lue » des joueurs), avec le taux de bulles trouvées et de textes reconnus. Comme le banc d'écoute pour les voix : on mesure avant de changer le repérage.
- **Corrections du repérage** (moi, 1 lot par série) : seulement quand le banc montre un gain, sans recul sur les bulles déjà lues.

## 4. Prononciation

- **Encore deux passes** (moi, 1 lot chacune, workflow de 3 agents) : une de recherche (noms rares, cas laissés de côté dans les rapports, homographes comme « os ») et une d'écoute sur un nouvel échantillon. Au-delà, le gain par passe devient trop faible : la suite vient des signalements.
- **Règles lisibles** (moi, 1 lot, facultatif) : `docs/regles-prononciation.md`, avec chaque règle, un exemple, sa raison et sa source (dictionnaire, liaison ou ta décision), plus la liste de tes noms tranchés.

## 5. Voix v2 (le plus long ; détails dans `docs/plan-voix-v2.md`)

| Étape | Qui | Durée |
|---|---|---|
| Nouveau corpus (sons faibles : consonne + l, b après une voyelle nasale, on / an, interjections ; Charles et Estelle remplacés) | moi | 1 lot |
| Génération des phrases sur le processeur | moi, en tâche de fond | ~3 à 4 jours, PC allumé |
| Entraînement sur la RTX 3050 (reprise de v1) | moi, en tâche de fond | quelques jours |
| Banc d'écoute v1 contre v2, voix par voix | moi | 1 lot |
| Remplacement sur le site, seulement si v2 est meilleur partout | ton accord | — |

À lancer quand ton PC peut tourner plusieurs jours.

## 6. Ouverture du site (après ton essai du modèle)

- Scénarios de la vidéo démo et du tuto (moi, 1 lot) ; tu tournes les vidéos.
- Retrait du noindex, sitemap et Search Console (moi, puis toi pour la Search Console), avec ton accord.
- Diffusion (Discord, JOL, Reddit, créateurs) : toi.

## 7. Entretien

- **Failles des bibliothèques embarquées** (moi, 1 agent) : onnxruntime-web 1.22.0, tesseract.js 5.1.1, piper-phonemize 1.0.0, d3 7.9.0, markmap 0.18.12. Recherche des failles connues, mise à jour si nécessaire, puis nouvel essai complet.
- **Lore, chapitre XXXIX :** les 16 pictogrammes du glossaire illustré ont un titre « ... » (un lecteur d'écran l'annonce) ; à nommer (forêt, cité, île…).
- **Parcours du héros** (vieilles quêtes, tours de la Fratrie) : en dernier, car tu as décidé de ne plus investir dans le lore, sauf la fiche du PNJ et la lecture.

## Ordre proposé

1. Publication du message général (fait dès que ses essais passent).
2. Relais branché (toi), puis envois allumés (moi).
3. Fiche d'essai (moi), puis ta session de jeu.
4. En parallèle de ton essai : failles des bibliothèques, pictogrammes du lore, passe 10.
5. Corrections de l'essai, banc des bulles, outil de tri des retours.
6. Voix v2 en tâche de fond.
7. Vidéos, puis ouverture du site.
