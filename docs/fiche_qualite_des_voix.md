# Fiche de qualité des voix

Toutes les mesures faites sur les voix du projet, et la règle qui décide lesquelles sont données aux PNJ.
Fichier généré par `tts-server/fiche_voix.py` à partir des données du dépôt : ne pas le modifier à la main,
relancer le script après une nouvelle mesure.

## En bref

- **156 voix mesurées** : Pocket TTS (voix du catalogue Kyutai) et Piper (modèles français de rhasspy/piper-voices).
- **26 voix retenues** (11 femmes, 15 hommes) : 5 françaises et 21 à léger accent étranger.
- **130 voix écartées**, avec la raison pour chacune (tableau en bas).

## Comment les voix ont été mesurées

| Mesure | Outil | Ce qu'elle dit | Script |
|---|---|---|---|
| **Clarté** (0 à 1) | Whisper small (OpenAI, MIT) retranscrit 4 répliques typiques de PNJ dites par la voix ; on compte les mots perdus ou déformés | Si la voix avale ou change des mots. 1 = tout compris | `clarte_auto.py` |
| **Qualité** (1 à 5) | UTMOS, note de naturel prédite par un modèle | Si le son est naturel ou robotique. Ne voit pas les mots déformés | `notes_auto.py` |
| **Âge, sexe estimés** | modèle wav2vec2 âge/sexe, voté avec le corpus et la hauteur | Âge apparent ; sexe « sûr » seulement si les indices concordent | `notes_auto.py` |
| **Hauteur** (Hz) | hauteur médiane de la voix | Registre grave, moyen ou aigu ; sexe quand le corpus ne le donne pas | `catalogue.py` |

Répliques de test (`clarte_auto.py`) : la phrase longue de l'Astrubien parano (« Tu savais que le zaap d'Astrub… »),
« La milice ne fait rien… », « Grâce à mes binocles spéciales… » et « Ramène-moi trois plumes de Tofu… ».
Les noms propres du jeu (zaap, Crocodailles, Tofu) coûtent un peu à toutes les voix : la clarté se compare entre voix.

## Règle « voix retenue »

Identique à la page (`usableVoice` dans `prototype-ocr/index.html`). Une voix est donnée aux PNJ si :

1. elle n'est pas exclue à l'écoute ;
2. sa qualité est d'au moins 2 (ou ta note d'écoute, si tu en as donné une, est au-dessus de 2) ;
3. sa **clarté est d'au moins 0,80** : à 0,72, sept voix limites passaient (cinq lecteurs MLS, Fantine, George)
   et faisaient buter le texte, par exemple sur l'Astrubien parano ;
4. son sexe est connu et sûr.

Les voix à accent étranger sont proposées si la case « accents » est cochée (réglage par défaut).

Les niveaux Piper « low », « medium » et « high » ne sont **pas** des notes de qualité : ils disent la taille du modèle
et la finesse du son (16 kHz pour low, 22 kHz pour medium et high). Seules la clarté et la qualité mesurées comptent.

## Les 26 voix retenues

| Voix | Moteur | Langue | Sexe | Registre | Âge | Hauteur | Qualité | Clarté | Licence |
|---|---|---|---|---|---|---|---|---|---|
| `javert` | pocket | anglais | M | grave | âgé | 78 Hz | 2.12 | 0.964 | CC0 |
| `piper-jessica` | piper | français | F | aigu | adulte | 230 Hz | 2.58 | 0.957 | CC BY-SA 4.0 (UPMC) |
| `piper-siwis` | piper | français | F | moyen | adulte | 197 Hz | 3.49 | 0.948 | CC BY 4.0 (SIWIS) |
| `alba` | pocket | anglais | M | moyen | adulte | 113 Hz | 3.14 | 0.946 | voir kyutai/tts-voices |
| `rafael` | pocket | portugais | M | aigu | adulte | 136 Hz | 3.42 | 0.946 | voir kyutai/tts-voices |
| `giovanni` | pocket | italien | M | grave | adulte | 102 Hz | 3.66 | 0.932 | voir kyutai/tts-voices |
| `estelle` | pocket | français | F | aigu | jeune | 229 Hz | 2.79 | 0.921 | voir kyutai/tts-voices |
| `lola` | pocket | espagnol | F | moyen | jeune | 211 Hz | 3.60 | 0.919 | voir kyutai/tts-voices |
| `piper-pierre` | piper | français | M | moyen | adulte | 131 Hz | 2.57 | 0.914 | CC BY-SA 4.0 (UPMC) |
| `charles` | pocket | anglais | M | grave | adulte | 79 Hz | 3.39 | 0.913 | CC BY 4.0 |
| `jane` | pocket | anglais | F | moyen | jeune | 202 Hz | 3.52 | 0.901 | CC BY 4.0 |
| `mary` | pocket | anglais | F | moyen | adulte | 186 Hz | 3.75 | 0.895 | CC BY 4.0 |
| `jean` | pocket | anglais | M | grave | adulte | 95 Hz | 3.40 | 0.890 | CC BY-NC 4.0 (non commercial) |
| `peter_yearsley` | pocket | anglais | M | grave | adulte | 88 Hz | 3.54 | 0.889 | voir kyutai/tts-voices |
| `bill_boerst` | pocket | anglais | M | moyen | adulte | 115 Hz | 3.68 | 0.888 | voir kyutai/tts-voices |
| `michael` | pocket | anglais | M | grave | adulte | 89 Hz | 3.79 | 0.887 | CC BY 4.0 |
| `eve` | pocket | anglais | F | moyen | jeune | 195 Hz | 3.50 | 0.884 | CC BY 4.0 |
| `cosette` | pocket | anglais | F | moyen | jeune | 180 Hz | 3.48 | 0.880 | CC BY-NC 4.0 (non commercial) |
| `azelma` | pocket | anglais | F | moyen | jeune | 207 Hz | 3.85 | 0.867 | CC BY 4.0 |
| `anna` | pocket | anglais | F | moyen | jeune | 192 Hz | 3.73 | 0.864 | CC BY 4.0 |
| `juergen` | pocket | allemand | M | grave | adulte | 94 Hz | 2.91 | 0.853 | voir kyutai/tts-voices |
| `stuart_bell` | pocket | anglais | M | moyen | adulte | 111 Hz | 3.45 | 0.849 | voir kyutai/tts-voices |
| `daan` | pocket | néerlandais | M | grave | âgé | 90 Hz | 3.62 | 0.842 | voir kyutai/tts-voices |
| `vera` | pocket | anglais | F | grave | jeune | 174 Hz | 3.83 | 0.835 | CC BY 4.0 |
| `paul` | pocket | anglais | M | moyen | jeune | 110 Hz | 3.68 | 0.832 | CC BY 4.0 |
| `piper-gilles` | piper | français | M | grave | âgé | 95 Hz | 3.04 | 0.819 | CC0 |

## Mode « sans installation » (voix dans le navigateur)

Mesuré par `clarte_navigateur.py`, même méthode que la clarté ci-dessus. Les variantes de hauteur sont
produites plus lentement puis lues plus vite : même débit, hauteur × 0,88 (grave) ou × 1,12 (aiguë).
La page utilise × 0,9 et × 1,1, un peu moins forts que ce qui a été mesuré. Retenues : Siwis, Jessica, Pierre, Gilles et Tom avec leurs deux variantes (15 voix). MLS 1840 est écarté (0,781 à hauteur normale). Tom : modèle Piper MIT, enregistrements sous licence AGPLv3. sylvestre_estelle : voix entraînée par le projet (entrainement-voix/), moyenne de 3 mesures ; normale et grave retenues, aiguë écartée.

| Voix | Grave (× 0,88) | Normale | Aiguë (× 1,12) |
|---|---|---|---|
| gilles | **0.892** | **0.885** | **0.895** |
| jessica | **0.967** | **0.935** | **0.885** |
| mls1840 | **0.821** | 0.781 | **0.907** |
| pierre | **0.935** | **0.882** | **0.887** |
| siwis | **0.937** | **0.957** | **0.957** |
| sylvestre_estelle | **0.819** | **0.832** | 0.767 |
| tom | **0.931** | **0.933** | **0.953** |

En gras : au moins 0,80, le seuil de la page.

## Les 130 voix écartées

| Voix | Moteur | Langue | Sexe | Registre | Âge | Hauteur | Qualité | Clarté | Licence | Raison |
|---|---|---|---|---|---|---|---|---|---|---|
| `caro_davy` | pocket | anglais | F (?) | grave | adulte | 154 Hz | 3.92 | 0.893 | voir kyutai/tts-voices | sexe incertain |
| `eponine` | pocket | anglais | F (?) | grave | jeune | 154 Hz | 3.64 | 0.875 | CC BY 4.0 | sexe incertain |
| `george` | pocket | anglais | M | moyen | adulte | 107 Hz | 3.48 | 0.792 | CC BY 4.0 | clarté 0.792 < 0.8 |
| `piper-mls-2825` | piper | français | M | grave | âgé | 100 Hz | 2.34 | 0.773 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.773 < 0.8 |
| `piper-mls-5840` | piper | français | M | grave | âgé | 98 Hz | 2.39 | 0.773 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.773 < 0.8 |
| `piper-mls-13611` | piper | français | F | moyen | jeune | 200 Hz | 1.67 | 0.770 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.67 < 2.0, clarté 0.770 < 0.8 |
| `piper-mls-115` | piper | français | F | moyen | jeune | 184 Hz | 1.74 | 0.763 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.74 < 2.0, clarté 0.763 < 0.8 |
| `piper-mls-6070` | piper | français | F | moyen | adulte | 179 Hz | 1.60 | 0.762 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.60 < 2.0, clarté 0.762 < 0.8 |
| `piper-mls-5232` | piper | français | F | grave | âgé | 166 Hz | 1.58 | 0.753 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.58 < 2.0, clarté 0.753 < 0.8 |
| `piper-mls-5764` | piper | français | M | grave | adulte | 98 Hz | 1.38 | 0.753 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.38 < 2.0, clarté 0.753 < 0.8 |
| `piper-mls-2596` | piper | français | M | aigu | adulte | 139 Hz | 2.03 | 0.743 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.743 < 0.8 |
| `fantine` | pocket | anglais | F | moyen | adulte | 197 Hz | 3.72 | 0.734 | CC BY 4.0 | clarté 0.734 < 0.8 |
| `piper-mls-6362` | piper | français | F | grave | adulte | 172 Hz | 2.01 | 0.734 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.734 < 0.8 |
| `piper-mls-7150` | piper | français | M | moyen | adulte | 105 Hz | 1.97 | 0.732 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.97 < 2.0, clarté 0.732 < 0.8 |
| `piper-mls-7377` | piper | français | M | moyen | adulte | 113 Hz | 1.54 | 0.723 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.54 < 2.0, clarté 0.723 < 0.8 |
| `piper-mls-2946` | piper | français | M | grave | adulte | 104 Hz | 1.88 | 0.721 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.88 < 2.0, clarté 0.721 < 0.8 |
| `piper-mls-2904` | piper | français | M | moyen | adulte | 105 Hz | 2.07 | 0.720 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.720 < 0.8 |
| `piper-mls-6856` | piper | français | M | grave | jeune | 95 Hz | 1.77 | 0.717 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.77 < 2.0, clarté 0.717 < 0.8 |
| `piper-mls-94` | piper | français | M | grave | adulte | 100 Hz | 2.45 | 0.717 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.717 < 0.8 |
| `piper-mls-1977` | piper | français | F | moyen | jeune | 192 Hz | 1.55 | 0.714 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.55 < 2.0, clarté 0.714 < 0.8 |
| `piper-mls-11954` | piper | français | F | moyen | jeune | 182 Hz | 1.78 | 0.711 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.78 < 2.0, clarté 0.711 < 0.8 |
| `piper-mls-2155` | piper | français | F | moyen | adulte | 184 Hz | 1.98 | 0.711 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.98 < 2.0, clarté 0.711 < 0.8 |
| `piper-mls-4174` | piper | français | F | moyen | adulte | 193 Hz | 1.98 | 0.711 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.98 < 2.0, clarté 0.711 < 0.8 |
| `piper-mls-10827` | piper | français | F | moyen | adulte | 204 Hz | 1.91 | 0.710 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.91 < 2.0, clarté 0.710 < 0.8 |
| `piper-mls-1590` | piper | français | M | grave | âgé | 84 Hz | 2.13 | 0.707 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.707 < 0.8 |
| `piper-mls-10957` | piper | français | M | aigu | adulte | 142 Hz | 1.63 | 0.700 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.63 < 2.0, clarté 0.700 < 0.8 |
| `piper-mls-1474` | piper | français | F | moyen | adulte | 200 Hz | 1.63 | 0.700 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.63 < 2.0, clarté 0.700 < 0.8 |
| `piper-mls-1840` | piper | français | M | moyen | adulte | 105 Hz | 1.87 | 0.699 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.87 < 2.0, clarté 0.699 < 0.8 |
| `piper-mls-7439` | piper | français | M | aigu | jeune | 153 Hz | 2.13 | 0.699 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.699 < 0.8 |
| `piper-mls-4018` | piper | français | M | grave | âgé | 104 Hz | 1.99 | 0.698 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.99 < 2.0, clarté 0.698 < 0.8 |
| `piper-mls-1844` | piper | français | M | aigu | jeune | 140 Hz | 1.54 | 0.695 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.54 < 2.0, clarté 0.695 < 0.8 |
| `piper-mls-12968` | piper | français | F | moyen | adulte | 197 Hz | 1.55 | 0.693 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.55 < 2.0, clarté 0.693 < 0.8 |
| `piper-mls-3060` | piper | français | M | aigu | adulte | 160 Hz | 1.83 | 0.692 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.83 < 2.0, clarté 0.692 < 0.8 |
| `piper-mls-3204` | piper | français | F | grave | adulte | 162 Hz | 1.89 | 0.691 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.89 < 2.0, clarté 0.691 < 0.8 |
| `piper-mls-4699` | piper | français | M | grave | adulte | 93 Hz | 1.82 | 0.690 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.82 < 2.0, clarté 0.690 < 0.8 |
| `piper-mls-3503` | piper | français | M | grave | adulte | 90 Hz | 1.83 | 0.688 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.83 < 2.0, clarté 0.688 < 0.8 |
| `piper-mls-52` | piper | français | F | moyen | jeune | 195 Hz | 1.60 | 0.687 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.60 < 2.0, clarté 0.687 < 0.8 |
| `piper-mls-8102` | piper | français | M | moyen | adulte | 107 Hz | 1.78 | 0.687 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.78 < 2.0, clarté 0.687 < 0.8 |
| `piper-mls-11822` | piper | français | F | grave | adulte | 167 Hz | 1.71 | 0.686 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.71 < 2.0, clarté 0.686 < 0.8 |
| `piper-mls-12501` | piper | français | M | moyen | adulte | 125 Hz | 1.59 | 0.686 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.59 < 2.0, clarté 0.686 < 0.8 |
| `piper-mls-1817` | piper | français | M | grave | âgé | 104 Hz | 1.72 | 0.684 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.72 < 2.0, clarté 0.684 < 0.8 |
| `piper-mls-12981` | piper | français | F | grave | adulte | 166 Hz | 1.77 | 0.682 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.77 < 2.0, clarté 0.682 < 0.8 |
| `marius` | pocket | anglais | F (?) | moyen | adulte | 197 Hz | 2.34 | 0.681 | CC0 | clarté 0.681 < 0.8, sexe incertain |
| `piper-mls-3182` | piper | français | M | moyen | adulte | 116 Hz | 1.42 | 0.681 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.42 < 2.0, clarté 0.681 < 0.8 |
| `piper-mls-3698` | piper | français | F | grave | adulte | 168 Hz | 1.68 | 0.681 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.68 < 2.0, clarté 0.681 < 0.8 |
| `piper-mls-5295` | piper | français | M | moyen | jeune | 128 Hz | 1.78 | 0.681 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.78 < 2.0, clarté 0.681 < 0.8 |
| `piper-mls-11247` | piper | français | F | grave | âgé | 172 Hz | 2.38 | 0.680 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.680 < 0.8 |
| `piper-mls-753` | piper | français | M | grave | âgé | 85 Hz | 2.05 | 0.680 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.680 < 0.8 |
| `piper-mls-8778` | piper | français | M | aigu | âgé | 145 Hz | 1.52 | 0.677 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.52 < 2.0, clarté 0.677 < 0.8 |
| `piper-mls-6249` | piper | français | M | moyen | adulte | 109 Hz | 1.80 | 0.674 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.80 < 2.0, clarté 0.674 < 0.8 |
| `piper-mls-4396` | piper | français | M | moyen | adulte | 132 Hz | 1.63 | 0.672 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.63 < 2.0, clarté 0.672 < 0.8 |
| `piper-mls-1664` | piper | français | F | grave | adulte | 174 Hz | 1.35 | 0.669 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.35 < 2.0, clarté 0.669 < 0.8 |
| `piper-mls-2776` | piper | français | F | moyen | adulte | 195 Hz | 2.11 | 0.668 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.668 < 0.8 |
| `piper-mls-9242` | piper | français | M | grave | âgé | 82 Hz | 1.63 | 0.668 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.63 < 2.0, clarté 0.668 < 0.8 |
| `piper-mls-11875` | piper | français | F | moyen | adulte | 175 Hz | 1.48 | 0.666 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.48 < 2.0, clarté 0.666 < 0.8 |
| `piper-mls-204` | piper | français | M | grave | adulte | 96 Hz | 2.16 | 0.665 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.665 < 0.8 |
| `piper-mls-5525` | piper | français | M | moyen | adulte | 114 Hz | 1.61 | 0.663 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.61 < 2.0, clarté 0.663 < 0.8 |
| `piper-mls-707` | piper | français | M | grave | âgé | 95 Hz | 2.17 | 0.663 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.663 < 0.8 |
| `piper-mls-2284` | piper | français | M | grave | adulte | 98 Hz | 1.87 | 0.662 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.87 < 2.0, clarté 0.662 < 0.8 |
| `piper-mls-125` | piper | français | F | moyen | adulte | 185 Hz | 1.64 | 0.658 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.64 < 2.0, clarté 0.658 < 0.8 |
| `piper-mls-66` | piper | français | M | grave | adulte | 94 Hz | 1.87 | 0.658 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.87 < 2.0, clarté 0.658 < 0.8 |
| `piper-mls-12899` | piper | français | F | moyen | jeune | 195 Hz | 1.45 | 0.653 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.45 < 2.0, clarté 0.653 < 0.8 |
| `piper-mls-1127` | piper | français | F | aigu | jeune | 240 Hz | 1.36 | 0.650 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.36 < 2.0, clarté 0.650 < 0.8 |
| `piper-mls-12709` | piper | français | F | moyen | âgé | 179 Hz | 2.00 | 0.650 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.650 < 0.8 |
| `piper-mls-1329` | piper | français | F | moyen | jeune | 204 Hz | 1.57 | 0.650 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.57 < 2.0, clarté 0.650 < 0.8 |
| `piper-mls-7032` | piper | français | F | moyen | adulte | 185 Hz | 1.78 | 0.650 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.78 < 2.0, clarté 0.650 < 0.8 |
| `piper-mls-12541` | piper | français | F | moyen | adulte | 182 Hz | 1.57 | 0.649 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.57 < 2.0, clarté 0.649 < 0.8 |
| `piper-mls-1989` | piper | français | M | moyen | âgé | 134 Hz | 1.36 | 0.649 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.36 < 2.0, clarté 0.649 < 0.8 |
| `piper-mls-1798` | piper | français | M | moyen | adulte | 110 Hz | 1.38 | 0.648 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.38 < 2.0, clarté 0.648 < 0.8 |
| `piper-mls-4336` | piper | français | F | moyen | adulte | 192 Hz | 2.08 | 0.647 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.647 < 0.8 |
| `piper-mls-7679` | piper | français | F | moyen | jeune | 208 Hz | 1.40 | 0.646 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.40 < 2.0, clarté 0.646 < 0.8 |
| `piper-mls-28` | piper | français | F | grave | adulte | 170 Hz | 1.56 | 0.644 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.56 < 2.0, clarté 0.644 < 0.8 |
| `piper-mls-4609` | piper | français | F | moyen | jeune | 195 Hz | 1.60 | 0.642 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.60 < 2.0, clarté 0.642 < 0.8 |
| `piper-mls-3595` | piper | français | M | aigu | adulte | 143 Hz | 2.05 | 0.640 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.640 < 0.8 |
| `piper-mls-1887` | piper | français | F | moyen | adulte | 204 Hz | 1.30 | 0.639 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.30 < 2.0, clarté 0.639 < 0.8 |
| `piper-mls-13177` | piper | français | M | moyen | adulte | 110 Hz | 1.53 | 0.637 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.53 < 2.0, clarté 0.637 < 0.8 |
| `piper-mls-4512` | piper | français | F | grave | adulte | 172 Hz | 1.57 | 0.635 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.57 < 2.0, clarté 0.635 < 0.8 |
| `piper-mls-4650` | piper | français | F | moyen | adulte | 192 Hz | 1.64 | 0.633 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.64 < 2.0, clarté 0.633 < 0.8 |
| `piper-mls-2587` | piper | français | F | grave | adulte | 172 Hz | 2.01 | 0.628 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.628 < 0.8 |
| `piper-mls-1624` | piper | français | M | grave | adulte | 99 Hz | 1.60 | 0.619 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.60 < 2.0, clarté 0.619 < 0.8 |
| `piper-mls-7848` | piper | français | M | aigu | adulte | 162 Hz | 2.08 | 0.618 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.618 < 0.8 |
| `piper-mls-3344` | piper | français | M | moyen | adulte | 132 Hz | 1.46 | 0.616 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.46 < 2.0, clarté 0.616 < 0.8 |
| `piper-mls-5553` | piper | français | F | moyen | adulte | 190 Hz | 1.97 | 0.616 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.97 < 2.0, clarté 0.616 < 0.8 |
| `piper-mls-112` | piper | français | F | moyen | adulte | 178 Hz | 1.94 | 0.613 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.94 < 2.0, clarté 0.613 < 0.8 |
| `piper-mls-7423` | piper | français | M | grave | âgé | 91 Hz | 2.45 | 0.613 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.613 < 0.8 |
| `piper-mls-2607` | piper | français | F | grave | adulte | 153 Hz | 1.90 | 0.610 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.90 < 2.0, clarté 0.610 < 0.8 |
| `piper-mls-9804` | piper | français | M | aigu | jeune | 145 Hz | 1.83 | 0.607 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.83 < 2.0, clarté 0.607 < 0.8 |
| `piper-mls-6381` | piper | français | F | grave | adulte | 162 Hz | 1.48 | 0.606 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.48 < 2.0, clarté 0.606 < 0.8 |
| `piper-mls-1243` | piper | français | F | grave | âgé | 160 Hz | 1.51 | 0.602 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.51 < 2.0, clarté 0.602 < 0.8 |
| `piper-mls-10082` | piper | français | F | moyen | âgé | 178 Hz | 1.61 | 0.597 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.61 < 2.0, clarté 0.597 < 0.8 |
| `piper-mls-5077` | piper | français | F | moyen | jeune | 199 Hz | 1.92 | 0.594 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.92 < 2.0, clarté 0.594 < 0.8 |
| `piper-mls-13634` | piper | français | F | grave | adulte | 165 Hz | 1.73 | 0.592 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.73 < 2.0, clarté 0.592 < 0.8 |
| `piper-mls-1745` | piper | français | M | moyen | adulte | 118 Hz | 1.47 | 0.589 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.47 < 2.0, clarté 0.589 < 0.8 |
| `piper-mls-177` | piper | français | F | grave | adulte | 165 Hz | 2.03 | 0.589 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.589 < 0.8 |
| `piper-mls-2771` | piper | français | M | grave | adulte | 103 Hz | 1.51 | 0.588 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.51 < 2.0, clarté 0.588 < 0.8 |
| `piper-mls-10058` | piper | français | M | grave | âgé | 99 Hz | 1.40 | 0.583 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.40 < 2.0, clarté 0.583 < 0.8 |
| `piper-mls-9854` | piper | français | F | moyen | jeune | 204 Hz | 1.44 | 0.583 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.44 < 2.0, clarté 0.583 < 0.8 |
| `piper-mls-8582` | piper | français | M | grave | adulte | 99 Hz | 1.59 | 0.580 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.59 < 2.0, clarté 0.580 < 0.8 |
| `piper-mls-12823` | piper | français | F | moyen | adulte | 195 Hz | 1.92 | 0.577 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.92 < 2.0, clarté 0.577 < 0.8 |
| `piper-mls-1649` | piper | français | F | moyen | jeune | 208 Hz | 1.57 | 0.577 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.57 < 2.0, clarté 0.577 < 0.8 |
| `piper-mls-5968` | piper | français | F | grave | adulte | 144 Hz | 1.68 | 0.573 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.68 < 2.0, clarté 0.573 < 0.8 |
| `piper-mls-30` | piper | français | F | moyen | adulte | 187 Hz | 1.77 | 0.567 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.77 < 2.0, clarté 0.567 < 0.8 |
| `piper-mls-3190` | piper | français | M | moyen | jeune | 111 Hz | 1.54 | 0.555 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.54 < 2.0, clarté 0.555 < 0.8 |
| `piper-mls-10065` | piper | français | M | grave | adulte | 104 Hz | 2.09 | 0.554 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.554 < 0.8 |
| `piper-mls-694` | piper | français | F | moyen | adulte | 193 Hz | 1.31 | 0.554 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.31 < 2.0, clarté 0.554 < 0.8 |
| `piper-mls-11772` | piper | français | F | moyen | adulte | 190 Hz | 1.46 | 0.548 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.46 < 2.0, clarté 0.548 < 0.8 |
| `piper-mls-13658` | piper | français | M | aigu | adulte | 160 Hz | 1.68 | 0.539 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.68 < 2.0, clarté 0.539 < 0.8 |
| `piper-mls-27` | piper | français | F (?) | moyen | adulte | 190 Hz | 1.46 | 0.535 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.46 < 2.0, clarté 0.535 < 0.8, sexe incertain |
| `piper-mls-12713` | piper | français | M | aigu | âgé | 150 Hz | 1.45 | 0.529 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.45 < 2.0, clarté 0.529 < 0.8 |
| `piper-mls-3270` | piper | français | F | moyen | jeune | 188 Hz | 1.95 | 0.520 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.95 < 2.0, clarté 0.520 < 0.8 |
| `piper-mls-5612` | piper | français | F | moyen | adulte | 216 Hz | 1.69 | 0.504 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.69 < 2.0, clarté 0.504 < 0.8 |
| `piper-mls-2033` | piper | français | M | aigu | adulte | 149 Hz | 1.44 | 0.503 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.44 < 2.0, clarté 0.503 < 0.8 |
| `piper-mls-2544` | piper | français | F | moyen | adulte | 178 Hz | 1.61 | 0.471 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.61 < 2.0, clarté 0.471 < 0.8 |
| `piper-mls-6128` | piper | français | F | moyen | adulte | 210 Hz | 1.53 | 0.440 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.53 < 2.0, clarté 0.440 < 0.8 |
| `piper-mls-123` | piper | français | F | grave | adulte | 162 Hz | 2.01 | 0.439 | CC BY 4.0 (Multilingual LibriSpeech) | clarté 0.439 < 0.8 |
| `piper-mls-4744` | piper | français | F | grave | adulte | 163 Hz | 1.80 | 0.439 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.80 < 2.0, clarté 0.439 < 0.8 |
| `piper-mls-7193` | piper | français | F | moyen | adulte | 178 Hz | 1.29 | 0.433 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.29 < 2.0, clarté 0.433 < 0.8 |
| `piper-mls-6348` | piper | français | M | aigu | âgé | 153 Hz | 1.98 | 0.425 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.98 < 2.0, clarté 0.425 < 0.8 |
| `piper-mls-12512` | piper | français | M | moyen | adulte | 118 Hz | 1.36 | 0.417 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.36 < 2.0, clarté 0.417 < 0.8 |
| `piper-mls-7614` | piper | français | F | aigu | adulte | 227 Hz | 1.30 | 0.404 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.30 < 2.0, clarté 0.404 < 0.8 |
| `piper-mls-10620` | piper | français | F | moyen | jeune | 214 Hz | 1.44 | 0.374 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.44 < 2.0, clarté 0.374 < 0.8 |
| `piper-mls-13142` | piper | français | F | moyen | âgé | 184 Hz | 1.40 | 0.341 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.40 < 2.0, clarté 0.341 < 0.8 |
| `piper-mls-7239` | piper | français | M | grave | adulte | 101 Hz | 1.35 | 0.254 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.35 < 2.0, clarté 0.254 < 0.8 |
| `piper-mls-103` | piper | français | F | moyen | adulte | 204 Hz | 1.42 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.42 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-14` | piper | français | F | moyen | jeune | 195 Hz | 1.48 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.48 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-2506` | piper | français | F | moyen | adulte | 197 Hz | 1.94 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.94 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-2926` | piper | français | F | moyen | jeune | 208 Hz | 1.59 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.59 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-5595` | piper | français | M | moyen | adulte | 125 Hz | 1.54 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.54 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-62` | piper | français | M | moyen | jeune | 123 Hz | 1.57 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.57 < 2.0, clarté 0.000 < 0.8 |
| `piper-mls-9121` | piper | français | M | moyen | adulte | 120 Hz | 1.67 | 0.000 | CC BY 4.0 (Multilingual LibriSpeech) | qualité 1.67 < 2.0, clarté 0.000 < 0.8 |
