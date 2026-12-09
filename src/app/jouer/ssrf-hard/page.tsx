"use client";

import { useState } from "react";

export default function SsrfHardPlayground() {
  const [url, setUrl] = useState("/api/jouer/ssrf-hard/internal-admin");
  const [result, setResult] = useState("");

  async function preview(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/ssrf-hard/preview?url=${encodeURIComponent(url)}`);
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🚪 Le Portier Soupçonneux</h1>
      <p className="text-sm opacity-80">
        Cette fois, une vraie liste noire bloque les chemins contenant <code>internal</code>,{" "}
        <code>admin</code>, <code>127.0.0.1</code> ou <code>localhost</code>. Le service existe
        peut-être sous un autre nom...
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
