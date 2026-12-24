# Relais des retours

Ce dossier contient un petit programme, le **relais**, qui permet aux joueurs de t'envoyer depuis la page des voix,
sans compte :

- **« Signaler »** : une réplique mal prononcée (le texte de la bulle, le texte envoyé à la voix, le mot, un commentaire) ;
- **« Envoyer le signalement »** (après « Bulle non lue ») : le nom du PNJ, sa position, un commentaire, et
  l'image du jeu **seulement si le joueur coche la case** ;
- **« Écrire un message »** : un message libre, avec le navigateur (nom, version, système) et la ligne d'état de
  la page **seulement si le joueur laisse la case cochée** (la fenêtre lui montre exactement ce qui sera joint).
  Le lien « Écris-moi un message » du lore ouvre cette fenêtre sur la page des voix.

Le relais tourne chez Cloudflare (offre gratuite, « Workers ») et ajoute chaque signalement ou message à un fichier
d'un **dépôt GitHub privé, à part** : `Dofus-Sylvestre-retours`. Pas dans le dépôt du site, pour trois raisons :

- l'image du jeu peut montrer le pseudo et le chat **d'autres joueurs** : elle ne doit pas être publique ;
- un texte publié dans un dépôt public reste dans son historique même effacé ;
- le jeton GitHub du relais ne donne accès qu'à ce dépôt privé : même volé, il ne peut pas toucher au site.

Pourquoi un relais : la page est un site statique, elle ne peut pas écrire dans un dépôt elle-même, et le jeton
GitHub ne doit jamais être dans la page (tout le monde pourrait le lire). Il reste donc chez Cloudflare, en secret.

| Fichier | Rôle |
| --- | --- |
| `worker.js` | le programme du relais |
| `wrangler.toml` | ses réglages (nom, dépôt, branche, adresse du site) ; **aucun secret dedans** |
| `test-worker.mjs` | essais sans réseau : `node relais/test-worker.mjs` (GitHub et Cloudflare sont simulés) |

Tant que la constante `RELAIS` de la page est vide, rien de tout ça n'est utilisé : les boutons d'envoi et
« Écrire un message » sont cachés, le lore n'a pas de bandeau de contact, et la page marche comme avant
(« Copier les répliques » reste là).

---

## Mise en place, pas à pas (une seule fois, environ 25 minutes)

Règle d'or : **le jeton GitHub ne se colle qu'à un seul endroit, dans Cloudflare** (étape 5). Jamais dans un
fichier, jamais dans un message, jamais dans la page.

### 1. Créer le dépôt privé des retours

1. Sur GitHub : **+** en haut à droite → **New repository**.
2. **Repository name** : `Dofus-Sylvestre-retours` ; coche **Private** ; coche **Add a README file** (le dépôt
   doit avoir un premier commit) → **Create repository**.

Vérifie au passage que la double authentification est active sur ton compte GitHub (**Settings** → **Password
and authentication**).

### 2. Créer le compte Cloudflare

1. Va sur <https://dash.cloudflare.com/sign-up> et crée un compte gratuit (adresse e-mail + mot de passe).
2. Confirme ton adresse e-mail, puis **active la double authentification** (photo en haut à droite →
   **Profil** → **Authentification** → **Authentification à deux facteurs**). Quiconque entre dans ce compte peut
   écrire dans le dépôt des retours.
3. Dans le menu de gauche, ouvre **Workers et Pages** (« Workers & Pages »). Cloudflare te demande de choisir un
   sous-domaine `xxx.workers.dev` : prends ce que tu veux. Il fera partie de l'adresse du relais.

### 3. Créer l'espace des compteurs (limite d'envois)

Le relais limite les envois, signalements et messages confondus : **10 par heure et par connexion**, **200 par
jour en tout**, dont **30 images**. Il les compte dans un petit espace de stockage Cloudflare appelé « KV ».
**Sans lui, le relais refuse tout.** Il n'y met jamais l'adresse IP : seulement une empreinte calculée avec un
code secret tiré au hasard chaque jour, qui s'efface toute seule au bout d'une heure (le code secret, au bout de
deux jours).

1. Menu de gauche : **Stockage et bases de données** → **KV** (« Workers KV »).
2. **Créer** (« Create a namespace »), nom : `LIMITES`. Valide.
3. Note l'**ID** affiché (une longue suite de chiffres et de lettres) : il sert à l'étape 4, méthode B.

### 4. Mettre le relais en ligne

Deux méthodes, au choix. La A ne demande rien d'installer.

#### Méthode A : en copiant-collant dans le tableau de bord (la plus simple)

1. **Workers et Pages** → **Créer** → **Créer un Worker** (modèle « Hello World »).
2. Nom : `retours-voix-pnj`. Clique sur **Déployer**.
3. Clique sur **Modifier le code**. Efface tout le code affiché, colle **tout** le contenu de `relais/worker.js`,
   puis **Déployer**.
4. Reviens sur la page du Worker → onglet **Paramètres** (« Settings ») → **Variables et secrets** → **Ajouter** :
   - type **Texte** : `REPO` = `jossrenan/Dofus-Sylvestre-retours`
   - type **Texte** : `BRANCH` = `main`
   - type **Texte** : `ORIGINE` = `https://jossrenan.github.io` (sans barre `/` à la fin)
   - le secret `GITHUB_TOKEN` s'ajoute à l'étape 5.
5. Toujours dans **Paramètres** → **Liaisons** (« Bindings ») → **Ajouter** → **Espace de noms KV** :
   nom de la variable `LIMITES`, espace `LIMITES` (celui de l'étape 3). Enregistre.
6. Toujours dans **Paramètres** → **Observabilité** (« Observability ») : **Workers Logs** doit être
   **désactivé** (les journaux d'appels contiendraient l'adresse IP des joueurs).

#### Méthode B : avec l'outil `wrangler` (si tu préfères la ligne de commande)

Il faut Node.js (version LTS, <https://nodejs.org>). Dans un terminal, depuis le dossier du dépôt :

```
cd relais
npx wrangler login
npx wrangler kv namespace create LIMITES
```

La dernière commande affiche un `id` : colle-le dans `wrangler.toml` à la place de
`A_REMPLACER_PAR_L_ID_DE_L_ESPACE_KV` (si tu as déjà créé l'espace à l'étape 3, prends son ID). Puis :

```
npx wrangler deploy
```

Les variables `REPO`, `BRANCH` et `ORIGINE` sont déjà dans `wrangler.toml`, et les journaux d'appels y sont
désactivés. Les fichiers locaux de wrangler (`relais/.wrangler/`, `relais/.dev.vars`) sont ignorés par git.

### 5. Créer le jeton GitHub (accès limité au dépôt privé) et le donner au relais

1. Sur GitHub : ta photo en haut à droite → **Settings** → tout en bas **Developer settings** →
   **Personal access tokens** → **Fine-grained tokens** → **Generate new token**.
2. Remplis :
   - **Token name** : `relais des retours` ;
   - **Expiration** : la plus longue proposée (1 an au plus) ; note la date, il faudra le refaire à ce moment-là ;
   - **Resource owner** : ton compte (`jossrenan`) ;
   - **Repository access** : **Only select repositories** → choisis **Dofus-Sylvestre-retours**, et **rien
     d'autre** (surtout pas Dofus-Sylvestre) ;
   - **Permissions** → **Repository permissions** → **Contents** : **Read and write**. Ne touche à rien d'autre
     (« Metadata : Read-only » s'ajoute tout seul, c'est normal).
3. **Generate token**. GitHub l'affiche **une seule fois** : copie-le.
4. Colle-le directement dans Cloudflare, sans le noter ailleurs :
   - méthode A : page du Worker → **Paramètres** → **Variables et secrets** → **Ajouter** → type **Secret**,
     nom `GITHUB_TOKEN`, valeur : le jeton → **Déployer** ;
   - méthode B : `npx wrangler secret put GITHUB_TOKEN` (depuis `relais/`), puis colle le jeton quand il le demande.

Ce jeton peut lire, modifier et effacer les fichiers du dépôt des retours, et rien d'autre : ni le site, ni tes
autres dépôts, ni ton compte. Garde-le seulement dans Cloudflare.

### 6. Récupérer l'adresse du relais

Sur la page du Worker, l'adresse est affichée en haut, de la forme
`https://retours-voix-pnj.TON-SOUS-DOMAINE.workers.dev`.

### 7. Essayer le relais avant de toucher à la page

Remplace l'adresse par la tienne. Dans **Git Bash** :

```
curl -i -X POST "https://retours-voix-pnj.TON-SOUS-DOMAINE.workers.dev/replique" \
  -H "Origin: https://jossrenan.github.io" -H "Content-Type: application/json" \
  --data '{"repliques":[{"bulle":"Essai","pnj":"Essai","lu":"Essai"}],"choix":0,"commentaire":"essai du relais"}'
```

Ou dans **PowerShell** :

```
Invoke-RestMethod -Method Post -Uri "https://retours-voix-pnj.TON-SOUS-DOMAINE.workers.dev/replique" -Headers @{ Origin = "https://jossrenan.github.io" } -ContentType "application/json" -Body '{"repliques":[{"bulle":"Essai","pnj":"Essai","lu":"Essai"}],"choix":0,"commentaire":"essai du relais"}'
```

Réponse attendue : `{"ok":true}`, et un fichier `repliques-AAAA-MM.txt` (année et mois en cours) apparaît dans le
dépôt des retours (commit « Retour : prononciation signalée », par « Relais des retours »). Tu peux ensuite
effacer ce bloc d'essai.

Si la réponse est une erreur :

| Message | Cause probable |
| --- | --- |
| `Relais mal configuré.` | il manque `GITHUB_TOKEN` ou `REPO` (étapes 4 et 5) |
| `Relais mal configuré (espace LIMITES manquant).` | liaison KV `LIMITES` absente ou mal nommée (étape 4) |
| `Relais mal configuré (jeton GitHub refusé).` | jeton mal collé, expiré, ou sans « Contents : Read and write » |
| `Relais mal configuré (dépôt introuvable).` | `REPO` mal écrit, jeton limité à un autre dépôt, ou dépôt sans premier commit (README) |
| `Origine non autorisée.` | `ORIGINE` différente de `https://jossrenan.github.io`, ou en-tête `Origin` oublié dans l'essai |
| `Relais saturé : réessaie plus tard.` | espace KV en panne ou quota gratuit du jour dépassé |

### 8. Brancher la page

Dans `prototype-ocr/index.html`, cherche `const RELAIS = ""` et mets l'adresse du relais entre les guillemets :

```
const RELAIS = "https://retours-voix-pnj.TON-SOUS-DOMAINE.workers.dev";
```

Les boutons « Signaler » et « Envoyer le signalement », ainsi que le lien « Écrire un message » (FAQ et bas de
la page), apparaissent alors sur le site en ligne (jamais en local), avec quelques mots de plus dans la FAQ et
dans « Sécurité ». Le lore en ligne affiche en bas « Écris-moi un message » : la construction du site l'ajoute
seulement quand `RELAIS` est rempli (jamais dans le fichier autonome du lore). Le site est republié comme
d'habitude, quand tu le décides. Le relais n'écrit jamais dans le dépôt du site : il ne peut ni le modifier ni
lancer sa publication.

---

## Lire les retours

Récupère le dépôt privé à côté de celui du site (une fois) :

```
git clone https://github.com/jossrenan/Dofus-Sylvestre-retours
```

puis `git pull` dans ce dossier pour avoir les nouveaux. Tu peux aussi les lire directement sur GitHub.

| Fichier | Contenu |
| --- | --- |
| `repliques-AAAA-MM.txt` | prononciations à corriger (bouton « Signaler »), un fichier par mois |
| `bulles-AAAA-MM.txt` | bulles de dialogue non repérées (bouton « Envoyer le signalement »), un fichier par mois |
| `messages-AAAA-MM.txt` | messages libres (« Écrire un message »), un fichier par mois |
| `images/*.jpg` | images du jeu jointes à un signalement de bulle, seulement quand le joueur a coché la case |

Un bloc par envoi, le plus récent en bas, les blocs séparés par une ligne vide. Chaque champ tient sur une
seule ligne ; « — » veut dire « non rempli ». Les heures sont en temps universel (UTC : une heure de moins que
l'heure de Paris en hiver, deux en été).

```
Date : 2026-12-23 20:41 UTC
Type : prononciation
PNJ : Otomaï
Bulle : « Le texte de la bulle, tel que le jeu l'affiche. »
Lu : « Le texte vraiment envoyé à la voix, après le dictionnaire de prononciation. »
Mot : Otomaï
Commentaire : —
```

Comparer « Bulle » et « Lu » dit tout de suite d'où vient le souci : si « Lu » est faux, c'est le dictionnaire de
prononciation (`prototype-ocr/voix/prononciation.js`) ; si « Lu » est juste mais sonne mal, c'est la voix.
Un signalement fait depuis la fenêtre flottante n'a ni mot ni commentaire : c'est la réplique entendue à ce moment-là.

```
Date : 2026-12-23 20:45 UTC
Type : bulle non repérée
PNJ : Gardien du temple
Position : [4,-18]
Commentaire : la bulle s'affiche en bas de l'écran
Image : images/2026-12-23T20-45-12Z-3fa9c1.jpg
```

Les images font au plus 1280 pixels de large et 400 Ko. Elles peuvent montrer le pseudo et le chat de joueurs :
ne les recopie pas dans le dépôt du site ni ailleurs en public. Une fois un retour traité, tu peux effacer son
bloc ou l'image : le relais relit toujours le fichier avant d'ajouter le suivant. Les répliques peuvent aussi
contenir le pseudo du joueur (quand un PNJ l'appelle par son nom).

```
Date : 2026-12-24 18:02 UTC
Type : message
Page : voix
Navigateur : Chrome 131, Windows
État : Surveillance active : aucune bulle détectée.
Message : « La voix s'arrête au milieu des longues bulles. »
```

« Navigateur » et « État » (la ligne d'état de la page au moment de l'envoi) valent « — » quand le joueur a
décoché la case. « Page » vaut `voix` (le lien du lore ouvre la fenêtre sur la page des voix) ; une autre valeur
que `voix` ou `lore` est notée « — », sans refuser le message. Les retours à la ligne du message deviennent des
espaces. Un message peut contenir le pseudo ou un contact du joueur : ne le recopie pas en public.

---

## Couper le relais

- **Tout arrêter tout de suite** : sur GitHub, **Settings** → **Developer settings** → **Fine-grained tokens** →
  `relais des retours` → **Delete**. Le relais ne peut plus rien écrire (les joueurs voient « Relais mal
  configuré »).
- **Le mettre en pause** : dans Cloudflare, page du Worker → **Paramètres** → **Domaines et itinéraires** →
  désactive l'adresse `workers.dev`. Ou supprime le Worker.
- **Cacher les boutons** (et « Écrire un message », bandeau du lore compris) : remets `const RELAIS = ""` dans la
  page et republie le site.
- **Jeton expiré** (au bout d'un an au plus) : refais l'étape 5 ; rien d'autre à changer.

## Limites et coûts

- Offre gratuite de Cloudflare : 100 000 appels par jour pour le Worker, 1 000 écritures par jour dans KV (chaque
  envoi en fait deux ou trois, d'où la limite de 200 par jour). Variables texte facultatives pour changer les
  limites : `LIMITE_HEURE` (par défaut 10), `LIMITE_JOUR` (200), `LIMITE_IMAGES_JOUR` (30) ; `0` bloque tout.
- Les limites sont approximatives (KV met jusqu'à une minute à se mettre à jour d'un centre de données à l'autre).
  Quelqu'un de décidé peut épuiser la limite du jour : les vrais joueurs ne peuvent alors plus rien envoyer
  jusqu'au lendemain. C'est le prix d'un envoi sans compte ; rien n'est perdu ni exposé pour autant.
- Taille : commentaire de 500 caractères au plus, message 2000, nom de PNJ 80, image JPEG de 400 Ko au plus (la
  page la réduit avant l'envoi). Les caractères invisibles sont retirés, et chaque champ tient sur une ligne.
- Un champ caché (« pot de miel ») piège les robots qui remplissent tout : ils reçoivent un faux « ok » et rien
  n'est écrit.
- Le relais ne garde jamais l'adresse IP et ne lit pas le navigateur (« user agent ») de l'appel. Il écrit
  seulement ce que la page envoie, et la page le montre au joueur avant l'envoi : ce qu'il a écrit ou choisi, et,
  pour un message, son navigateur (nom, version, système) et la ligne d'état de la page s'il a laissé la case
  cochée. Cloudflare voit l'adresse IP de chaque appel, comme tout hébergeur ; les journaux d'appels du Worker sont
  désactivés (étape 4).
