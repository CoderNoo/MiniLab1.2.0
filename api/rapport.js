// Réception des rapports de panne : écriture seule, dans un espace privé. Aucune lecture possible par cette adresse.
import { head, list, put, BlobNotFoundError } from "@vercel/blob";
import { traiter, JOURS, RAPPORTS_MAX, TAILLE_MAX } from "./_rapport.js";

const magasin = process.env.BLOB_READ_WRITE_TOKEN || process.env.BLOB_STORE_ID ? {
  async existe(chemin) {
    try { await head(chemin); return true; } catch (e) { if (e instanceof BlobNotFoundError) return false; throw e; }
  },
  async compte(prefixe) { return (await list({ prefix: prefixe, limit: RAPPORTS_MAX })).blobs.length; },
  async ecrire(chemin, texte) {
    await put(chemin, texte, { access: "private", contentType: "application/json", addRandomSuffix: false, ttlDays: JOURS });
  },
} : null;

export default {
  async fetch(requete) {
    let code = 500;
    try {
      const annonce = Number(requete.headers.get("content-length") || 0);
      const corps = requete.method === "POST" && annonce <= TAILLE_MAX ? await requete.text() : null;
      code = await traiter(requete.method, requete.headers.get("content-type"), corps, magasin);
    } catch (e) {
      console.error("rapport refusé :", e.name);                   // jamais le contenu dans les journaux
    }
    return new Response(null, { status: code, headers: { "Cache-Control": "no-store", "X-Content-Type-Options": "nosniff" } });
  },
};
