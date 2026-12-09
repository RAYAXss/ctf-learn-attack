// Fetch côté serveur volontairement limité à l'origine de l'appli elle-même
// (jamais une URL arbitraire sur Internet) : la leçon SSRF — atteindre une
// route "interne" non censée être publique — reste intacte, sans jamais
// exposer un relais ouvert vers le reste du web depuis l'infra partagée.
export const INTERNAL_SECRET = "chronos-internal-7f2a";

export function isSameOrigin(url: URL, ownOrigin: string): boolean {
  return url.origin === ownOrigin;
}

export async function relayFetch(targetUrl: string) {
  const res = await fetch(targetUrl, {
    headers: { "x-internal-token": INTERNAL_SECRET },
  });
  const text = await res.text();
  return { status: res.status, body: text };
}
