# Overlay Dofus : lire les dialogues de quêtes à voix haute

Dec 14, 2026 · @RENAN

## Mon avis en bref

Le projet est faisable, sans toucher au jeu, à condition de lire l'écran comme le ferait un œil humain : capture de la zone de dialogue, reconnaissance du texte (OCR), puis synthèse vocale. C'est la seule voie qui reste dans ce qu'Ankama tolère ; lire la mémoire du jeu, ses fichiers ou ses paquets réseau ferait basculer l'outil dans l'interdit.

- **Le plus simple pour commencer : une page web, comme Tougli.** Une fenêtre flottante au-dessus du jeu (Document Picture-in-Picture), la capture d'écran du navigateur, un OCR dans la page et les voix naturelles de Microsoft Edge. Rien à installer, et c'est le format que tu connais déjà.
- **Avant de coder : tester un outil existant.** Plusieurs logiciels lisent déjà à voix haute le texte d'un jeu par OCR (OCR Translator, RSTGameTranslation, GameOCRTTS). Une heure de test te dira si l'expérience te plaît, et ce qui manque.
- **Le vrai défi n'est pas la voix, c'est l'OCR.** La police de Dofus, le fond des bulles, les noms propres (« Rathrosk », « Xélor ») et le texte qui défile mot à mot sont ce qui fera ou défera l'outil.
- **Le risque principal reste Ankama.** Le jeu n'autorise officiellement aucun logiciel tiers ; les overlays d'information sont tolérés en pratique, mais Ankama reste seul juge. Pas d'automatisation, jamais.

## Ce qu'Ankama autorise ou interdit

Les règles d'Ankama ne prévoient aucune autorisation pour les outils tiers ; en pratique, un overlay qui ne touche ni au jeu ni à ses fichiers est toléré, mais à tes risques.

| Ce que dit la règle | Source | Conséquence pour le projet |
| --- | --- | --- |
| Interdiction de créer ou d'utiliser un programme non distribué par Ankama qui modifie un compte, nuit aux serveurs ou aux intérêts d'Ankama (art. 5.2.10) | [CGU Dofus](https://www.dofus.com/fr/cgu) | L'outil ne doit rien changer au compte ni au jeu |
| Interdiction du reverse engineering, de la décompilation et de toute modification du client (art. 5.2.1) | [Terms of use](https://www.dofus.com/en/tou) | Pas de lecture de la mémoire, des fichiers ni des paquets réseau |
| Logiciel tiers « toléré UNIQUEMENT s'il ne modifie/n'interagit pas avec les fichiers du jeu ou le jeu en lui-même » ; les macros sont « strictement interdites » (équipe Dofus Rétro) | [Dofus Rétro sur X](https://x.com/DOFUSRetro_FR/status/2031323028072681799) | Lecture d'écran seulement, aucune touche ni clic envoyés au jeu |
| Bots, automatisation et auto-clic punis jusqu'au bannissement définitif | [Kohen Avocats](https://kohenavocats.com/dette-de-kamas-dofus-ankama-retour-achat-kamas-bots-sanction-recours/) | Jamais de « clic pour passer le dialogue » automatique |

**Ce que font les outils existants.**

- [Tougli](https://tougli.barbofus.com/) propose des guides de quêtes et un overlay Picture-in-Picture « directement sur le jeu », gratuit et sans inscription. Il affiche des informations, il ne lit rien dans le jeu.
- [Dofus Companion](https://dofuscompanion.com/faq) s'affiche par-dessus Dofus avec un raccourci (Alt+D). Il déclare ne lire ni la mémoire, ni les paquets réseau, et n'automatiser ni clavier ni souris. Il ne connaît aucun ban lié à un overlay d'information, tout en rappelant qu'Ankama reste seul juge.
- [Dofixed](https://dofixed.github.io/en/faq) dit rester en contact avec Ankama et a retiré une fonction qu'Ankama ne voulait pas.

La capture d'écran est une zone grise : elle ne touche pas au jeu, mais aucun texte d'Ankama ne l'autorise expressément. Si tu publies l'outil un jour, écrire au support d'Ankama pour décrire son fonctionnement est la meilleure protection.

## Comment l'outil fonctionne

L'outil suit une chaîne de six étapes, du raccourci clavier jusqu'à la voix, sans jamais envoyer quoi que ce soit au jeu.

1. **Déclencheur.** Tu appuies sur un raccourci (ou l'outil surveille la zone de dialogue et réagit quand l'image change). Un mode manuel d'abord : c'est plus fiable et ça évite les lectures en boucle.
2. **Capture.** L'outil prend une image de la seule zone de la bulle de dialogue, que tu as délimitée une fois pour toutes. Dans une page web, c'est le partage d'écran du navigateur (getDisplayMedia), que tu autorises sur la fenêtre de Dofus.
3. **Préparation de l'image.** Agrandir ×2, passer en niveaux de gris, augmenter le contraste : l'OCR lit beaucoup mieux un texte noir sur fond clair.
4. **OCR.** Le texte est reconnu en français.
5. **Nettoyage.** Recoller les lignes coupées, corriger les noms propres grâce à un petit dictionnaire du lore (Xélor, Ouginak, Dark Vlad…), retirer les boutons de réponse, et ignorer un texte déjà lu.
6. **Voix.** Le texte est découpé en phrases et lu une à une ; l'overlay affiche le texte, avec des boutons pause, relire et passer.

Le nom du personnage qui parle peut choisir la voix : une voix pour les PNJ masculins, une autre pour les féminins, une troisième pour le narrateur.

## Choix techniques comparés

Pour un premier outil personnel, je recommande la version web avec les voix d'Edge ; une application de bureau ne devient utile que si la page web montre ses limites.

**La fenêtre au-dessus du jeu**

| Option | Comment | Pour | Contre |
| --- | --- | --- | --- |
| Page web en Picture-in-Picture (recommandé) | [Document Picture-in-Picture](https://developer.chrome.com/docs/web-platform/document-picture-in-picture) : une fenêtre toujours au premier plan, avec n'importe quel HTML | Rien à installer, même format que Tougli | Chrome et Edge 116+, Firefox 151 ; pas Safari ; la fenêtre ne peut pas être transparente ni laisser passer les clics |
| Application de bureau (Tauri ou Electron) | Fenêtre transparente, toujours devant, raccourci clavier global | Overlay discret, OCR et voix hors ligne possibles | À installer, à signer (Windows SmartScreen bloque les apps non signées) |
| Extension de navigateur | Ne voit que les onglets du navigateur | Aucun | Ne peut pas lire la fenêtre de Dofus seule : la page web suffit |

Dofus doit tourner en « fenêtre sans bord » : en plein écran exclusif, Windows masque les overlays.

**La lecture du texte (OCR)**

| Option | Où elle tourne | Pour | Contre |
| --- | --- | --- | --- |
| [Tesseract.js](https://addons.mozilla.org/fr/firefox/addon/ocr-image-reader) | Dans la page web, hors ligne | Gratuit, français disponible | Lent, sensible aux polices stylisées |
| [Windows OCR](https://learn.microsoft.com/uwp/api/windows.media.ocr) | Application Windows | Rapide, bon en français | Réservé aux apps de bureau avec identité de paquet |
| PaddleOCR ou RapidOCR | Application de bureau | Très précis, utilisé par [RSTGameTranslation](https://github.com/thanhkeke97/RSTGameTranslation) | Plus lourd à intégrer |
| OCR par IA (Gemini, Claude) | En ligne | Comprend le contexte, corrige les noms propres | Payant à l'usage, envoie des captures en ligne |

**La voix française**

| Option | Qualité | Coût | Hors ligne | Remarque |
| --- | --- | --- | --- | --- |
| [Voix naturelles d'Edge](https://readium.org/speech/docs/VoicesAndFiltering.html) via la Web Speech API (« Microsoft Denise Online (Natural) ») | Très bonne | Gratuit | Non | Dans Edge seulement ; couper le texte en phrases, car les voix « Natural » plantent au-delà de 14 s ([Readium](https://readium.org/speech/docs/WebSpeech.html)) |
| [Piper](https://huggingface.co/Trelis/piper-fr-fr-siwis-medium) (fr\_FR-siwis-medium, fr\_FR-mls-medium) | Correcte | Gratuit | Oui | Tourne sur un processeur ordinaire ; seules ces deux voix françaises sont permises en usage commercial (CC BY 4.0, avec crédit) |
| [edge-tts](https://github.com/UseVoice/FrenchTTS) en Python | Très bonne | Gratuit | Non | Passe par un service non officiel de Microsoft, qui peut changer sans préavis |
| ElevenLabs ou Azure Speech | Excellente, voix expressives | Payant | Non | Utile seulement pour donner une voix par personnage |

## Plan par étapes

Chaque étape produit quelque chose d'utilisable ; tu peux t'arrêter à n'importe laquelle.

| Étape | But | Ce que tu obtiens | Durée estimée |
| --- | --- | --- | --- |
| 0. Tester l'existant | Essayer OCR Translator (mode « lire le texte d'origine ») ou RSTGameTranslation sur une quête | Savoir si la lecture à voix haute te plaît vraiment | 1 h |
| 1. Prototype voix | Une page web : tu colles un texte, Edge le lit avec Denise | Choix de la voix, de la vitesse, du découpage en phrases | 1 soirée |
| 2. Prototype OCR | Capture d'une fenêtre + Tesseract.js sur des captures de dialogues Dofus | Mesure du taux d'erreur sur la vraie police du jeu | 1 à 2 soirées |
| 3. Chaîne complète | Raccourci → capture de la zone → OCR → nettoyage → voix | Un outil qui marche pour toi | 1 week-end |
| 4. Overlay | Fenêtre Picture-in-Picture avec texte, pause, relire, réglages | L'équivalent « Tougli » pour l'audio | 1 week-end |
| 5. Confort | Dictionnaire du lore, voix par personnage, historique des dialogues lus | Lecture fluide et fidèle | Au fil de l'eau |
| 6. Si la page web ne suffit pas | Passage en application Tauri : Windows OCR ou PaddleOCR, Piper hors ligne | Plus rapide, hors ligne, overlay transparent | 1 à 2 semaines |

Un conseil pour l'étape 2 : constitue un petit jeu de 30 captures de dialogues variés (bulles longues, noms propres, texte en italique). Tu t'en serviras pour comparer les moteurs OCR objectivement.

## Ce qu'il faut avoir

**Pour la version web (étapes 1 à 5)**

- Un PC Windows avec Dofus en mode « fenêtre sans bord ».
- Microsoft Edge, pour ses voix françaises naturelles (Denise, Eloise, Henri…) ; une connexion Internet est nécessaire pour ces voix.
- Un éditeur de code (VS Code) et des bases de HTML et JavaScript.
- La bibliothèque Tesseract.js avec le modèle français.
- Un hébergement gratuit (GitHub Pages ou Netlify) : la capture d'écran du navigateur exige une page en HTTPS.

**En plus pour la version application (étape 6)**

- Rust et Tauri, ou Node.js et Electron.
- Un moteur OCR local : Windows OCR (intégré à Windows 10 et 11) ou PaddleOCR.
- Piper et une voix française (fr\_FR-siwis-medium, environ 63 Mo).
- Un certificat de signature si tu distribues l'app, sinon Windows SmartScreen effraiera les utilisateurs.

**Pour l'aide à la lecture**

- Une liste des noms propres du lore. Le livret du Dofus Sylvestre et son index en fournissent déjà une bonne base.

## Points d'attention

- **Jamais d'automatisation.** Pas de clic automatique pour passer au dialogue suivant, pas de touche envoyée au jeu. C'est la ligne rouge qui ferait passer l'outil de « overlay » à « macro ».
- **Ne pas lire les fichiers du jeu.** Même si les textes de quêtes existent dans les données du client, les extraire relève du reverse engineering interdit.
- **La qualité de l'OCR décide de tout.** Une voix parfaite qui lit « Xel0r » gâche l'immersion. Le dictionnaire de noms propres est indispensable.
- **Le texte qui s'écrit lettre par lettre.** Attends que la bulle soit complète (image stable pendant 300 ms) avant de lancer l'OCR.
- **Les mises à jour du jeu.** Une nouvelle interface déplace ou change la bulle : prévois de pouvoir redélimiter la zone en un clic.
- **Voix en ligne et vie privée.** Les voix naturelles d'Edge envoient le texte à Microsoft. Pour des dialogues de quêtes, c'est sans enjeu, mais ça coupe l'outil sans Internet.
- **Licences si tu publies.** Pour Piper, seules les voix siwis et mls sont utilisables commercialement, avec crédit. L'outil edge-tts n'est pas une API officielle.
- **Nom et image.** N'utilise ni le logo ni le nom « Dofus » dans le nom de l'outil sans accord d'Ankama ; « … pour Dofus » est l'usage courant des outils de fans.
- **Multi-comptes et performances.** Une capture en continu consomme du processeur ; le mode raccourci reste le plus léger.

**Idées pour plus tard** : un historique des dialogues lus, une recherche dans ce journal, et un lien vers le chapitre du livret quand un nom du lore apparaît.

## Sources

- [CGU Dofus](https://www.dofus.com/fr/cgu) et [Terms of use](https://www.dofus.com/en/tou)
- [Forum Dofus : programmes tiers et ban](https://www.dofus.com/fr/forum/1103-discussions-generales/2019168-question-sujet-utilisation-programmes-tiers-ban)
- [Kohen Avocats sur les sanctions Ankama](https://kohenavocats.com/dette-de-kamas-dofus-ankama-retour-achat-kamas-bots-sanction-recours/)
- [Tougli](https://tougli.barbofus.com/), [Dofus Companion FAQ](https://dofuscompanion.com/faq)
- [Document Picture-in-Picture (Chrome)](https://developer.chrome.com/docs/web-platform/document-picture-in-picture), [Screen Capture API (MDN)](https://developer.mozilla.org/docs/Web/API/Screen_Capture_API)
- [Windows.Media.Ocr](https://learn.microsoft.com/uwp/api/windows.media.ocr)
- [Voix Web Speech et limites (Readium)](https://readium.org/speech/docs/WebSpeech.html)
- [Piper fr\_FR-siwis-medium](https://huggingface.co/Trelis/piper-fr-fr-siwis-medium), [voix Piper françaises et licences](https://bestllmfor.com/guide/piper-tts-voix-francaises-entrainement/)
- Outils existants : [OCR Translator](https://github.com/tomkam1702/OCR-Translator), [RSTGameTranslation](https://github.com/thanhkeke97/RSTGameTranslation), [GameOCRTTS](https://github.com/MrFlapstaart/GameOCRTTS), [OCRElevenLabs](https://github.com/Xian55/OCRElevenLabs)
