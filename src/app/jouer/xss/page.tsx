"use client";

import { useEffect, useState } from "react";

type Paste = { id: number; body: string; createdAt: string };

export default function XssPlayground() {
  const [content, setContent] = useState("");
  const [pastes, setPastes] = useState<Paste[]>([]);
  const [message, setMessage] = useState<string | null>(null);

  async function load() {
    const res = await fetch("/api/jouer/xss/paste");
    const data = await res.json();
    setPastes(data.pastes ?? []);
  }

  useEffect(() => {
    load();
  }, []);

  async function post(e: React.FormEvent) {
    e.preventDefault();
    await fetch("/api/jouer/xss/paste", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content }),
    });
    setContent("");
    load();
  }

  async function report(id: number) {
    const res = await fetch("/api/jouer/xss/report", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    const data = await res.json();
    setMessage(
      data.leaked
        ? `🩸 Le bot admin a été piégé ! Flag : ${data.flag}`
        : "Le bot admin a visité le paste mais rien n'a fuité."
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📜 Le Parchemin Partagé</h1>
      <p className="text-sm opacity-80">
        Un pastebin qui affiche le contenu sans échappement. Un bot admin relit les pastes
        signalés avec un cookie de session secret. Vole-le.
      </p>
      <form onSubmit={post} className="flex flex-col gap-2">
        <textarea
          className="min-h-24"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="colle ton paste ici..."
        />
        <div className="flex gap-2">
          <button className="btn-primary" type="submit">
            Publier
          </button>
          <button type="button" className="btn-ghost" onClick={load}>
            Rafraîchir la liste
          </button>
        </div>
      </form>
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
      <div className="flex flex-col gap-2">
        {pastes.map((p) => (
          <div key={p.id} className="wood-panel flex items-center justify-between gap-3 p-3">
            <div
              className="parchment-panel flex-1 p-3 text-sm"
              dangerouslySetInnerHTML={{ __html: p.body }}
            />
            <button className="btn-ghost shrink-0" onClick={() => report(p.id)}>
              🤖 Signaler au bot admin
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
