"use client";

import { useState } from "react";

export default function SsrfEasyPlayground() {
  const [url, setUrl] = useState("/api/jouer/ssrf-easy/internal-admin");
  const [result, setResult] = useState("");

  async function preview(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/ssrf-easy/preview?url=${encodeURIComponent(url)}`);
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🔭 Le Portier Distrait</h1>
      <p className="text-sm opacity-80">
        Aperçu d&apos;URL sans aucune restriction de chemin. Un panneau d&apos;admin existe quelque
        part sur cette même application, jamais lié depuis aucune page.
      </p>
      <form onSubmit={preview} className="flex gap-2">
        <input className="flex-1" value={url} onChange={(e) => setUrl(e.target.value)} />
        <button className="btn-primary" type="submit">
          Aperçu
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
