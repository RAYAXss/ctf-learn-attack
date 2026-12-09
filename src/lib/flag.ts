import { createHash } from "crypto";

// Un flag valide est tout ce qui se trouve entre accolades, précédé du mot
// "flag" (insensible à la casse) : FLAG{...}, Flag{...}, flag{...}.
// On exige au moins un caractère non vide entre les accolades.
const FLAG_PATTERN = /flag\{[^{}]+\}/i;

/**
 * Extrait le premier flag au format FLAG{...} trouvé dans un texte soumis
 * (le joueur peut coller une phrase entière, pas seulement le flag nu).
 * Normalise le préfixe en "FLAG" majuscule pour le hash, quel que soit la
 * casse saisie — seul le contenu entre accolades compte vraiment.
 */
export function extractFlag(submitted: string): string | null {
  const match = submitted.match(FLAG_PATTERN);
  if (!match) return null;
  const inner = match[0].slice(match[0].indexOf("{"));
  return `FLAG${inner}`;
}

export function hashFlag(flag: string): string {
  return createHash("sha256").update(flag.trim()).digest("hex");
}

export function buildFlagHash(rawFlagWithBraces: string): string {
  // rawFlagWithBraces : "FLAG{...}" tel qu'il doit être soumis par le joueur.
  return hashFlag(rawFlagWithBraces);
}

export function checkSubmission(submitted: string, expectedHash: string): boolean {
  const flag = extractFlag(submitted);
  if (!flag) return false;
  return hashFlag(flag) === expectedHash;
}
