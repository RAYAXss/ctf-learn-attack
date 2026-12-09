"use client";

import { useState } from "react";

export default function LfiEasyPlayground() {
  const [filename, setFilename] = useState("almanach.txt");
  const [resolvedPath, setResolvedPath] = useState("");
  const [content, setContent] = useState("");

  async function load(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/lfi-easy?filename=${encodeURIComponent(filename)}`);
    const data = await res.json();
    setResolvedPath(data.resolvedPath);
    setContent(data.content);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📖 Le Scribe Négligent</h1>
      <p className="text-sm opacity-80">
        La bibliothèque joint ton nom de fichier au dossier de base... mais la fonction de jointure
        a un comportement surprenant avec les chemins absolus.
      </p>
      <form onSubmit={load} className="flex gap-2">
        <input className="flex-1" value={filename} onChange={(e) => setFilename(e.target.value)} />
        <button className="btn-primary" type="submit">
          Ouvrir
        </button>
      </form>
      {resolvedPath && <p className="text-xs opacity-60">chemin résolu : {resolvedPath}</p>}
      {content && <pre className="parchment-panel overflow-x-auto p-4 text-sm whitespace-pre-wrap">{content}</pre>}
    </div>
  );
}
