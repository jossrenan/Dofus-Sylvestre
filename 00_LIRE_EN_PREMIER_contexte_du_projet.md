# Projet Dofus Sylvestre : contexte pour Claude

Ce fichier résume tout le travail déjà fait, pour qu'une nouvelle conversation puisse reprendre sans rien perdre. Réponds toujours en français, de façon courte.

## Préférences de l'utilisateur

- Je ne veux que le **lore**, pas les points pratiques (niveaux, drops, astuces de combat).
- **Pas de théorie ni de spéculation** dans le livret : uniquement ce qui est confirmé en jeu ou par des sources fiables. Distinguer canon et sources de fans.
- Quand tu trouves une limite, **relance une recherche** pour la combler, sans attendre que je le demande.
- Quand tu trouves de nouvelles pistes, **fais-les toi-même** et informe-moi simplement.
- Je suis sur mobile, avec un budget de tokens limité : sois efficace.

## Fichiers du projet

| Fichier | Contenu |
| --- | --- |
| Dofus_Sylvestre_le_lore.pdf | Le livret complet (environ 60 pages, 6 parties, 40 chapitres, carte, frise, index des noms) |
| Dofus_Sylvestre_le_recit_court.pdf | Récit court A5 (environ 6 pages) |
| Les_six_Dofus_primordiaux.pdf | Lore des six Dofus primordiaux |
| Dofus_Sylvestre_arbre_des_prerequis.pdf | Arbre complet des quêtes prérequises |
| Site_lore_Dofus_Sylvestre.html | Le site, en un seul fichier qui s'ouvre hors ligne dans un navigateur |
| Personnages_Dofus_Sylvestre_mindmap.md | Carte mentale des personnages (format Markmap) |
| Plan_overlay_Dofus_lecture_vocale.md | Plan du futur outil qui lit les dialogues de quêtes à voix haute |

## Le site (état actuel)

- En ligne (artifact privé) : https://claude.ai/artifact/EFKNExNjiWyJ7gcGwEJgpt
- Accueil : « Par où commencer ? » (4 parcours), explication de la structure, recherche, bandeau carte, sommaire.
- **Carte** originale (pas une copie de celle d'Ankama), construite d'après les coordonnées du jeu, avec les couleurs des régions, du zoom, des repères cliquables qui mènent aux chapitres. Positions clés : Astrub (5,-18), Bois des Arak-haï (-12,-14, à l'ouest d'Astrub), Saharach est une île, Frigost (-72,-62), Otomaï (-54,16), Pandala (21,-33).
- **Frise horizontale** interactive, avec des ères, des cartes d'événements et des liens vers les chapitres. C'est la fonctionnalité préférée de l'utilisateur.
- Pages de chapitres avec sommaire, temps de lecture, chapitre précédent et suivant, et 4 schémas.
- Carte mentale des personnages (#personnages).
- Accessibilité vérifiée avec axe : 0 violation.

## Voix des PNJ (état en décembre 2026)

- Page « Voix des PNJ » intégrée au site (`prototype-ocr/index.html`), servie sur http://localhost:8000 ; serveurs démarrés avec Windows (`Demarrer_les_serveurs.vbs`).
- Chaîne : capture de la fenêtre → bulle détectée → OCR (Tesseract.js) → nom du PNJ lu dans le bandeau → texte exact retrouvé dans les données du jeu (DofusDB, cache local) → voix choisie (sexe, âge, taille, qualité) → lecture par le serveur local (Pocket TTS + Piper, 156 voix).
- Notes des voix : automatiques (`notes_auto.py`) et à l'écoute (atelier de la page). Plan et limites : `docs/plan_choix_des_voix.md`.
- Reste à faire : tester sur une vraie partie, exporter des bulles et mesurer (`tts-server/mesure.py`) ; humeur du message → ton de la voix.

## Idées et suites possibles

1. **Mise à jour de décembre 2026** : nouvelles quêtes de la Source et nouvelle île sur la carte. À intégrer au livret et au site **une fois le contenu confirmé**, sans spéculation.
2. **Overlay de lecture vocale** des dialogues de quêtes (voir le plan) :
   - Principe : capture de la bulle → OCR en français → nettoyage avec un dictionnaire des noms du lore → voix.
   - Départ conseillé : une page web en Picture-in-Picture (comme Tougli), Tesseract.js et les voix naturelles d'Edge (Denise).
   - Ligne rouge : aucune automatisation, aucune lecture des fichiers, de la mémoire ou du réseau du jeu.
   - Prochaine étape proposée : un prototype « coller un texte → lecture par Edge », puis un test de l'OCR sur 30 captures de dialogues.
3. Site : ajouter la nouvelle île sur la carte et les nouvelles quêtes dans la frise après la mise à jour.
4. Outil vocal : réutiliser l'index des noms du livret comme dictionnaire de correction de l'OCR.

## Données techniques (pour reprendre le code)

L'archive `Dofus_Sylvestre_sources.zip` contient les scripts Python qui génèrent tout :

- `make_lore.py` (livret, ReportLab) et `mkindex.py` (index) ;
- `geo.py` et `geo_render.py` (carte dessinée du livret PDF ; le site affiche la vraie carte en tuiles DofusDB) ;
- `make_site.py` (génère content.json pour le site) et `make_court.py` (récit court) ;
- `site/index.html` et `site/content.json` (version du site en deux fichiers).
- `build_site.py` : assemble `site/index.html` + `site/content.json` en `Site_lore_Dofus_Sylvestre.html` (fichier unique). Modifier la page dans `sources/site/index.html`, puis lancer `python sources/build_site.py`.
- DA du site et de la page des voix : grimoire nocturne du Krosmoz (fond nuit étoilé, titres Cinzel dorés en capitales, cartes ardoise à liseré doré, bannières en parchemin, perles turquoise, œufs de Dofus), texte Inter clair et contrasté.
