<img src="logo-dofublage.png" alt="" width="140">

# Dofublage

Les dialogues des PNJ de Dofus, sans avoir à lire : le site lit les bulles du jeu à voix haute, avec une voix par
personnage.

**[Ouvrir le site](https://jossrenan.github.io/Dofus-Sylvestre/)** ·
[Le lore du Dofus Sylvestre](https://jossrenan.github.io/Dofus-Sylvestre/lore/) ·
[Discord](https://discord.gg/qsNAqHttsU)

Projet de fan, non officiel, sans lien avec Ankama.

## Utiliser

Sur ordinateur, rien à installer :

1. Ouvre Dofus, puis le [site](https://jossrenan.github.io/Dofus-Sylvestre/).
2. Clique sur « Surveiller la fenêtre Dofus » et choisis la fenêtre du jeu.
3. La première fois, la page télécharge les 14 voix (environ 85 Mo, une seule fois).
4. Parle à un PNJ.

Garde l'onglet ouvert et la fenêtre du jeu visible (non réduite).

## Comment ça marche

- La page regarde la fenêtre partagée et lit le texte de la bulle (Tesseract.js). L'image reste sur ton ordinateur.
- Elle reconnaît le PNJ et retrouve le texte exact de sa réplique dans les données du jeu, par
  [DofusDB](https://dofusdb.fr).
- La voix est fabriquée dans le navigateur, par un modèle [Piper](https://github.com/OHF-Voice/piper1-gpl) entraîné
  pour le projet.

Ce que la page garde et ce qu'elle envoie :
[À propos et confidentialité](https://jossrenan.github.io/Dofus-Sylvestre/a-propos/).

## Dans ce dépôt

Le site tel qu'il est en ligne : tout ce que ton navigateur charge est ici.

| Fichier ou dossier | Contenu |
| --- | --- |
| [`index.html`](index.html) | la page des voix |
| [`voix/`](voix) | le modèle de voix, le moteur et la prononciation |
| [`lore/`](lore) | le lore du Dofus Sylvestre |
| [`lib/`](lib) | les bibliothèques et les polices |

Le code est public pour que tu puisses voir comment ça marche. Pour le réutiliser, ou publier le site ailleurs,
demande-moi d'abord. Les voix et les bibliothèques gardent leur propre licence (voir les crédits).

## Un bug, une idée

Sur le [Discord](https://discord.gg/qsNAqHttsU), ou depuis la page des voix : « Signaler » et « Écrire un message ».

## Crédits

- Dofus, ses personnages, ses images et ses textes appartiennent à Ankama. Données du jeu : DofusDB.
- Voix : CML-TTS, Kyutai ; première version du modèle : SIWIS, VCTK. Détail et licences dans la [fiche du modèle](voix/MODEL_CARD.md).
- Bibliothèques et polices : [liste et licences](lib/LISEZ-MOI.md).
- Fait par Jojotora, joueur sur Draconiros, avec l'aide d'une IA (Claude) pour le code, les textes et l'entraînement
  des voix.
