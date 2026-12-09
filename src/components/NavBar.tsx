"use client";

import Link from "next/link";
import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";

export default function NavBar() {
  const [pseudo, setPseudo] = useState<string | null | undefined>(undefined);
  const router = useRouter();

  useEffect(() => {
    fetch("/api/auth/me")
      .then((r) => r.json())
      .then((d) => setPseudo(d.user?.pseudo ?? null))
      .catch(() => setPseudo(null));
  }, []);

  async function logout() {
    await fetch("/api/auth/logout", { method: "POST" });
    setPseudo(null);
    router.push("/");
    router.refresh();
  }

  return (
    <header className="wood-panel sticky top-0 z-20 mx-3 mt-3 flex items-center justify-between gap-4 px-5 py-3 md:mx-6">
      <Link href="/" className="font-display flex items-baseline gap-2 text-xl text-[var(--copper-light)]">
        ⏳ CHRONOS
        <span className="hidden text-xs font-normal text-[var(--parchment-dim)] md:inline">
          la taverne hors du temps
        </span>
      </Link>
      <nav className="flex items-center gap-2 text-sm">
        <Link href="/quetes" className="btn-ghost">
          🗺️ Quêtes
        </Link>
        <Link href="/grimoire" className="btn-ghost">
          📜 Grimoire
        </Link>
        {pseudo === undefined ? null : pseudo ? (
          <>
            <span className="pill" style={{ background: "var(--potion-violet)", color: "#f3eaff" }}>
              🧙 {pseudo}
            </span>
            <button onClick={logout} className="btn-ghost">
              Quitter la taverne
            </button>
          </>
        ) : (
          <>
            <Link href="/connexion" className="btn-ghost">
              Connexion
            </Link>
            <Link href="/inscription" className="btn-primary">
              Rejoindre CHRONOS
            </Link>
          </>
        )}
      </nav>
    </header>
  );
}
