import { JSDOM, CookieJar } from "jsdom";

// Simule, sans jamais ouvrir de vrai navigateur ni sortir du conteneur, la
// visite d'un "bot admin" qui ouvre un contenu stocké avec un cookie de
// session secret. On vérifie ensuite si ce secret s'est retrouvé ailleurs
// dans le document rendu (titre, DOM...) — preuve qu'un script attaquant a
// bien lu `document.cookie` et l'a exfiltré, exactement comme un vrai vol de
// session XSS, mais entièrement contenu dans ce bac à sable serveur.
export function runAdminBot(storedHtml: string, secretCookieValue: string): { leaked: boolean } {
  const page = `<!DOCTYPE html><html><head><title>admin</title></head><body>${storedHtml}</body></html>`;
  const url = "https://chronos.local/admin";

  // Le cookie doit exister AVANT que jsdom ne parse/exécute le HTML : avec
  // `runScripts: "dangerously"`, un <script> inline s'exécute de façon
  // synchrone pendant la construction même du JSDOM. L'assigner après coup
  // (document.cookie = ...) arriverait trop tard pour un payload <script>
  // classique, qui ne verrait alors qu'un cookie vide.
  const cookieJar = new CookieJar();
  cookieJar.setCookieSync(`session=${secretCookieValue}`, url);

  const dom = new JSDOM(page, { runScripts: "dangerously", url, cookieJar });

  // Un vrai navigateur applique `autofocus` au chargement de la page ; jsdom
  // ne le fait pas automatiquement, on le simule explicitement ici.
  dom.window.document.querySelectorAll("[autofocus]").forEach((el) => {
    (el as unknown as HTMLElement).focus?.();
  });

  const finalHtml = dom.window.document.documentElement.outerHTML;
  dom.window.close();

  return { leaked: finalHtml.includes(secretCookieValue) };
}
