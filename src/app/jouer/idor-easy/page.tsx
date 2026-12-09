"use client";

import { useState } from "react";

export default function IdorEasyPlayground() {
  const [id, setId] = useState("1");
  const [result, setResult] = useState("");

  async function load(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/idor-easy/recu/${encodeURIComponent(id)}`);
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🧾 Les Reçus du Marchand</h1>
      <p className="text-sm opacity-80">
        Site sans aucune authentification. Chaque commande génère un reçu consultable par id.
      </p>
      <form onSubmit={load} className="flex gap-2">
        <input className="flex-1" value={id} onChange={(e) => setId(e.target.value)} />
        <button className="btn-primary" type="submit">
          Voir le reçu
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
