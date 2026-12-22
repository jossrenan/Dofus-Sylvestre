// Prononciation des voix du site (page des voix et lecture du lore) : l'outil qui découpe le texte en sons
// lit certains mots à l'anglaise (« dos » comme DOS, Prysmaradoth, Wabbit…) ; ils sont réécrits ici pour être dits en français.
// Liste tirée des mots du lore, chaque réécriture vérifiée (plus aucun son anglais).
(function () {
  const MOTS = {"dos": "do", "Dos": "Do", "Éther": "Étère", "éther": "étère", "atoll": "atolle", "Atoll": "Atolle", "Prysmaradoth": "Prismaradote", "Thanatena": "Tanaténa", "Rathrosk": "Rattrosque", "Helzbeth": "Helzbète", "Lizbeth": "Lizbète", "Bethel": "Bétel", "Cozaithe": "Kozaïte", "Mazaithe": "Mazaïte", "Kalisthe": "Kaliste", "Clothurde": "Klotturde", "Draconthropy": "Drakontropie", "Draegnerys": "Dréguenérisse", "Elding": "Eldingue", "Eresh": "Érèche", "Firefoux": "Faïrfou", "Furye": "Furie", "Futhark": "Foutarque", "Ganymède": "Ganimède", "Harry": "Arri", "Hitoo": "Itou", "Koriolys": "Koriolisse", "Lady": "Lédi", "Lily": "Lili", "Rahys": "Raïsse", "Rakoopeur": "Rakoupeur", "Rewona": "Révona", "Rish": "Riche", "Royalmouth": "Roïalmousse", "Rykke": "Ricke", "Sroness": "Sronesse", "Stote": "Staute", "Sylargh": "Silargue", "Thorbjarn": "Torbiarne", "Toungousa": "Tounegoussa", "Trool": "Troule", "Troolls": "Troules", "Trools": "Troules", "Wabbit": "Ouabite", "Wabbits": "Ouabites", "Wally": "Ouali", "Wapishikami": "Ouapichikami", "Waven": "Ouavène", "Wukin": "Oukine", "Bivoak": "Bivoaque", "Breakflip": "Brèkflipe", "Bwariok": "Bouariok", "Bwarioks": "Bouarioks", "grithril": "gritrile", "Grithril": "Gritrile"};
  const re = new RegExp("(^|[^\\p{L}])(" + Object.keys(MOTS).join("|") + ")(?![\\p{L}-])", "gu");
  window.prononcer = t => t
    .replace(/\b(les|des|aux|Les|Des|Aux) Dix\b(?!-)/g, "$1 Disse")   // les Dix (les dieux) : « disse », pas « di »
    .replace(/\b([Ee]mpri)son/g, "$1zzon")   // emprisonner, emprisonné… : le modèle avale le « z », doublé il s'entend
    .replace(re, (m, a, w) => a + MOTS[w]);

  // Silences : certaines voix du modèle marquent plus d'une seconde de pause à une virgule (une virgule
  // parlée, c'est ~0,3 s). Tout silence de plus de 0,35 s au milieu de la phrase est ramené à 0,3 s.
  window.resserrer = (pcm, sr) => {
    const win = Math.round(sr * 0.01), nb = Math.floor(pcm.length / win), e = new Float32Array(nb);
    let max = 0;
    for (let k = 0; k < nb; k++) { let s = 0; for (let i = k * win; i < (k + 1) * win; i++) s += pcm[i] * pcm[i]; e[k] = Math.sqrt(s / win); if (e[k] > max) max = e[k]; }
    const seuil = max * 0.03, garde = 30, trop = 35, cuts = [];
    let deb = -1, vu = false;                       // vu : la parole a commencé (on ne touche pas au silence de tête)
    for (let k = 0; k <= nb; k++) {
      const calme = k < nb && e[k] < seuil;
      if (calme && deb < 0) deb = k;
      if (!calme) { if (deb >= 0 && vu && k < nb && k - deb > trop) cuts.push([(deb + garde / 2) * win, (k - garde / 2) * win]); deb = -1; if (k < nb) vu = true; }
    }
    if (!cuts.length) return pcm;
    const out = new Float32Array(pcm.length - cuts.reduce((n, [a, b]) => n + b - a, 0));
    let o = 0, from = 0;
    for (const [a, b] of cuts) { out.set(pcm.subarray(from, a), o); o += a - from; from = b; }
    out.set(pcm.subarray(from), o);
    return out;
  };
})();
