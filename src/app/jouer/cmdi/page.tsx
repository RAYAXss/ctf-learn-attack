"use client";

import { useState } from "react";

export default function CmdiPlayground() {
  const [host, setHost] = useState("");
  const [output, setOutput] = useState("");

  async function run(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/cmdi", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ host }),
    });
    const data = await res.json();
    setOutput(data.output);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📯 Le Page aux Ordres</h1>
      <p className="text-sm opacity-80">
        Exécute un <code>ping</code> sur l&apos;hôte saisi. Environnement simulé et isolé — aucune
        vraie commande système n&apos;est jamais lancée, mais le piège (concaténation non filtrée)
        est bien réel.
      </p>
      <form onSubmit={run} className="flex gap-2">
        <input className="flex-1" placeholder="hôte" value={host} onChange={(e) => setHost(e.target.value)} />
        <button className="btn-primary" type="submit">
          Ping
        </button>
      </form>
      {output && <pre className="wood-panel overflow-x-auto p-3 text-xs whitespace-pre-wrap">{output}</pre>}
    </div>
  );
}
