"use client";

import { useEffect, useState } from "react";

export default function HashTruncPlayground() {
  const [prefix, setPrefix] = useState("");
  const [candidate, setCandidate] = useState("");
  const [message, setMessage] = useState<string | null>(null);
  const [tries, setTries] = useState(0);

  useEffect(() => {
    fetch("/api/jouer/hash-trunc")
      .then((r) => r.json())
      .then((d) => setPrefix(d.publishedPrefix));
  }, []);

  async function verify(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/hash-trunc/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ candidate }),
    });
    const data = await res.json();
    setTries((t) => t + 1);
    setMessage(data.ok ? `✅ Collision trouvée ! Flag : ${data.flag}` : "❌ Préfixe différent.");
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🧩 Le Sceau Tronqué</h1>
      <p className="text-sm opacity-80">
        En guise de « preuve de possession » peu coûteuse, le garde ne publie que les 4 premiers
        caractères hexadécimaux (16 bits) du SHA-256 d&apos;un jeton secret. 16 bits se trouvent
        par force brute en quelques secondes — automatise ta recherche.
      </p>
      <p className="wood-panel p-3 text-sm">préfixe publié (SHA-256, 4 hex) : <strong>{prefix}</strong></p>
      <form onSubmit={verify} className="flex gap-2">
        <input
          className="flex-1"
          placeholder="candidat (texte dont le SHA-256 doit commencer par ce préfixe)"
          value={candidate}
          onChange={(e) => setCandidate(e.target.value)}
        />
        <button className="btn-primary" type="submit">
          Vérifier
        </button>
      </form>
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
      <p className="text-xs opacity-60">tentatives via ce formulaire : {tries} (automatise plutôt l&apos;appel à l&apos;API)</p>
    </div>
  );
}
