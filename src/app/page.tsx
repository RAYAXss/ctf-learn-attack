import Link from "next/link";
import { db } from "@/lib/db";

export default async function HomePage() {
  const [challengeCount, totalPoints] = await Promise.all([
    db.challenge.count(),
    db.challenge.aggregate({ _sum: { points: true } }),
  ]);

  return (
    <div className="flex flex-col gap-10">
      <section className="wood-panel flex flex-col gap-4 px-6 py-10 text-center md:px-12">
        <p className="text-sm tracking-[0.3em] text-[var(--copper-light)] uppercase">
          CTF public · cryptographie & sécurité web
        </p>
        <h1 className="font-display text-4xl text-[var(--parchment)] md:text-5xl">
          ⏳ CHRONOS
        </h1>
        <p className="mx-auto max-w-2xl text-[var(--parchment-dim)]">
          Une taverne hors du temps où chaque quête cache une faille de sécurité réelle :
          cryptographie cassée, injections, contrôles d&apos;accès brisés... Résous-les pour
          gagner des points, ou bois une <strong className="text-[var(--potion-violet-glow)]">potion
          magique</strong> si tu es bloqué — elle révèle un indice, mais divise par deux les
          points de la quête.
        </p>
        <div className="mt-2 flex flex-wrap justify-center gap-3">
          <Link href="/quetes" className="btn-primary">
            🗺️ Voir les quêtes ({challengeCount})
          </Link>
          <Link href="/inscription" className="btn-ghost">
            Rejoindre CHRONOS
          </Link>
        </div>
        <p className="text-xs text-[var(--parchment-dim)]">
          {totalPoints._sum.points ?? 0} points à gagner au total · scoreboard public dans le{" "}
          <Link href="/grimoire" className="underline">
            Grimoire des héros
          </Link>
        </p>
      </section>

      <section className="grid gap-4 md:grid-cols-3">
        <div className="parchment-panel p-5">
          <h2 className="font-display mb-2 text-lg">🧪 Injection</h2>
          <p className="text-sm">
            SQLi (in-band, blind booléenne, blind temporelle, NoSQL), XSS, injection de commande
            simulée.
          </p>
        </div>
        <div className="parchment-panel p-5">
          <h2 className="font-display mb-2 text-lg">🗝️ Accès, réseau & secrets</h2>
          <p className="text-sm">
            LFI, SSRF contenu, IDOR/BOLA, brute force, attaques de session — et un rayon entier
            de cryptographie cassée (César à RSA).
          </p>
        </div>
        <div className="parchment-panel p-5">
          <h2 className="font-display mb-2 text-lg">🧙 La potion magique</h2>
          <p className="text-sm">
            Chaque quête difficile cache un indice. Le boire coûte <strong>50% des points</strong>{" "}
            de la quête, pour toujours — réfléchis avant de déboucher la fiole.
          </p>
        </div>
      </section>
    </div>
  );
}
