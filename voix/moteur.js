// Moteur des voix du site, pour les pages autres que la page des voix (le lore : lecture des chapitres).
// Mêmes fichiers, même stockage (Cache API « piper-voix-v2 », adresses absolues identiques) que la page
// des voix : un modèle téléchargé sur l'une des deux pages sert à l'autre, jamais téléchargé deux fois.
// Empreintes : les mêmes que WEB_FILES dans prototype-ocr/index.html (à changer ensemble à chaque nouveau modèle).
(function () {
  const BASE = new URL("fr_FR-sylvestre_groupe-v2-medium", document.currentScript.src).href;
  const FILES = {
    [BASE + ".onnx"]: ["41df924a19930648c111cf3ae6343b4a13ca0527def2a00b70f4b7d58fd44cde", 77084774],
    [BASE + ".onnx.json"]: ["31ec236225e5245e015bc1769695c91a651bb6c324ecea5277897f5daee0db55", 5999],
  };
  const CACHE = "piper-voix-v2";
  const ORT = new URL("../lib/ort/", document.currentScript.src).href;              // hébergées avec le site
  const DICO = new URL("prononciation.js", document.currentScript.src).href;   // mots lus à l'anglaise, réécrits
  const PHON = new URL("../lib/piper/piper_phonemize", document.currentScript.src).href;
  let session = null, config = null, phon = null, loading = null, nonGarde = false;

  const hex = async b => [...new Uint8Array(await crypto.subtle.digest("SHA-256", b))].map(x => x.toString(16).padStart(2, "0")).join("");
  const script = src => new Promise((ok, ko) => { const s = document.createElement("script"); s.src = src; s.onload = ok;
    s.onerror = () => ko(new Error("chargement impossible (connexion ?)")); document.head.append(s); });

  async function bytes(url, onProgress, signal) {
    let cache = null; try { cache = await caches.open(CACHE); } catch (e) {}
    const hit = cache && await cache.match(url);
    if (hit) return new Uint8Array(await hit.arrayBuffer());
    const r = await fetch(url, { signal });
    if (!r.ok) throw new Error("téléchargement refusé (HTTP " + r.status + ")");
    // Taille connue du fichier (décompressé) : GitHub Pages l'envoie compressé, et Content-Length donnait
    // un total plus petit que ce qui arrive (« 77 / 71 Mo »).
    const total = FILES[url][1], rd = r.body.getReader(), parts = [];
    let got = 0;
    for (;;) { const { done, value } = await rd.read(); if (done) break; parts.push(value); got += value.length; onProgress && onProgress(got, total); }
    const buf = new Uint8Array(got); let o = 0; for (const x of parts) { buf.set(x, o); o += x.length; }
    if (crypto.subtle && await hex(buf) !== FILES[url][0]) throw new Error("fichier rejeté : son empreinte ne correspond pas");
    // Compteur public des téléchargements (le même que la page des voix) : +1 quand le modèle arrive du réseau.
    if (url.endsWith(".onnx") && !["localhost", "127.0.0.1", "127.0.0.2", ""].includes(location.hostname))
      fetch("https://abacus.jasoncameron.dev/hit/voix-pnj-dofus/telechargements", { referrerPolicy: "no-referrer", credentials: "omit" }).catch(() => {});
    // Gardées seulement si le navigateur a de la place (navigation privée, disque plein : refusé). Sinon les voix
    // servent pour cette visite, mais ne sont pas marquées « téléchargées » : aucune page ne les retéléchargerait seule.
    let garde = false;
    if (cache) try { await cache.put(url, new Response(buf)); garde = true; } catch (e) {}
    if (!garde) { nonGarde = true; return buf; }
    try { navigator.storage && navigator.storage.persist && navigator.storage.persist(); } catch (e) {}
    if (url.endsWith(".onnx")) try { localStorage.setItem("voixNavigateur", "oui"); } catch (e) {}   // la page des voix les rechargera seule
    return buf;
  }

  // Les voix sont-elles déjà dans ce navigateur (téléchargées ici ou sur la page des voix) ?
  async function present() {
    try { const c = await caches.open(CACHE); return !!(await c.match(BASE + ".onnx")) && !!(await c.match(BASE + ".onnx.json")); }
    catch (e) { return false; }
  }

  // Un seul téléchargement du modèle à la fois, entre tous les onglets du site (même verrou que la page des voix) :
  // un onglet qui arrive pendant le téléchargement d'un autre attend sa fin, puis trouve le modèle dans le stockage.
  function unSeul(f, signal) {
    if (!navigator.locks) return f();
    return navigator.locks.request("voix-du-site", signal ? { signal } : {}, f);
  }

  // Découpage en sons : sa grosse donnée (18 Mo) est demandée ici, par fetch, pour qu'une coupure donne une erreur
  // (le chargeur d'origine restait bloqué sans rien dire, et la lecture avec lui).
  // Le module garde de la mémoire à chaque appel et plantait au bout d'une centaine de phrases (plus aucune voix
  // jusqu'au rechargement) : recréé toutes les 40 phrases (~35 ms, données gardées) et après une erreur (une reprise).
  let donneesPhon = null, appels = 0;
  async function phonemiseur(signal) {
    if (!donneesPhon) {
      const r = await fetch(PHON + ".data", { signal });
      if (!r.ok) throw new Error("téléchargement refusé (HTTP " + r.status + ")");
      donneesPhon = await r.arrayBuffer();
    }
    const donnees = donneesPhon;
    const m = await createPiperPhonemize({ print: d => { m.out = d; }, printErr: () => {}, getPreloadedPackage: () => donnees,
      locateFile: u => u.endsWith(".wasm") ? PHON + ".wasm" : u.endsWith(".data") ? PHON + ".data" : u });
    return m;
  }

  // Prépare le moteur ; télécharge le modèle s'il manque (onProgress(reçu, total) ; signal pour annuler).
  // Prêt veut dire prêt : le découpage en sons est chargé aussi (avant : à la première phrase, sans erreur possible).
  function prepare(onProgress, signal) {
    if (!loading) loading = (async () => {
      await script(ORT + "ort.wasm.min.js"); await script(PHON + ".js"); if (!window.prononcer) await script(DICO);
      ort.env.wasm.wasmPaths = ORT; ort.env.wasm.numThreads = 1;
      ort.env.wasm.proxy = true;   // calcul dans un fil à part : la page ne se fige plus pendant chaque phrase
      config = JSON.parse(new TextDecoder().decode(await bytes(BASE + ".onnx.json", null, signal)));
      const modele = await unSeul(() => bytes(BASE + ".onnx", onProgress, signal), signal);
      session = await ort.InferenceSession.create(modele, { executionProviders: ["wasm"] });
      if (!phon) phon = await phonemiseur(signal);
      // Chauffe : une phrase calculée sans être jouée (la toute première d'un modèle est ~2 fois plus lente).
      try { await phrase("Bonjour.", 0); } catch (e) {}
    })();
    return loading.catch(e => { loading = null; throw e; });
  }

  async function ids(text, reprise = false) {
    if (phon && appels >= 40) phon = null;
    if (!phon) { phon = await phonemiseur(); appels = 0; }
    appels++;
    phon.out = null;
    try { phon.callMain(["-l", config.espeak.voice, "--input", JSON.stringify([{ text: (window.prononcer || (x => x))(text) }]), "--espeak_data", "/espeak-ng-data"]); }
    catch (e) { phon = null; if (reprise) throw e; return ids(text, true); }
    if (!phon.out) throw new Error("découpage en sons impossible");
    const j = JSON.parse(phon.out), ph = j.phonemes && (window.retoucherSons || (x => x))([].concat(...j.phonemes)), map = config.phoneme_id_map;
    if (!ph || !map) return j.phoneme_ids || [];
    const id = c => map[c] || [], out = [...id("^"), ...id("_")];
    for (const c of ph) { const x = map[c]; if (x) out.push(...x, ...id("_")); }
    return out.concat(id("$"));
  }

  // Un morceau -> fichier WAV (Blob). voix : nom de la voix dans le modèle (ex. « fr-32 »).
  // Le lore réunit jusqu'à 160 caractères par morceau : plusieurs phrases. Lues d'un bloc, le point se collait au mot
  // suivant (« finˈi.ʒə- », 0,1 s de blanc) ; chaque phrase est donc lue à part, comme à l'entraînement, puis les sons
  // sont mis bout à bout. Bords : 20 ms avant la parole, une fin selon la ponctuation (window.pauseFin).
  async function phrase(text, sid) {
    const x = await ids(text);
    const feeds = {
      input: new ort.Tensor("int64", BigInt64Array.from(x.map(BigInt)), [1, x.length]),
      input_lengths: new ort.Tensor("int64", BigInt64Array.from([BigInt(x.length)])),
      scales: new ort.Tensor("float32", Float32Array.from([window.HASARD_VOIX ?? config.inference.noise_scale, config.inference.length_scale, config.inference.noise_w])),
      sid: new ort.Tensor("int64", BigInt64Array.from([BigInt(sid)])),
    };
    const sr = config.audio.sample_rate, brut = (window.resserrer || (x => x))((await session.run(feeds)).output.data, sr);
    return window.rognerBords ? window.rognerBords(brut, sr, 20, window.pauseFin(text)) : brut;
  }
  async function dire(text, voix) {
    await prepare();
    const sid = config.speaker_id_map[voix] ?? 0, sr = config.audio.sample_rate;
    const morceaux = (String(text).match(/(?:[^.!?…]|\.(?=[\p{L}\d]))+[.!?…»"”)]*\s*/gu) || [text]).map(t => t.trim()).filter(t => /[\p{L}\d]/u.test(t));
    const parts = [];
    for (const t of morceaux.length ? morceaux : [text]) parts.push(await phrase(t, sid));
    const tout = new Float32Array(parts.reduce((n, p) => n + p.length, 0));
    let o = 0; for (const p of parts) { tout.set(p, o); o += p.length; }
    const pcm = (window.egaliser || (x => x))(tout);
    const b = new ArrayBuffer(44 + pcm.length * 2), v = new DataView(b), w = (o, t) => [...t].forEach((c, i) => v.setUint8(o + i, c.charCodeAt(0)));
    w(0, "RIFF"); v.setUint32(4, 36 + pcm.length * 2, true); w(8, "WAVEfmt "); v.setUint32(16, 16, true); v.setUint16(20, 1, true);
    v.setUint16(22, 1, true); v.setUint32(24, sr, true); v.setUint32(28, sr * 2, true); v.setUint16(32, 2, true); v.setUint16(34, 16, true);
    w(36, "data"); v.setUint32(40, pcm.length * 2, true);
    for (let i = 0; i < pcm.length; i++) v.setInt16(44 + i * 2, Math.max(-1, Math.min(1, pcm[i])) * 32767, true);
    return new Blob([b], { type: "audio/wav" });
  }

  window.VoixSite = { present, prepare, dire, taille: FILES[BASE + ".onnx"][1], nonGardees: () => nonGarde };
})();
