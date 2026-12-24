// Relais des retours de la page « Voix des PNJ de Dofus » (Cloudflare Worker, module ES).
//
// Pourquoi un relais : la page est un site statique (GitHub Pages). Pour qu'un joueur signale une prononciation
// ou une bulle non repérée, ou envoie un message, sans compte, il faut quelqu'un qui écrive à sa place. Le jeton
// GitHub ne peut pas être mis dans la page (tout le monde le lirait) : il reste ici, en secret du Worker
// (GITHUB_TOKEN).
//
// Les retours vont dans un dépôt PRIVÉ à part (REPO, par exemple jossrenan/Dofus-Sylvestre-retours), jamais dans
// le dépôt public du site : l'image du jeu peut montrer le pseudo et le chat d'autres joueurs, et le jeton, limité
// à ce dépôt-là, ne peut pas toucher au site.
//
// Ce que fait le relais, et rien d'autre :
//   POST /replique : ajoute un bloc à repliques-AAAA-MM.txt (prononciation à corriger) ;
//   POST /bulle    : ajoute un bloc à bulles-AAAA-MM.txt (bulle non repérée), et l'image si le joueur l'a jointe,
//                    dans images/<date>-<hasard>.jpg ;
//   POST /message  : ajoute un bloc à messages-AAAA-MM.txt (message libre, « Écrire un message »).
// Un fichier par mois : chaque envoi relit et réécrit le fichier entier, il ne doit pas grossir sans fin.
// Il ne garde jamais l'adresse IP et ne relève jamais lui-même le navigateur du joueur (l'en-tête User-Agent de
// l'appel n'est pas lu) : il écrit seulement les champs que la page envoie, et la page montre au joueur ce qui
// part avant l'envoi (pour un message, son navigateur et l'état de la page ne partent que s'il laisse la case
// cochée). L'adresse IP sert seulement, transformée en empreinte secrète qui change toutes les heures, à limiter
// le nombre d'envois (voir limiter()).
//
// Réglages (wrangler.toml ou tableau de bord Cloudflare) :
//   REPO, BRANCH, ORIGINE : variables en clair ; GITHUB_TOKEN : secret ; LIMITES : espace KV (obligatoire).
//   Facultatifs : LIMITE_HEURE (10 envois par heure et par connexion), LIMITE_JOUR (200 envois par jour en tout),
//   LIMITE_IMAGES_JOUR (30 images par jour en tout).

const LIMITES_TEXTE = { bulle: 2000, lu: 3000, pnj: 80, mot: 80, commentaire: 500, message: 2000, navigateur: 120, etat: 300 };
const IMAGE_MAX = 400 * 1024;           // octets de l'image JPEG, une fois décodée
// Une image de 400 Ko fait ~546 Ko en base64. Un message de 2000 caractères tient dans 16 Ko même si chacun
// s'écrit \uXXXX dans le JSON (6 octets), navigateur et état compris.
const CORPS_MAX = { "/replique": 32 * 1024, "/bulle": 600 * 1024, "/message": 16 * 1024 };
const PAGES = ["voix", "lore"];         // pages d'où part un message ; toute autre valeur est notée « — »
const COMMITTER = { name: "Relais des retours", email: "relais@dofus-sylvestre.invalid" };   // .invalid : adresse qui n'appartient à personne

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    const origine = request.headers.get("Origin") || "";
    const autorisee = originesPermises(env).includes(origine);
    const cors = autorisee ? enTetesCors(origine) : {};

    // Pré-vol du navigateur (envoi JSON) : seule la page du site a le droit d'appeler le relais depuis un navigateur.
    if (request.method === "OPTIONS") {
      return new Response(null, { status: autorisee ? 204 : 403, headers: cors });
    }
    if (request.method !== "POST") return reponse(405, { ok: false, erreur: "Méthode non acceptée." }, cors);
    if (!CORPS_MAX[url.pathname]) return reponse(404, { ok: false, erreur: "Adresse inconnue." }, cors);
    // Une autre origine (ou aucune) : refus. Ça n'arrête pas un script décidé (l'en-tête se falsifie hors
    // navigateur), mais ça empêche un autre site d'utiliser le relais depuis le navigateur de ses visiteurs.
    if (!autorisee) return reponse(403, { ok: false, erreur: "Origine non autorisée." }, {});
    if (!env.GITHUB_TOKEN || !env.REPO) return reponse(500, { ok: false, erreur: "Relais mal configuré." }, cors);

    // Uniquement du JSON, et pas trop gros : refus avant de lire quand la taille est annoncée, et lecture
    // arrêtée dès que la limite est dépassée quand elle ne l'est pas.
    if (!(request.headers.get("Content-Type") || "").toLowerCase().startsWith("application/json")) {
      return reponse(415, { ok: false, erreur: "Envoi refusé : format attendu JSON." }, cors);
    }
    const max = CORPS_MAX[url.pathname];
    if (Number(request.headers.get("Content-Length") || 0) > max) return reponse(413, { ok: false, erreur: "Envoi trop gros." }, cors);
    let donnees;
    try {
      const texte = await lireCorps(request, max);
      if (texte === null) return reponse(413, { ok: false, erreur: "Envoi trop gros." }, cors);
      donnees = JSON.parse(texte);
    } catch (e) {
      return reponse(400, { ok: false, erreur: "Envoi illisible (JSON attendu)." }, cors);
    }
    if (!donnees || typeof donnees !== "object" || Array.isArray(donnees)) {
      return reponse(400, { ok: false, erreur: "Envoi illisible (JSON attendu)." }, cors);
    }

    // Pot de miel : champ caché de la page, qu'un humain ne remplit jamais. Un robot qui le remplit reçoit un
    // faux succès (il n'apprend rien) et rien n'est écrit.
    if (typeof donnees.piege === "string" && donnees.piege.trim() !== "") return reponse(200, { ok: true }, cors);

    const verif = url.pathname === "/replique" ? verifierReplique(donnees)
      : url.pathname === "/bulle" ? verifierBulle(donnees) : verifierMessage(donnees);
    if (verif.erreur) return reponse(400, { ok: false, erreur: verif.erreur }, cors);

    const refus = await limiter(request, env, Boolean(verif.image));
    if (refus) return reponse(refus.statut, { ok: false, erreur: refus.erreur }, cors);

    try {
      const maintenant = new Date(), mois = maintenant.toISOString().slice(0, 7);
      if (url.pathname === "/replique") {
        await ajouterBloc(env, `repliques-${mois}.txt`, blocReplique(verif, maintenant), "Retour : prononciation signalée");
      } else if (url.pathname === "/message") {
        await ajouterBloc(env, `messages-${mois}.txt`, blocMessage(verif, maintenant), "Retour : message");
      } else {
        let chemin = "";
        if (verif.image) {
          chemin = `images/${horodatage(maintenant)}-${hasard()}.jpg`;
          await creerFichier(env, chemin, verif.image, "Retour : image d'une bulle non repérée");
        }
        await ajouterBloc(env, `bulles-${mois}.txt`, blocBulle(verif, chemin, maintenant), "Retour : bulle non repérée");
      }
      return reponse(200, { ok: true }, cors);
    } catch (e) {
      return reponse(502, { ok: false, erreur: e instanceof ErreurRelais ? e.message : "GitHub n'a pas répondu. Réessaie plus tard." }, cors);
    }
  }
};

// ---------- Réponses, CORS et lecture de l'envoi ----------

function originesPermises(env) {
  // Une seule origine en principe ; une liste séparée par des virgules est acceptée (essais en local).
  return String(env.ORIGINE || "").split(",").map(o => o.trim().replace(/\/+$/, "")).filter(Boolean);
}
function enTetesCors(origine) {
  return {
    "Access-Control-Allow-Origin": origine,
    "Access-Control-Allow-Methods": "POST, OPTIONS",
    "Access-Control-Allow-Headers": "Content-Type",
    "Access-Control-Max-Age": "86400",
    "Vary": "Origin"
  };
}
function reponse(statut, corps, cors) {
  return new Response(JSON.stringify(corps), {
    status: statut,
    headers: { "Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store", ...cors }
  });
}
// Lit le corps morceau par morceau et s'arrête dès qu'il dépasse max octets (null) : un envoi sans taille
// annoncée ne peut pas faire lire au relais plus que la limite.
async function lireCorps(request, max) {
  if (!request.body) return "";
  const lecteur = request.body.getReader(), morceaux = [];
  let total = 0;
  for (;;) {
    const { done, value } = await lecteur.read();
    if (done) break;
    total += value.byteLength;
    if (total > max) { lecteur.cancel().catch(() => {}); return null; }
    morceaux.push(value);
  }
  const tout = new Uint8Array(total);
  let p = 0;
  for (const m of morceaux) { tout.set(m, p); p += m.byteLength; }
  return new TextDecoder().decode(tout);
}

// ---------- Vérification des champs ----------

// Caractères invisibles (largeur nulle, sens d'écriture) retirés : ils pourraient déguiser un texte.
// Caractères de contrôle et retours à la ligne remplacés par une espace : chaque champ tient sur une ligne,
// donc personne ne peut fabriquer un faux bloc ou une fausse ligne « Date : » dans les fichiers de retours.
function nettoyer(v) {
  if (v === undefined || v === null) return "";
  if (typeof v !== "string" && typeof v !== "number") return null;
  return String(v)
    .replace(/[\u00AD\u200B-\u200F\u202A-\u202E\u2060-\u2064\u2066-\u2069\uFEFF]/g, "")
    .replace(/[\u0000-\u001F\u007F-\u009F\u2028\u2029]/g, " ").replace(/\s+/g, " ").trim();
}
function champ(v, nom, libelle, obligatoire = false) {
  const t = nettoyer(v);
  if (t === null) return { erreur: `${libelle} : texte attendu.` };
  if (obligatoire && !t) return { erreur: `${libelle} manquant.` };
  if ([...t].length > LIMITES_TEXTE[nom]) return { erreur: `${libelle} trop long (${LIMITES_TEXTE[nom]} caractères au plus).` };
  return { t };
}

function verifierReplique(d) {
  if (!Array.isArray(d.repliques) || d.repliques.length < 1 || d.repliques.length > 3) {
    return { erreur: "Il faut une à trois répliques." };
  }
  const repliques = [];
  for (const r of d.repliques) {
    if (!r || typeof r !== "object") return { erreur: "Réplique illisible." };
    const bulle = champ(r.bulle, "bulle", "Texte de la bulle", true); if (bulle.erreur) return bulle;
    const pnj = champ(r.pnj, "pnj", "Nom du PNJ"); if (pnj.erreur) return pnj;
    const lu = champ(r.lu, "lu", "Texte lu"); if (lu.erreur) return lu;
    repliques.push({ bulle: bulle.t, pnj: pnj.t, lu: lu.t });
  }
  const choix = Number(d.choix);
  if (!Number.isInteger(choix) || choix < 0 || choix >= repliques.length) return { erreur: "Choix de réplique invalide." };
  const mot = champ(d.mot, "mot", "Mot mal prononcé"); if (mot.erreur) return mot;
  const commentaire = champ(d.commentaire, "commentaire", "Commentaire"); if (commentaire.erreur) return commentaire;
  return { replique: repliques[choix], mot: mot.t, commentaire: commentaire.t };
}

function verifierBulle(d) {
  const pnj = champ(d.pnj, "pnj", "Nom du PNJ"); if (pnj.erreur) return pnj;
  const commentaire = champ(d.commentaire, "commentaire", "Commentaire"); if (commentaire.erreur) return commentaire;
  let position = "";
  const p = nettoyer(d.position);
  if (p === null) return { erreur: "Position : texte attendu." };
  if (p) {
    // Coordonnées de carte de Dofus : deux entiers, de -200 à 200 (la carte du monde tient largement dedans).
    const m = /^\[?\s*(-?\d{1,3})\s*[,;]\s*(-?\d{1,3})\s*\]?$/.exec(p);
    const x = m && Number(m[1]), y = m && Number(m[2]);
    if (!m || Math.abs(x) > 200 || Math.abs(y) > 200) return { erreur: "Position invalide : deux nombres entiers de -200 à 200, comme 4,-18." };
    position = `${x},${y}`;
  }
  let image = "";
  if (d.image !== undefined && d.image !== null && d.image !== "") {
    if (typeof d.image !== "string") return { erreur: "Image illisible." };
    const m = /^data:image\/jpeg;base64,([A-Za-z0-9+/]+={0,2})$/.exec(d.image);
    if (!m) return { erreur: "Image refusée : JPEG attendu." };
    const b64 = m[1], octets = Math.floor(b64.length * 3 / 4) - (b64.endsWith("==") ? 2 : b64.endsWith("=") ? 1 : 0);
    if (octets > IMAGE_MAX) return { erreur: "Image trop lourde (400 Ko au plus)." };
    // Vrai JPEG ? Il commence toujours par les octets FF D8 FF : on n'écrit pas n'importe quoi sous le nom .jpg.
    let debut;
    try { debut = atob(b64.slice(0, 8)); } catch (e) { return { erreur: "Image illisible." }; }
    if (debut.charCodeAt(0) !== 0xFF || debut.charCodeAt(1) !== 0xD8 || debut.charCodeAt(2) !== 0xFF) return { erreur: "Image refusée : JPEG attendu." };
    image = b64;
  }
  if (!pnj.t && !position && !commentaire.t && !image) return { erreur: "Signalement vide : indique au moins le PNJ, la position ou un commentaire." };
  return { pnj: pnj.t, position, commentaire: commentaire.t, image };
}

// Message libre : le texte du joueur (obligatoire), et seulement s'il a laissé la case cochée, son navigateur
// (nom, version, système) et la ligne d'état de la page, tels que la page les lui affiche avant l'envoi.
// La page d'où part le message n'est qu'une étiquette posée par la page : une valeur inconnue (ou qui n'est pas
// du texte) est notée « — » au lieu de refuser l'envoi, le message compte plus qu'elle.
function verifierMessage(d) {
  const message = champ(d.message, "message", "Message", true); if (message.erreur) return message;
  const navigateur = champ(d.navigateur, "navigateur", "Navigateur"); if (navigateur.erreur) return navigateur;
  const etat = champ(d.etat, "etat", "État de la page"); if (etat.erreur) return etat;
  const page = nettoyer(d.page);
  return { message: message.t, page: PAGES.includes(page) ? page : "", navigateur: navigateur.t, etat: etat.t };
}

// ---------- Format des fichiers de retours ----------
// Un bloc par envoi, des lignes « Clé : valeur », les blocs séparés par une ligne vide : lisible tel quel
// sur GitHub, et facile à découper par un script (séparer sur les lignes vides).

function dateLisible(d) { return d.toISOString().slice(0, 16).replace("T", " ") + " UTC"; }
function horodatage(d) { return d.toISOString().slice(0, 19).replace(/:/g, "-") + "Z"; }
const hex = o => [...o].map(b => b.toString(16).padStart(2, "0")).join("");
function hasard() { return hex(crypto.getRandomValues(new Uint8Array(3))); }
const ou = t => t || "—";

function blocReplique(v, d) {
  return [
    `Date : ${dateLisible(d)}`,
    "Type : prononciation",
    `PNJ : ${ou(v.replique.pnj)}`,
    `Bulle : « ${v.replique.bulle} »`,
    `Lu : « ${ou(v.replique.lu)} »`,
    `Mot : ${ou(v.mot)}`,
    `Commentaire : ${ou(v.commentaire)}`
  ].join("\n") + "\n";
}
function blocBulle(v, chemin, d) {
  return [
    `Date : ${dateLisible(d)}`,
    "Type : bulle non repérée",
    `PNJ : ${ou(v.pnj)}`,
    `Position : ${v.position ? `[${v.position}]` : "—"}`,
    `Commentaire : ${ou(v.commentaire)}`,
    `Image : ${ou(chemin)}`
  ].join("\n") + "\n";
}
function blocMessage(v, d) {
  return [
    `Date : ${dateLisible(d)}`,
    "Type : message",
    `Page : ${ou(v.page)}`,
    `Navigateur : ${ou(v.navigateur)}`,
    `État : ${ou(v.etat)}`,
    `Message : « ${v.message} »`
  ].join("\n") + "\n";
}

// ---------- Limite d'envois ----------
// 10 envois par heure et par connexion, 200 par jour en tout, dont 30 images au plus (réglables). Compteurs dans
// un espace KV de Cloudflare (LIMITES, obligatoire) : l'API Cache ne marche pas sur les adresses *.workers.dev, et
// la limite intégrée de Cloudflare ne compte que sur 10 ou 60 secondes.
// La clé n'est pas l'adresse IP mais une empreinte HMAC-SHA-256 de l'adresse et de l'heure, avec un sel secret
// tiré au hasard chaque jour et gardé dans KV deux jours au plus : sans le sel, impossible de retrouver l'adresse
// en essayant toutes les adresses possibles. Les clés s'effacent d'elles-mêmes au bout d'une heure.
// IPv6 : une connexion dispose de tout un bloc /64 ; on compte donc par bloc, pas par adresse.
// KV n'est pas instantané d'un centre de données à l'autre : la limite est approximative, ça suffit ici.
const memoireEssai = new Map();   // seulement pour les essais (ESSAI = "1"), jamais en vrai
let selEnMemoire = { jour: "", sel: "" };

function nombre(v, defaut) {
  if (v === undefined || v === null || String(v).trim() === "") return defaut;
  const n = Number(v);
  return Number.isFinite(n) && n >= 0 ? Math.floor(n) : defaut;
}
function stockage(env) {
  if (env.LIMITES) return env.LIMITES;
  if (env.ESSAI === "1") return { get: async k => memoireEssai.get(k) ?? null, put: async (k, v) => { memoireEssai.set(k, v); } };
  return null;   // pas d'espace KV relié : on refuse plutôt que d'écrire sans limite
}
async function limiter(request, env, avecImage) {
  const kv = stockage(env);
  if (!kv) return { statut: 500, erreur: "Relais mal configuré (espace LIMITES manquant)." };
  const parHeure = nombre(env.LIMITE_HEURE, 10), parJour = nombre(env.LIMITE_JOUR, 200), imagesJour = nombre(env.LIMITE_IMAGES_JOUR, 30);
  const maintenant = new Date(), jour = maintenant.toISOString().slice(0, 10), heure = Math.floor(maintenant.getTime() / 3600000);
  const lire = async k => Number(await kv.get(k)) || 0;
  try {
    const sel = await selDuJour(kv, jour);
    const cleIp = "ip-" + await empreinte(sel, `${groupeIp(request.headers.get("CF-Connecting-IP") || "")}|${heure}`);
    const cleJour = "jour-" + jour, cleImages = "images-" + jour;
    const [nIp, nJour, nImages] = await Promise.all([lire(cleIp), lire(cleJour), avecImage ? lire(cleImages) : 0]);
    if (nIp >= parHeure) return { statut: 429, erreur: "Trop d'envois depuis ta connexion : réessaie dans une heure." };
    if (nJour >= parJour) return { statut: 429, erreur: "Trop d'envois aujourd'hui pour tout le monde : réessaie demain." };
    if (avecImage && nImages >= imagesJour) return { statut: 429, erreur: "Trop d'images reçues aujourd'hui : envoie le signalement sans l'image, ou réessaie demain." };
    await kv.put(cleIp, String(nIp + 1), { expirationTtl: 3600 });
    // Compteurs du jour : clés partagées par tous, et KV n'accepte qu'environ une écriture par seconde sur une
    // même clé. Un raté ici ne bloque pas l'envoi (la limite du jour reste approximative).
    await Promise.all([
      kv.put(cleJour, String(nJour + 1), { expirationTtl: 2 * 86400 }).catch(() => {}),
      avecImage ? kv.put(cleImages, String(nImages + 1), { expirationTtl: 2 * 86400 }).catch(() => {}) : null
    ]);
  } catch (e) {
    // KV indisponible (quota du jour dépassé…) : on refuse plutôt que d'écrire sans limite.
    return { statut: 429, erreur: "Relais saturé : réessaie plus tard." };
  }
  if (memoireEssai.size > 5000) memoireEssai.clear();
  return null;
}
// Sel du jour : lu dans KV, ou tiré au hasard s'il n'existe pas encore. Gardé en mémoire seulement quand il vient
// de KV (si deux instances en tirent un en même temps, toutes finissent par relire celui qui est resté).
async function selDuJour(kv, jour) {
  if (selEnMemoire.jour === jour) return selEnMemoire.sel;
  const cle = "sel-" + jour, lu = await kv.get(cle);
  if (lu) { selEnMemoire = { jour, sel: lu }; return lu; }
  const sel = hex(crypto.getRandomValues(new Uint8Array(32)));
  await kv.put(cle, sel, { expirationTtl: 2 * 86400 });
  return sel;
}
async function empreinte(sel, t) {
  const cle = await crypto.subtle.importKey("raw", new TextEncoder().encode(sel), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const s = await crypto.subtle.sign("HMAC", cle, new TextEncoder().encode(t));
  return hex(new Uint8Array(s).slice(0, 16));
}
// IPv4 telle quelle ; IPv6 réduite à ses 64 premiers bits (le bloc d'une connexion).
function groupeIp(ip) {
  ip = String(ip).trim().toLowerCase().split("%")[0];
  if (!ip) return "inconnue";
  if (!ip.includes(":")) return ip;
  const v4 = /^::ffff:(\d{1,3}(?:\.\d{1,3}){3})$/.exec(ip);
  if (v4) return v4[1];
  const [g, d] = ip.split("::");
  const avant = g ? g.split(":") : [], apres = d === undefined ? null : (d ? d.split(":") : []);
  const groupes = apres === null ? avant : [...avant, ...Array(Math.max(0, 8 - avant.length - apres.length)).fill("0"), ...apres];
  return groupes.slice(0, 4).map(x => (parseInt(x, 16) || 0).toString(16)).join(":") + "::/64";
}

// ---------- Écriture dans le dépôt (API Contents de GitHub) ----------

class ErreurRelais extends Error {}
const patienter = essai => new Promise(f => setTimeout(f, 150 * (essai + 1) + Math.random() * 150));

async function github(env, chemin, options = {}) {
  const url = `https://api.github.com/repos/${env.REPO}/contents/${chemin.split("/").map(encodeURIComponent).join("/")}`;
  return fetch(url + (options.method ? "" : `?ref=${encodeURIComponent(env.BRANCH || "main")}`), {
    ...options,
    headers: {
      "Authorization": `Bearer ${env.GITHUB_TOKEN}`,
      "Accept": options.accept || "application/vnd.github+json",
      "X-GitHub-Api-Version": "2022-11-28",
      "User-Agent": "relais-retours-voix-pnj",
      ...(options.body ? { "Content-Type": "application/json" } : {})
    }
  });
}
function erreurGithub(r) {
  if (r.status === 401 || r.status === 403) return new ErreurRelais("Relais mal configuré (jeton GitHub refusé).");
  if (r.status === 404) return new ErreurRelais("Relais mal configuré (dépôt introuvable).");
  return new ErreurRelais("GitHub n'a pas répondu. Réessaie plus tard.");
}

// Lit un fichier texte du dépôt : { texte, sha }, ou { texte: "", sha: null } s'il n'existe pas encore.
async function lireFichier(env, chemin) {
  const r = await github(env, chemin);
  if (r.status === 404) {
    // 404 aussi quand le jeton n'a pas accès au dépôt : on le saura à l'écriture (refus 403/404).
    return { texte: "", sha: null };
  }
  if (!r.ok) throw erreurGithub(r);
  const j = await r.json();
  if (j.encoding === "base64" && typeof j.content === "string" && (j.content || !j.size)) {
    return { texte: depuisBase64(j.content), sha: j.sha };
  }
  // Fichier de plus de 1 Mo : l'API ne donne plus le contenu en JSON, il faut le demander « brut ».
  const brut = await github(env, chemin, { accept: "application/vnd.github.raw" });
  if (!brut.ok) throw erreurGithub(brut);
  return { texte: await brut.text(), sha: j.sha };
}

async function ecrire(env, chemin, contenuBase64, message, sha) {
  const corps = { message, content: contenuBase64, branch: env.BRANCH || "main", committer: COMMITTER };
  if (sha) corps.sha = sha;
  return github(env, chemin, { method: "PUT", body: JSON.stringify(corps) });
}

// Ajoute un bloc à la fin du fichier (créé s'il manque). Deux envois en même temps : le second reçoit un conflit
// (409, ou 422 quand le fichier vient d'être créé par l'autre) ; on relit le fichier et on recommence.
async function ajouterBloc(env, chemin, bloc, message) {
  for (let essai = 0; essai < 4; essai++) {
    const { texte, sha } = await lireFichier(env, chemin);
    const nouveau = texte.trim() ? texte.replace(/\s+$/, "") + "\n\n" + bloc : bloc;
    const r = await ecrire(env, chemin, versBase64(nouveau), message, sha);
    if (r.ok) return;
    // 422 sert aussi aux vraies erreurs (branche inconnue…) : on ne recommence que s'il parle de « sha ».
    const conflit = r.status === 409 || (r.status === 422 && /sha/i.test((await r.json().catch(() => ({}))).message || ""));
    if (conflit) { await patienter(essai); continue; }
    throw erreurGithub(r);
  }
  throw new ErreurRelais("Trop d'envois en même temps : réessaie dans un instant.");
}

// Nouveau fichier (image) : nom unique, donc un conflit (409) ne vient que d'un autre envoi au même moment sur la
// branche ; on recommence de la même façon.
async function creerFichier(env, chemin, contenuBase64, message) {
  for (let essai = 0; essai < 4; essai++) {
    const r = await ecrire(env, chemin, contenuBase64, message, null);
    if (r.ok) return;
    if (r.status === 409) { await patienter(essai); continue; }
    throw erreurGithub(r);
  }
  throw new ErreurRelais("Trop d'envois en même temps : réessaie dans un instant.");
}

// Base64 <-> texte UTF-8 (atob/btoa ne connaissent que les octets : accents et « » passent par TextEncoder).
function versBase64(texte) {
  const o = new TextEncoder().encode(texte);
  let b = "";
  for (let i = 0; i < o.length; i += 0x8000) b += String.fromCharCode(...o.subarray(i, i + 0x8000));
  return btoa(b);
}
function depuisBase64(b64) {
  const bin = atob(b64.replace(/\s/g, ""));
  return new TextDecoder().decode(Uint8Array.from(bin, c => c.charCodeAt(0)));
}

