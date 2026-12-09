"use client";

import { useEffect, useState } from "react";

export default function HashMd5Playground() {
  const [hash, setHash] = useState("");
  const [guess, setGuess] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/jouer/hash-md5")
      .then((r) => r.json())
      .then((d) => setHash(d.publishedHash));
  }, []);

  async function crack(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/hash-md5/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ guess }),
    });
    const data = await res.json();
    setMessage(data.ok ? `✅ Trouvé ! Flag : ${data.flag}` : "❌ Ce n'est pas le bon mot.");
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🪙 Le Sceau de Boue</h1>
      <p className="text-sm opacity-80">
        Un mot de passe faible a été haché en MD5, sans sel. MD5 est rapide à calculer : une
        wordlist suffit généralement à le retrouver.
      </p>
      <p className="wood-panel break-all p-3 text-xs">hash publié (MD5) : {hash}</p>
      <form onSubmit={crack} className="flex gap-2">
        <input
          className="flex-1"
          placeholder="ton hypothèse (mot de passe en clair)"
          value={guess}
          onChange={(e) => setGuess(e.target.value)}
        />
        <button className="btn-primary" type="submit">
          Vérifier
        </button>
      </form>
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
    </div>
  );
}
