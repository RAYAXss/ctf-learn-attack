import { createHash } from "crypto";

// "Le Sceau Tronqué" : on ne publie que les 4 premiers hex (16 bits) du SHA-256
// d'un jeton secret, en guise de "preuve de possession" low-cost. 16 bits de
// sécurité se trouvent par force brute en quelques secondes.
const SECRET_TOKEN = "coupon-royal-x7f3q9";
const PUBLISHED_PREFIX = createHash("sha256").update(SECRET_TOKEN).digest("hex").slice(0, 4);

export function getPublishedPrefix() {
  return PUBLISHED_PREFIX;
}

export function checkCandidate(candidate: string): boolean {
  const hash = createHash("sha256").update(candidate).digest("hex");
  return hash.slice(0, 4) === PUBLISHED_PREFIX;
}
