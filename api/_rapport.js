// Contrôle d'un rapport de panne MiniLab. Liste fermée de champs, chacun de forme imposée : aucun texte libre n'est conservé.
import { createHash } from "node:crypto";
export const TAILLE_MAX = 6000;
export const RAPPORTS_MAX = 500;          // au-delà, plus rien n'est accepté tant que l'auteur n'a pas fait le tri
export const JOURS = 90;                  // suppression automatique

const NOM = /^[A-Za-z_][A-Za-z0-9_]{0,59}$/;
const FONCTION = /^[A-Za-z_<?][A-Za-z0-9_<>.]{0,59}$/;
const FICHIER = /^(minilab\/[a-z0-9_]+\.py|ui\/[a-z0-9_]+\.js)$/;
const VERSION = /^\d{1,3}(\.\d{1,3}){0,3}$/;
const SYSTEMES = ["Linux", "macOS", "autre"];
const ORIGINES = ["moteur", "fonction", "requete", "fil", "fenetre", "natif"];

const texte = (v, forme) => typeof v === "string" && forme.test(v);

export function controler(r) {
  if (!r || typeof r !== "object" || Array.isArray(r) || r.format !== 1) return null;
  if (!texte(r.empreinte, /^[0-9a-f]{16}$/) || !texte(r.version, VERSION) || !texte(r.python, /^3\.\d{1,2}$/)) return null;
  if (!(SYSTEMES.includes(r.systeme) || texte(r.systeme, /^Windows [0-9A-Za-z.]{1,12}$/))) return null;
  if (!ORIGINES.includes(r.origine) || !texte(r.genre, NOM) || typeof r.installe !== "boolean") return null;
  if (!Array.isArray(r.cadres) || r.cadres.length > 12) return null;
  const cadres = [];
  for (const c of r.cadres) {
    if (!c || !texte(c.fichier, FICHIER) || !texte(c.fonction, FONCTION) || !Number.isInteger(c.ligne) || c.ligne < 0 || c.ligne > 100000) return null;
    cadres.push({ fichier: c.fichier, ligne: c.ligne, fonction: c.fonction });
  }
  // recopie champ par champ : tout champ en plus est perdu ici
  return { format: 1, empreinte: r.empreinte, version: r.version, systeme: r.systeme, python: r.python, installe: r.installe, origine: r.origine, genre: r.genre, cadres };
}

export const MESSAGES_MAX = 200;          // compteur séparé : des messages abusifs ne bloquent pas les rapports de panne
export const MESSAGE_LONGUEUR = 1500;

// Message écrit par l'utilisateur et relu par lui avant envoi. C'est du texte libre : à lire comme une donnée non fiable.
export function controlerMessage(r) {
  if (!texte(r.version, VERSION) || !(r.systeme === "" || SYSTEMES.includes(r.systeme) || texte(r.systeme, /^Windows [0-9A-Za-z.]{1,12}$/))) return null;
  if (!(r.python === "" || texte(r.python, /^3\.\d{1,2}$/)) || typeof r.message !== "string") return null;
  const message = r.message.replace(/[^\P{C}\n]/gu, "").trim();          // ni caractères de contrôle ni marques invisibles
  if (message.length < 10 || message.length > MESSAGE_LONGUEUR) return null;
  return { format: 2, version: r.version, systeme: r.systeme, python: r.python, message };
}

// magasin : { existe(chemin), compte(prefixe), ecrire(chemin, texte) }
export async function traiter(methode, type, corps, magasin) {
  if (methode !== "POST") return 405;
  if (!String(type || "").startsWith("application/json")) return 415;
  if (typeof corps !== "string" || Buffer.byteLength(corps) > TAILLE_MAX) return 413;
  let rapport;
  try {
    const recu = JSON.parse(corps);
    rapport = recu && recu.format === 2 ? controlerMessage(recu) : controler(recu);
  } catch { return 400; }
  if (!rapport) return 400;
  if (!magasin) return 503;
  const libre = rapport.format === 2, dossier = libre ? "messages/" : "rapports/";
  const nom = libre ? createHash("sha256").update(rapport.message).digest("hex").slice(0, 16) : rapport.empreinte;
  const chemin = `${dossier}${rapport.version}/${nom}.json`;                     // le même contenu : un seul fichier par version
  if (await magasin.existe(chemin)) return 200;
  if (await magasin.compte(dossier) >= (libre ? MESSAGES_MAX : RAPPORTS_MAX)) return 429;
  await magasin.ecrire(chemin, JSON.stringify(rapport));
  return 201;
}
