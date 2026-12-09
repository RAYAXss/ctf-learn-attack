"use client";

import { useState } from "react";

export default function SsrfPlayground() {
  const [url, setUrl] = useState("");
  const [result, setResult] = useState("");

  async function preview(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/ssrf/preview?url=${encodeURIComponent(url)}`);
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📯 Le Héraut Naïf</h1>
      <p className="text-sm opacity-80">
        Récupère côté serveur le contenu d&apos;une URL que tu fournis. Un service d&apos;administration
        existe sur cette appli, mais n&apos;est lié depuis aucune page visible.
      </p>
      <div
        dangerouslySetInnerHTML={{
          __html: "<!-- TODO avant prod : retirer la route de debug /api/jouer/ssrf/service-interne-x9f2 -->",
        }}
      />
      <form onSubmit={preview} className="flex gap-2">
        <input
          className="flex-1"
          placeholder="/chemin/a/previsualiser"
          value={url}
          onChange={(e) => setUrl(e.target.value)}
        />
        <button className="btn-primary" type="submit">
          Aperçu
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
