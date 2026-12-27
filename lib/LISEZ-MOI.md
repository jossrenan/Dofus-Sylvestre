# Bibliothèques hébergées avec le site

Copies exactes, pour que le site ne dépende d'aucun autre site pour fonctionner (sauf DofusDB : textes et images du jeu).

| Dossier | Bibliothèque | Version | Source | Licence |
|---|---|---|---|---|
| ort/ | onnxruntime-web, version WebAssembly seule (ort.wasm.min.js, ort-wasm-simd-threaded.wasm/.mjs) | 1.22.0 | npm, via jsDelivr | MIT (Microsoft) |
| piper/ | piper-phonemize (build WebAssembly de @diffusionstudio/piper-wasm, avec espeak-ng) | 1.0.0 | npm, via jsDelivr | MIT ; espeak-ng : GPL-3.0 |
| tess/ | tesseract.js (tesseract.min.js, worker.min.js), tesseract.js-core (variantes LSTM) | 5.1.1 | npm, via jsDelivr | Apache-2.0 |
| tess/fra.traineddata.gz | données du français pour Tesseract 4 | 4.0.0 | tessdata.projectnaptha.com | Apache-2.0 |
| lore/ | d3, markmap-lib, markmap-view (carte des personnages du lore) | 7.9.0 ; 0.18.12 | npm, via jsDelivr | ISC ; MIT |
| fonts/ | polices Cinzel et Inter (latin, latin-ext) | — | Google Fonts | SIL Open Font License 1.1 |
