"use client";

import { useState } from "react";

export default function BlindTimePlayground() {
  const [code, setCode] = useState("");
  const [elapsedMs, setElapsedMs] = useState<number | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function check(e: React.FormEvent) {
    e.preventDefault();
    const start = performance.now();
    const res = await fetch(`/api/jouer/sqli-blind-time?code=${encodeURIComponent(code)}`);
    const data = await res.json();
    setElapsedMs(Math.round(performance.now() - start));
    setMessage(data.message);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">⏳ Le Sablier de l&apos;Alchimiste</h1>
      <p className="text-sm opacity-80">
        Vérifie un code promo. La réponse est toujours identique — seul le délai de réponse
        peut trahir une information.
      </p>
      <form onSubmit={check} className="flex gap-2">
        <input className="flex-1" placeholder="code promo" value={code} onChange={(e) => setCode(e.target.value)} />
        <button className="btn-primary" type="submit">
          Vérifier
        </button>
      </form>
      {message && (
        <p className="wood-panel p-3 text-sm">
          {message} <span className="opacity-60">({elapsedMs} ms)</span>
        </p>
      )}
    </div>
  );
}
