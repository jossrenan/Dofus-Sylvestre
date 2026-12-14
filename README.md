# Dofus Sylvestre

Livret, récit court, site hors ligne, carte mentale des personnages et plan d'un futur overlay de lecture vocale, autour du lore fan-made « Dofus Sylvestre ».

## Contenu

- `Dofus_Sylvestre_le_lore.pdf` : livret complet
- `Dofus_Sylvestre_le_recit_court.pdf` : récit court
- `Les_six_Dofus_primordiaux.pdf` : lore des six Dofus primordiaux
- `Dofus_Sylvestre_arbre_des_prerequis.pdf` : arbre des quêtes prérequises
- `Site_lore_Dofus_Sylvestre.html` : le site, un seul fichier hors ligne
- `Personnages_Dofus_Sylvestre_mindmap.md` : carte mentale (Markmap)
- `Plan_overlay_Dofus_lecture_vocale.md` : plan du futur overlay
- `00_LIRE_EN_PREMIER_contexte_du_projet.md` : contexte pour reprendre le travail
- `prototype-ocr/index.html` : prototype OCR (étape 2) : lecture d'une capture avec Tesseract.js, mesure du taux d'erreur. Ouvrir dans Edge ou Chrome.
- `sources/` : scripts Python qui génèrent le livret, la carte, le site

## Lancer le prototype OCR

Le partage de fenêtre ne fonctionne que sur une page « sécurisée » : `http://localhost` ou HTTPS. Depuis le dossier du projet, lance :

```powershell
python -m http.server 8000
```

puis ouvre dans Edge : `http://localhost:8000/prototype-ocr/`

Clique sur « Surveiller la fenêtre Dofus » et choisis la fenêtre du jeu. La page repère la bulle du personnage, lit son texte, puis le dit à voix haute (voix Denise d'Edge par défaut). Les dialogues s'enchaînent dans une file : la lecture continue même si la bulle est fermée. Un dialogue déjà lu n'est jamais relu ; le bouton « Oublier les dialogues lus » efface cet historique.

**Jeu de test** : chaque nouvelle bulle lue est gardée en mémoire (image + texte de l'OCR). Le bouton « Exporter les bulles lues » télécharge un fichier JSON ; range-le dans `prototype-ocr/test/captures/`. Ce dossier est exclu de git : les captures restent sur ton PC.

## Voix naturelle : serveur Pocket TTS (facultatif)

La page peut lire les dialogues avec **Pocket TTS** de Kyutai, plus naturel que les voix du navigateur. Il tourne sur ton PC, sur le processeur, sans connexion après le premier téléchargement du modèle.

Installation (une fois, depuis le dossier du projet) :

```powershell
py -3.12 -m venv tts-server\.venv
tts-server\.venv\Scripts\python.exe -m pip install -r tts-server\requirements.txt
```

Lancement (à laisser ouvert pendant que tu joues) :

```powershell
tts-server\.venv\Scripts\python.exe tts-server\server.py
```

Dans la page, choisis le moteur « Pocket TTS ». Si le serveur n'est pas lancé, la page utilise les voix du navigateur, et elle bascule toute seule dès que le serveur démarre.

- Voix française fournie : `estelle`. Les didascalies gardent la voix narrateur du navigateur, pour qu'on les distingue.
- Pour une autre voix : dépose un enregistrement `personnage.wav` ou `narrateur.wav` dans `tts-server/voices/`. Uniquement ta voix, ou une voix sous licence libre : pas d'imitation d'une vraie personne sans son accord (règle de Pocket TTS).
- Option `--language french_24l` : meilleure qualité, mais plus lent.
- Test du serveur : `tts-server\.venv\Scripts\python.exe tts-server\test_server.py`

Crédits : Pocket TTS par [Kyutai](https://github.com/kyutai-labs/pocket-tts), code sous licence MIT, modèle sous licence CC BY 4.0.

## Carte

Le site a deux cartes : une carte originale construite à partir des coordonnées du jeu (section « Carte »), et une section « La carte du jeu » qui intègre en iframe la carte de dofus-maps.com. Aucune image de carte n'est copiée dans le projet ; l'iframe affiche le site tiers.

## Droits

Les images de carte appartiennent à Ankama. Le pied de page de dofusdb.fr le rappelle : « Certaines illustrations sont la propriété d'Ankama Studio et de Dofus - Tous droits réservés ». Aucune licence n'est indiquée. L'intégration de dofus-maps.com a été décidée par le responsable du site en connaissance de ce risque, sans autorisation écrite d'Ankama ni de l'éditeur de la carte.
