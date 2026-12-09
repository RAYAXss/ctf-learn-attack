"use client";

import { useEffect, useState } from "react";

type Petition = { id: number; body: string; createdAt: string };

export default function XssHardPlayground() {
  const [content, setContent] = useState("");
  const [petitions, setPetitions] = useState<Petition[]>([]);
  const [error, setError] = useState<string | null>(null);
  const [message, setMessage] = useState<string | null>(null);

  async function load() {
    const res = await fetch("/api/jouer/xss-hard/petition");
    const data = await res.json();
    setPetitions(data.petitions ?? []);
  }

  useEffect(() => {
    load();
  }, []);

  async function post(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    const res = await fetch("/api/jouer/xss-hard/petition", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ content }),
    });
    const data = await res.json();
    if (!res.ok) {
      setError(data.error);
      return;
    }
    setContent("");
    load();
  }

  async function transmettre(id: number) {
    const res = await fetch("/api/jouer/xss-hard/conseil", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ id }),
    });
    const data = await res.json();
    setMessage(
      data.leaked
        ? `🩸 Un membre du Conseil a été piégé ! Flag : ${data.flag}`
        : "Le Conseil a lu la pétition mais rien n'a fuité."
    );
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🏛️ Le Conseil Sous Scellés</h1>
      <p className="text-sm opacity-80">
        Dépose une pétition. Une liste noire filtre <code>&lt;script</code>, <code>onerror</code>,{" "}
        <code>onload</code> et <code>javascript:</code>. Une CSP est présente — vérifie bien ce
        qu&apos;elle autorise avant de conclure qu&apos;elle protège quoi que ce soit.
      </p>
      <form onSubmit={post} className="flex flex-col gap-2">
        <textarea
          className="min-h-24"
          value={content}
          onChange={(e) => setContent(e.target.value)}
          placeholder="rédige ta pétition..."
        />
        <button className="btn-primary self-start" type="submit">
          Déposer
        </button>
      </form>
      {error && <p className="flag-incorrect text-sm">{error}</p>}
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
      <div className="flex flex-col gap-2">
        {petitions.map((p) => (
          <div key={p.id} className="wood-panel flex items-center justify-between gap-3 p-3">
            <div className="parchment-panel flex-1 p-3 text-sm" dangerouslySetInnerHTML={{ __html: p.body }} />
            <button className="btn-ghost shrink-0" onClick={() => transmettre(p.id)}>
              🏛️ Transmettre au Conseil
            </button>
          </div>
        ))}
      </div>
    </div>
  );
}
