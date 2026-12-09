"use client";

import { useState } from "react";

export default function LfiPlayground() {
  const [page, setPage] = useState("accueil.txt");
  const [resolvedPath, setResolvedPath] = useState("");
  const [content, setContent] = useState("");

  async function load(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/lfi?page=${encodeURIComponent(page)}`);
    const data = await res.json();
    setResolvedPath(data.resolvedPath);
    setContent(data.content);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📚 La Bibliothèque Interdite</h1>
      <p className="text-sm opacity-80">
        Affiche des pages via <code>?page=nom.txt</code>, sans jamais valider le chemin.
      </p>
      <form onSubmit={load} className="flex gap-2">
        <input className="flex-1" value={page} onChange={(e) => setPage(e.target.value)} />
        <button className="btn-primary" type="submit">
          Ouvrir
        </button>
      </form>
      {resolvedPath && <p className="text-xs opacity-60">chemin résolu : {resolvedPath}</p>}
      {content && <pre className="parchment-panel overflow-x-auto p-4 text-sm whitespace-pre-wrap">{content}</pre>}
    </div>
  );
}
