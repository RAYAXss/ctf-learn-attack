import posix from "path/posix";

// --- "lfi" (Normal) : concaténation naïve + traversal classique ---------
export function resolveNormal(userInput: string): string {
  const BASE = "/app/pages/";
  return posix.normalize(BASE + userInput);
}

// --- "lfi-easy" (Facile) : reproduit fidèlement os.path.join (Python) ---
// Contrairement à Node, Python ignore TOTALEMENT le premier argument dès que
// le second est un chemin absolu. On réplique ce comportement exact.
export function pythonStyleJoin(base: string, userPath: string): string {
  if (userPath.startsWith("/")) return posix.normalize(userPath);
  return posix.normalize(posix.join(base, userPath));
}

// --- "lfi-hard" (Difficile) : filtre anti-traversal en une seule passe --
export function cleanSinglePass(name: string): string {
  return name.replace(/\.\.\//g, "");
}
export function resolveHard(userInput: string): string {
  const BASE = "/app/archives/";
  const cleaned = cleanSinglePass(userInput);
  return posix.normalize(BASE + cleaned);
}
