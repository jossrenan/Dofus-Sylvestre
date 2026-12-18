# Dofus Sylvestre

Livret, récit court, site hors ligne, carte mentale des personnages et plan d'un futur overlay de lecture vocale, autour du lore fan-made « Dofus Sylvestre ».

## Partager avec des amis

Le plus simple : envoie le lien de [INSTALLATION.md](INSTALLATION.md) (guide pas à pas, avec le lien de téléchargement du zip GitHub). La page « Voix des PNJ » y renvoie aussi. Il faut que le dépôt soit public pour que tes amis y aient accès. Sinon, le zip à la main :

1. Double-clique sur `Preparer_le_paquet.bat` : il crée `Dofus-Sylvestre.zip` à côté du dossier du projet (dernière version commitée, environ 700 Ko, sans voix ni caches).
2. Envoie ce zip. Tes amis suivent `LISEZ-MOI.txt` : décompresser, double-cliquer sur `Installer.bat`, attendre (10 à 20 minutes, environ 1,5 Go), puis l'onglet « Voix des PNJ ».

`Installer.ps1` installe Python 3.12 pour le compte de l'utilisateur si besoin (installeur officiel de python.org, signature vérifiée), crée l'environnement, installe les bibliothèques, télécharge les 4 modèles de voix Piper et le modèle Pocket TTS, propose le démarrage avec Windows, puis ouvre le site. Il est relançable : ce qui est déjà installé est gardé. Le journal va dans `installation.log`. `Desinstaller.bat` arrête les serveurs et retire le démarrage automatique.

Sans compte Hugging Face, tes amis ont 156 voix (27 Pocket TTS + 129 Piper) : les 35 voix enregistrées `fr-01` à `fr-35` demandent une connexion Hugging Face (voir plus bas).

## Mettre le site en ligne (Netlify, gratuit)

Pour donner à tes amis un simple lien (site + voix dans le navigateur, sans rien installer) :

1. Double-clique sur **Preparer_Netlify.bat** : il refait le site et remplit le dossier `site-netlify/` (4 fichiers, exclu de git), puis ouvre https://app.netlify.com/drop et le dossier.
2. Connecte-toi à Netlify (compte gratuit, sans carte bancaire ; « Sign up with GitHub » marche).
3. Glisse le dossier **site-netlify** sur la zone de dépôt de la page. Netlify donne une adresse du type `https://nom-au-hasard.netlify.app` (renommable dans *Site configuration → Change site name*).
4. Envoie l'adresse à tes amis : la page « Voix des PNJ » est accessible par le menu du site.

Mise à jour : refais l'étape 1, puis dans Netlify ouvre le site → *Deploys* → glisse de nouveau le dossier (l'adresse reste la même).

Bon à savoir : n'importe qui ayant le lien peut voir le site (il n'est pas indexé par les moteurs de recherche : `noindex`). La version en ligne n'utilise que les voix dans le navigateur ; avec l'installation complète, on passe par la page locale (Lancer_le_site.bat). Les images du jeu ne sont pas hébergées : la page les lit chez DofusDB.

## Prototype sans installation (voix dans le navigateur)

La page « Voix des PNJ » propose maintenant les deux façons en haut : **sans installation** (bouton « Activer les voix dans le navigateur » : 17 voix Piper claires (Siwis, Jessica, Pierre, Gilles, Tom, chacune en grave, normale et aiguë, et Estelle, voix entraînée pour le site, voir entrainement-voix/), ~330 Mo téléchargés seulement au clic, puis gardés ; PNJ et texte exact demandés à DofusDB par la page, nom du joueur remis à la place de « #1 ») ou **installation complète** (Installer.bat, 26 voix claires retenues, raccourcis en jeu). Le moteur se choisit aussi dans Réglages avancés. Pour que tes amis profitent du mode sans installation avec un simple lien, la page doit être hébergée en ligne (site statique en HTTPS) ; en local, elle passe par `serveur_site.py`.


`prototype-web/` (http://localhost:8000/prototype-web/) fabrique les voix Piper dans la page elle-même : piper-phonemize (espeak-ng) en WebAssembly et onnxruntime-web, modèles téléchargés depuis Hugging Face puis gardés par le navigateur. DofusDB est interrogé directement depuis la page (l'API autorise les autres sites). Aucun serveur de voix : une fois hébergée sur un site statique, la page marcherait avec un simple lien.

Mesures sur ce PC, un seul cœur : premier chargement d'un modèle 4 à 11 s (60 à 76 Mo, une fois) ; ensuite une phrase de 100 caractères est calculée en 1,2 à 1,6 s pour environ 6 s d'audio (3 à 4,5 fois le temps réel). Voix testées : Siwis, Jessica, Pierre, Gilles et des lecteurs MLS (choix du lecteur par numéro). Limites : pas de voix Pocket TTS ni de raccourcis qui marchent pendant le jeu.

## Démarrage rapide

1. Les serveurs (site et voix) démarrent seuls à l'ouverture de la session Windows. Sinon, double-clique sur `Lancer_le_site.bat`.
2. Ouvre http://localhost:8000/Site_lore_Dofus_Sylvestre.html : le lore, et l'onglet **Voix des PNJ**.
3. Dans « Voix des PNJ », clique sur « Surveiller la fenêtre Dofus » et choisis la fenêtre du jeu. Les dialogues sont lus à voix haute. Le mode d'emploi est en haut de la page ; tous les réglages sont repliés dans « Réglages avancés ».

Le site du lore est aussi en ligne comme artifact Claude (privé, à partager depuis claude.ai) : https://claude.ai/artifact/EFKNExNjiWyJ7gcGwEJgpt. Un artifact bloque les images d'autres sites : `python sources/build_artifact.py` prépare donc une version qui embarque les images du jeu (icônes, illustrations, carte basse résolution) dans `sources/_artifact/` (hors git), à publier telle quelle. L'onglet Voix n'y fonctionne pas.

En cas de souci avec les voix, le journal du serveur est dans `tts-server/serveur.log`.

Les deux serveurs n'écoutent que ton ordinateur (127.0.0.1). Le serveur du site (`serveur_site.py`) ne sert que les pages du site, pas le reste du dossier, et les deux refusent les requêtes adressées sous un autre nom d'hôte (protection contre le « DNS rebinding »).

## Contenu

- `Dofus_Sylvestre_le_lore.pdf` : livret complet
- `Dofus_Sylvestre_le_recit_court.pdf` : récit court
- `Les_six_Dofus_primordiaux.pdf` : lore des six Dofus primordiaux
- `Dofus_Sylvestre_arbre_des_prerequis.pdf` : arbre des quêtes prérequises
- `Site_lore_Dofus_Sylvestre.html` : le site, un seul fichier hors ligne
- `Lancer_le_site.bat` : double-clic pour ouvrir le site complet (lore + page « Voix des PNJ ») avec le serveur de voix, à l'adresse http://localhost:8000
- Démarrage automatique : les serveurs (voix et site) démarrent sans fenêtre à l'ouverture de la session Windows, via `Demarrer_les_serveurs.vbs`. Pour l'installer ou le retirer : `powershell -NoProfile -ExecutionPolicy Bypass -File .\Demarrage_Windows.ps1` (ajouter `-Retirer` pour l'enlever). `Arreter_les_serveurs.bat` les arrête.
- `Personnages_Dofus_Sylvestre_mindmap.md` : carte mentale (Markmap)
- `Plan_overlay_Dofus_lecture_vocale.md` : plan du futur overlay
- `00_LIRE_EN_PREMIER_contexte_du_projet.md` : contexte pour reprendre le travail
- `prototype-ocr/index.html` : la page « Voix des PNJ » du site : lecture des bulles (Tesseract.js), voix par personnage, atelier d'écoute.
  En ligne, c'est la page d'accueil (le lore est sous `/lore/`, les anciennes adresses `/prototype-ocr/` y redirigent).
  Le partage d'écran est limité à une fenêtre (pas l'écran entier, pas d'onglet) ; le navigateur ne donne pas le titre
  de la fenêtre, la page ne peut donc pas vérifier elle-même que c'est Dofus. Chaque fichier de voix téléchargé est
  vérifié par son empreinte SHA-256 (`WEB_FILES`) : à mettre à jour quand un modèle change.
- `tts-server/` : serveur local des voix (Pocket TTS, Piper), données du jeu (DofusDB), raccourcis globaux.
- `sources/` : scripts Python qui génèrent le livret, la carte, le site

## Lecture des dialogues

Le partage de fenêtre ne fonctionne que sur une page « sécurisée » (`http://localhost` ou HTTPS) : c'est pourquoi le site est servi sur http://localhost:8000 (voir « Démarrage rapide »). La lecture de l'écran charge Tesseract.js depuis Internet.

Clique sur « Surveiller la fenêtre Dofus » et choisis la fenêtre du jeu. La page repère la bulle du personnage, lit son texte, puis le dit à voix haute (voix Denise d'Edge par défaut). Les dialogues s'enchaînent dans une file : la lecture continue même si la bulle est fermée. Une bulle restée ouverte n'est lue qu'une fois ; dès que la bulle se ferme (plus d'une seconde sans bulle), cette mémoire est vidée : reparler au même PNJ relit tout. Rien n'est gardé d'une séance à l'autre.

**Bulle et réponses** : la page repère la bulle du PNJ (panneau sombre) et écarte la liste de tes réponses, reconnaissable à ses rangées plus claires. Les seuils s'adaptent à la taille de la fenêtre du jeu, ce qui permet de lire aussi une bulle d'une seule ligne dans une petite fenêtre.

**Délai** : la page regarde la fenêtre 4 fois par seconde, et lit le texte et le nom du PNJ en même temps. Le texte exact vient de tous les messages du PNJ, chargés une fois (moins d'une seconde) puis gardés en cache. Une longue première phrase est coupée à sa première pause pour que la voix commence plus tôt.

**Clarté des voix** : `tts-server/clarte_auto.py` fait lire quatre répliques à chaque voix et les fait retranscrire par Whisper (openai/whisper-small, MIT) ; la part de mots bien compris est notée dans `voix_auto.json` (champ `clarte`). Une voix sous 80 % n'est plus attribuée, sauf si tu l'as bien notée dans l'atelier. Résultat : les voix Pocket et Piper siwis, jessica, pierre, gilles sont entre 82 et 96 % ; les 125 voix Piper MLS entre 0 et 77 % (mots avalés ou déformés), elles sont donc écartées. Les voix à léger accent sont activées par défaut, car elles sont parmi les plus claires. Compter environ 2 h pour 156 voix.

**Fiche de qualité des voix** : [docs/fiche_qualite_des_voix.md](docs/fiche_qualite_des_voix.md) réunit toutes les mesures (clarté, qualité, âge, sexe, hauteur, licence) des 156 voix, la règle de choix et la raison de chaque voix écartée. Elle se régénère avec `tts-server\.venv\Scripts\python.exe tts-server\fiche_voix.py` après une nouvelle mesure.

**Texte prononçable** : avant la voix, le texte est nettoyé. Les lettres étirées sont ramenées (« Deeeemandez » devient « Demandez », « Hmmm » devient « Hmm »), la ponctuation répétée et les symboles sont simplifiés, les rires deviennent « ha ha ha », les mots en capitales passent en minuscules et les nombres s'écrivent en lettres (« 5 reflets » devient « cinq reflets », « 2e » devient « deuxième »). Le code `#1` des textes du jeu est remplacé par le nom de ton personnage lu dans la bulle. Tests : `node prototype-ocr/tests/parole.test.js`.

**Jeu de test** : chaque nouvelle bulle lue est gardée en mémoire (image + texte de l'OCR). Le bouton « Exporter les bulles lues » télécharge un fichier JSON ; range-le dans `prototype-ocr/test/captures/`. Ce dossier est exclu de git : les captures restent sur ton PC.

## Une voix par personnage

- Pendant la surveillance, la page lit aussi le **nom du PNJ** dans le bandeau parchemin au-dessus de la bulle. Testé sur une capture de Draconiros à 100, 75, 60 et 50 % de la taille d'origine.
- Chaque PNJ rencontré entre dans un **registre** gardé dans le navigateur (rien à remplir). Les noms abîmés par l'OCR (« Draconiras ») sont rattachés au bon personnage.
- **Qui parle** : le PNJ est reconnu d'après son nom lu dans le bandeau, ou, si le nom est mal lu ou absent, d'après son message : le serveur garde un index local des 6 539 PNJ du jeu et de leurs 48 000 messages (`tts-server/cache/index_pnj.json`, construit une fois en quelques secondes).
- **Sexe** : il vient du lore quand celui-ci le dit explicitement (`prototype-ocr/personnages.json`, avec la citation), sinon des données du jeu.
- **Voix** : un PNJ dont le sexe est connu reçoit une voix de ce sexe ; s'il reste inconnu (créature, esprit), une voix prise parmi toutes. Chaque PNJ garde sa voix, différente de celle des autres si possible. Si le PNJ n'est pas reconnu du tout, une voix est tirée au hasard : elle reste la même pendant la conversation (bulles à moins de 45 s d'écart), puis une autre est tirée pour le suivant.
- Tests : `node prototype-ocr/tests/personnages.test.js`.

## Données du jeu pour choisir les voix

Plan complet : [docs/plan_choix_des_voix.md](docs/plan_choix_des_voix.md).

- Pour chaque bulle, le serveur local interroge les données du jeu publiées par DofusDB, puis garde les réponses en cache dans `tts-server/cache/` (hors git).
- **Fiche du PNJ** : sexe (champ `gender` du jeu, 275 accords sur 275 avec l'apparence des PNJ humanoïdes), nature (humanoïde, créature, esprit ou objet) et taille. Un nom mal lu (« Draconiras », « Tiarna ») retrouve quand même sa fiche.
- **Fiche de tous les PNJ dans la page** : `prototype-ocr/pnj.tsv` (5 935 noms, 46 Ko compressé, faite par `tts-server/fiche_pnj.py` depuis le cache du serveur) donne nom, sexe, nature, taille et âge sans DofusDB, même hors ligne ; recherche en moins de 1 ms, nom abîmé compris. Elle ne contient aucune réplique du jeu.
- **Texte exact** : le message du PNJ est retrouvé à partir de l'OCR, même avec des fautes, et lu tel quel. Si rien ne correspond assez, la page garde le texte de l'OCR.
- **Choix de la voix** : même sexe, voix grave pour un grand personnage (taille ≥ 150 %), voix différente de celle des autres PNJ si possible. Priorité pour le sexe : ton choix, puis le lore, puis le jeu.
- **Mesure** sur une vraie partie : exporte les bulles lues, range le fichier dans `prototype-ocr/test/captures/`, puis lance `tts-server\.venv\Scripts\python.exe tts-server\mesure.py`.
- DofusDB ne publie pas de conditions d'utilisation pour son API. Usage retenu : à la demande, avec cache et faible volume. Les textes appartiennent à Ankama. Dans la page en ligne, DofusDB ne sert plus qu'à retrouver le texte exact de la réplique, quand la connexion est là.

## Atelier d'écoute des voix

- Dans la page, ouvre « Atelier d'écoute des voix » (le serveur local doit tourner). Il présente une voix à la fois, avec la phrase de ton choix.
- Clavier : `Espace` écouter, `1` à `5` qualité (passe ensuite à la voix suivante), `F` femme, `H` homme, `J` jeune, `A` adulte, `V` âgé, `X` exclure, `←` `→` voix précédente ou suivante. Appuyer une seconde fois sur la même note l'efface.
- Filtres : voix « à noter », « sexe à confirmer », toutes, ou exclues.
- Les notes sont enregistrées dans `tts-server/voix_corrections.json` et servent tout de suite au choix des voix : une voix exclue ou notée 1 ou 2 n'est plus attribuée, les voix notées 4 ou 5 passent d'abord.

## Notes automatiques des voix

- `tts-server\.venv\Scripts\python.exe tts-server\notes_auto.py` note les 156 voix sans écoute (environ 7 min, ~750 Mo de modèles au premier lancement) et écrit `tts-server/voix_auto.json`.
- Qualité : UTMOS (utmos-pytorch, MIT) prédit une note d'écoute de 1 à 5. Les voix sous 2 ne sont plus attribuées, celles à 2,5 ou plus passent d'abord.
- Âge et sexe : modèle d'audEERING (wav2vec2, licence CC BY-NC-SA 4.0, usage non commercial). Le sexe est voté entre le corpus, le modèle et la hauteur ; il ne reste que 4 voix « à confirmer ».
- Côté PNJ, l'âge est repris du nom quand il le dit (« Vieux… », « Jeune… », « Grand-mère… »). Tes notes de l'atelier restent prioritaires.
- Case « Accepter les voix à léger accent étranger » (cochée par défaut) : les voix Pocket à accent sont mieux notées et bien plus claires que les voix Piper MLS ; sans elles, il ne reste que 5 voix assez claires.

## Raccourcis clavier

- Dans la page, sous les boutons de lecture : **Passer la phrase** et **Vider la file**. Clique sur « Choisir… », puis appuie sur la touche voulue, avec Ctrl, Alt ou Maj si tu veux.
- **Ils marchent aussi en jeu** quand le serveur local tourne. Le serveur les enregistre auprès de Windows (raccourcis globaux) et prévient la page à chaque appui. Sans serveur, ils ne marchent que lorsque la page est au premier plan.
- Une touche prise ainsi **n'arrive plus à Dofus** : choisis des touches que le jeu n'utilise pas (par exemple Pause, ou Ctrl + Alt + une lettre). Si un autre programme utilise déjà la touche, la page le signale.
- Quand la page est fermée, le serveur rend les touches au jeu en une dizaine de secondes. « Retirer les raccourcis » les rend tout de suite.

## Voix naturelle : serveur Pocket TTS (facultatif)

La page peut lire les dialogues avec **Pocket TTS** de Kyutai, plus naturel que les voix du navigateur. Il tourne sur ton PC, sur le processeur, sans connexion après le premier téléchargement du modèle.

Installation (une fois, depuis le dossier du projet) :

```powershell
py -3.12 -m venv tts-server\.venv
tts-server\.venv\Scripts\python.exe -m pip install -r tts-server\requirements.txt
```

Pour les notes automatiques des voix (facultatif) : `-r tts-server\requirements-notes.txt`.

Lancement manuel (inutile si le démarrage automatique est installé) :

```powershell
tts-server\.venv\Scripts\python.exe tts-server\server.py
```

Dans la page, choisis le moteur « Pocket TTS ». Si le serveur n'est pas lancé, la page utilise les voix du navigateur, et elle bascule toute seule dès que le serveur démarre.

- **27 voix sans compte** : `estelle` (la voix française) et les autres voix du catalogue de Pocket TTS. Elles sont anglaises, italiennes, espagnoles, etc. à l'origine, mais elles parlent français avec le modèle français. Choisis la voix des personnages et celle du narrateur dans la page. Par défaut, le narrateur garde la voix du navigateur.
- **Pour choisir à l'oreille** : `tts-server\.venv\Scripts\python.exe tts-server\echantillons.py` génère la même phrase avec chaque voix dans `tts-server/echantillons/`.
- **35 voix françaises libres en plus** (lecteurs du jeu de données CML-TTS, licence CC BY 4.0, via le dépôt de voix de Kyutai) : ce sont des enregistrements, il faut donc le modèle « avec clonage de voix ». Crée un compte sur Hugging Face, accepte les conditions sur https://huggingface.co/kyutai/pocket-tts, puis lance `tts-server\.venv\Scripts\hf.exe auth login`. Au démarrage suivant, le serveur les détecte et les ajoute (`fr-01` à `fr-35`).
- **129 voix Piper françaises** (moteur Piper, licence GPL-3.0 ; modèles de `rhasspy/piper-voices`) : 125 lecteurs Multilingual LibriSpeech (CC BY 4.0), Jessica et Pierre (UPMC, CC BY-SA 4.0), SIWIS (CC BY 4.0) et Gilles (CC0). Installation : `piper-tts` est dans `requirements.txt` ; place les fichiers `.onnx` et `.onnx.json` de `fr_FR-upmc-medium`, `fr_FR-siwis-medium` et `fr_FR-gilles-low` (l'installeur ne télécharge plus `fr_FR-mls-medium` : aucun de ses lecteurs n'atteint la clarté de 0,80 ; il reste pris en charge s'il est présent) (téléchargés depuis https://huggingface.co/rhasspy/piper-voices/tree/main/fr/fr_FR) dans `tts-server/piper-voices/`.
- **Fiches des voix** (`tts-server/voix_catalogue.json`, refaites par `catalogue.py`) : sexe, registre (grave, moyen ou aigu), langue d'origine et licence. Elles serviront à attribuer automatiquement une voix cohérente à chaque personnage. Le sexe vient des métadonnées du jeu de données quand elles existent, sinon de la hauteur mesurée ; les voix douteuses sont marquées « sexe à confirmer ».
- **Corriger une fiche après écoute** : crée `tts-server/voix_corrections.json`, par exemple `{"marius": {"sexe": "M"}, "piper-mls-27": {"exclue": true}}`. Tes corrections passent avant les fiches.
- **Ta propre voix** (avec le clonage activé) : dépose un fichier `.wav` dans `tts-server/voices/`. Uniquement ta voix, ou une voix sous licence libre : pas d'imitation d'une vraie personne sans son accord (règle de Pocket TTS).
- Option `--language french_24l` : meilleure qualité, mais plus lent.
- Test du serveur : `tts-server\.venv\Scripts\python.exe tts-server\test_server.py`

Crédits : Pocket TTS par [Kyutai](https://github.com/kyutai-labs/pocket-tts), code sous licence MIT, modèle sous licence CC BY 4.0. Voix : [kyutai/tts-voices](https://huggingface.co/kyutai/tts-voices) (licences par voix : CC0, CC BY 4.0 ; certaines, comme cosette ou jean, sont CC BY-NC 4.0, donc pour un usage non commercial seulement). Voix françaises CML-TTS : CC BY 4.0.

## Carte

Les icônes des Dofus (accueil, sommaire, bannières, schémas) sont les icônes officielles du jeu, affichées depuis DofusDB au chargement de la page : aucune image n'est copiée dans le projet, et hors ligne des œufs dessinés les remplacent.

Dix-sept chapitres sont illustrés par les images du jeu des personnages qu'ils racontent (Dark Vlad, les Cavaliers, Kabahal, Silvosse, Rathrosk, Tiama, Zuhul…), affichées de la même façon depuis DofusDB (`api.dofusdb.fr/img/monsters/{gfxId}.png`). La table `ART` de `sources/site/index.html` associe chaque image à une section. Une image qui ne charge pas est simplement retirée.

La section « Carte » affiche la vraie carte du Monde des Douze, chargée en tuiles depuis DofusDB (`api.dofusdb.fr/img/worlds/1/…`) : rien n'est copié dans le projet. Les 18 lieux du récit, dont la Source, sont placés d'après leurs coordonnées en jeu. Les tuiles détaillées se chargent en zoomant. Hors ligne, un message le signale et les lieux restent cliquables. La carte dessinée (`geo.py`, `geo_render.py`) ne sert plus qu'au livret PDF.
