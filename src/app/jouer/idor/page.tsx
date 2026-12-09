"use client";

import { useState } from "react";

export default function IdorPlayground() {
  const [id, setId] = useState("1");
  const [result, setResult] = useState("");

  async function load(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/idor/coffre/${encodeURIComponent(id)}`);
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🧰 Le Coffre du Voisin</h1>
      <p className="text-sm opacity-80">
        Connecte-toi d&apos;abord sur CHRONOS, puis consulte un coffre par son id — il faut être
        connecté, mais rien ne vérifie que le coffre t&apos;appartient.
      </p>
      <form onSubmit={load} className="flex gap-2">
        <input className="flex-1" value={id} onChange={(e) => setId(e.target.value)} />
        <button className="btn-primary" type="submit">
          Ouvrir le coffre
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
