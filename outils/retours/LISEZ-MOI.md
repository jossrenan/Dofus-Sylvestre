# Tri des retours

`trier.mjs` lit les retours que le relais (`relais/worker.js`) écrit dans le dépôt privé, et en fait un rapport.
Il lit seulement : rien n'est modifié ni supprimé dans le dépôt.

## Commandes (depuis la racine du projet)

    node outils/retours/trier.mjs

Lit `jossrenan/Dofus-Sylvestre-retours` (branche `main`) avec ton `gh` (GitHub CLI). La première fois : `gh auth login`.

    node outils/retours/trier.mjs --dossier chemin/vers/les/retours

Sans GitHub : un dossier contenant les fichiers `repliques-AAAA-MM.txt`, `bulles-AAAA-MM.txt`,
`messages-AAAA-MM.txt` et `images/` (par exemple un clone du dépôt).

    node outils/retours/test-trier.mjs

Essais avec des retours inventés.

Options : `--depot compte/nom`, `--branche nom`, `--tout` (retrier aussi ce qui l'a déjà été),
`--sans-phonemes` (plus rapide), `--cache dossier` (essais ; jamais un dossier suivi par git).

## Ce qui est écrit (sous `tts-server/cache/`, ignoré par git)

- `retours/tri-AAAA-MM-JJ.md` : le rapport (`-2`, `-3`… si tu relances le même jour) ;
  - prononciations groupées par mot : nombre, phrases, texte envoyé à la voix aujourd'hui, phonèmes espeak,
    ligne « Proposition » à remplir ; « Déjà au dictionnaire » si le mot a déjà une entrée dans `MOTS` ;
  - bulles non lues ; messages (les plus récents en tête) ; blocs illisibles.
- `retours/etat.json` : ce qui a déjà été trié (le supprimer fait tout revenir).
- `banc-bulles/joueurs/` : les images des bulles, et `attendu.json`. Le champ `texte` est laissé vide (le
  relais ne connaît pas le texte de la bulle) : complète-le d'après l'image. Il n'est jamais réécrit.

S'il n'y a rien de nouveau, aucun rapport n'est écrit. Les phonèmes demandent `tts-server/.venv` (piper) ;
sans lui, le rapport est fait quand même.

Les textes viennent de joueurs inconnus, et les images peuvent montrer leur pseudo ou leur chat : ne les
publie pas, ne les ajoute pas à git.
