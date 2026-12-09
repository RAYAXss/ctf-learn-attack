import { createHash } from "crypto";

// "Le Sceau de Boue" : un mot de passe faible, haché en MD5 sans sel.
// MD5 est rapide et non salé : une wordlist suffit à le casser en un instant.
const SECRET_WORD = "fantome77";
export const PUBLISHED_HASH = createHash("md5").update(SECRET_WORD).digest("hex");

export function checkGuess(guess: string): boolean {
  return createHash("md5").update(guess).digest("hex") === PUBLISHED_HASH;
}
