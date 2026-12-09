import { createHash } from "crypto";

// "Le Parchemin Allongé" : un contrôle d'accès fait maison, MAC = SHA256(SECRET || message).
// Ce n'est pas du HMAC : SHA-256 (comme MD5/SHA-1) est une construction de
// Merkle-Damgård, vulnérable à l'extension de longueur. Connaissant UN
// (message, mac) valide et la longueur du secret, on peut forger un NOUVEAU
// message étendu (avec le bourrage MD intercalé) et son mac valide, sans
// jamais connaître le secret lui-même.
const SECRET = Buffer.from("8f3a1c9d2e4b6071aa5c8d0e3f291b47", "hex"); // 16 octets
export const SECRET_LENGTH = SECRET.length;
export const ORIGINAL_MESSAGE = "role=guest";

export function getOracleChallenge() {
  const mac = createHash("sha256").update(Buffer.concat([SECRET, Buffer.from(ORIGINAL_MESSAGE, "utf8")])).digest("hex");
  return { message: ORIGINAL_MESSAGE, mac, secretLength: SECRET_LENGTH };
}

export function verifyForgedMessage(messageHex: string, mac: string): { ok: boolean; flag?: string } {
  let messageBytes: Buffer;
  try {
    messageBytes = Buffer.from(messageHex, "hex");
  } catch {
    return { ok: false };
  }
  const computed = createHash("sha256").update(Buffer.concat([SECRET, messageBytes])).digest("hex");
  if (computed !== mac) return { ok: false };

  // doit être un vrai message étendu (plus long que l'original) et accorder
  // les droits admin — le joueur n'a jamais pu demander ce message au serveur.
  const text = messageBytes.toString("latin1");
  const grantsAdmin = text.includes("role=admin");
  const isExtended = messageBytes.length > Buffer.from(ORIGINAL_MESSAGE, "utf8").length;
  if (!grantsAdmin || !isExtended) return { ok: false };

  return { ok: true, flag: "FLAG{sha256_sans_hmac_s_etend_comme_un_parchemin}" };
}
