// Prononciation des voix du site (page des voix et lecture du lore) : l'outil qui découpe le texte en sons
// lit certains mots à l'anglaise (« dos » comme DOS, Prysmaradoth, Wabbit…) ; ils sont réécrits ici pour être dits en français.
// Liste tirée des mots du lore, chaque réécriture vérifiée (plus aucun son anglais).
(function () {
  const MOTS = {"dos": "do", "Dos": "Do", "Éther": "Étère", "éther": "étère", "atoll": "atolle", "Atoll": "Atolle", "Prysmaradoth": "Prismaradote", "Thanatena": "Tanaténa", "Rathrosk": "Rattrosque", "Helzbeth": "Helzbète", "Lizbeth": "Lizbète", "Bethel": "Bétel", "Cozaithe": "Kozaïte", "Mazaithe": "Mazaïte", "Kalisthe": "Kaliste", "Clothurde": "Klotturde", "Draconthropy": "Drakontropie", "Draegnerys": "Dréguenérisse", "Elding": "Eldingue", "Eresh": "Érèche", "Firefoux": "Faïrfou", "Furye": "Furie", "Futhark": "Foutarque", "Ganymède": "Ganimède", "Harry": "Arri", "Hitoo": "Itou", "Koriolys": "Koriolisse", "Lady": "Lédi", "Lily": "Lili", "Rahys": "Raïsse", "Rakoopeur": "Rakoupeur", "Rewona": "Révona", "Rish": "Riche", "Royalmouth": "Roïalmousse", "Rykke": "Ricke", "Sroness": "Sronesse", "Stote": "Staute", "Sylargh": "Silargue", "Thorbjarn": "Torbiarne", "Toungousa": "Tounegoussa", "Trool": "Troule", "Troolls": "Troules", "Trools": "Troules", "Wabbit": "Ouabite", "Wabbits": "Ouabites", "Wally": "Ouali", "Wapishikami": "Ouapichikami", "Waven": "Ouavène", "Wukin": "Oukine", "Bivoak": "Bivoaque", "Breakflip": "Brèkflipe", "Bwariok": "Bouariok", "Bwarioks": "Bouarioks", "grithril": "gritrile", "Grithril": "Gritrile"};
  const re = new RegExp("(^|[^\\p{L}])(" + Object.keys(MOTS).join("|") + ")(?![\\p{L}-])", "gu");
  window.prononcer = t => t
    .replace(/\b(les|des|aux|Les|Des|Aux) Dix\b(?!-)/g, "$1 Disse")   // les Dix (les dieux) : « disse », pas « di »
    .replace(re, (m, a, w) => a + MOTS[w]);
})();
