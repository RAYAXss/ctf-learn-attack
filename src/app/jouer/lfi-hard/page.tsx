"use client";

import { useState } from "react";

export default function LfiHardPlayground() {
  const [name, setName] = useState("edit-du-jour.txt");
  const [resolvedPath, setResolvedPath] = useState("");
  const [content, setContent] = useState("");

  async function load(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/lfi-hard?name=${encodeURIComponent(name)}`);
    const data = await res.json();
    setResolvedPath(data.resolvedPath);
    setContent(data.content);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🗄️ L&apos;Archiviste Méfiant</h1>
      <p className="text-sm opacity-80">
        Cette fois, un filtre anti-traversal retire toute occurrence de <code>../</code> — en une
        seule passe.
      </p>
      <form onSubmit={load} className="flex gap-2">
        <input className="flex-1" value={name} onChange={(e) => setName(e.target.value)} />
        <button className="btn-primary" type="submit">
          Ouvrir
        </button>
      </form>
      {resolvedPath && <p className="text-xs opacity-60">chemin résolu : {resolvedPath}</p>}
      {content && <pre className="parchment-panel overflow-x-auto p-4 text-sm whitespace-pre-wrap">{content}</pre>}
    </div>
  );
}
