"use client";

import { useState } from "react";

type Row = Record<string, string | number | null>;

export default function SqliPlayground() {
  const [q, setQ] = useState("");
  const [rows, setRows] = useState<Row[]>([]);
  const [sql, setSql] = useState("");
  const [error, setError] = useState<string | null>(null);

  async function search(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/sqli/search?q=${encodeURIComponent(q)}`);
    const data = await res.json();
    setSql(data.sql);
    setError(data.error ?? null);
    setRows(data.rows ?? []);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🏺 L&apos;Échoppe Bavarde</h1>
      <p className="text-sm opacity-80">
        Recherche un article dans le catalogue de l&apos;échoppe. Les erreurs SQL sont affichées
        telles quelles — pratique pour une injection.
      </p>
      <form onSubmit={search} className="flex gap-2">
        <input
          className="flex-1"
          placeholder="rechercher un article..."
          value={q}
          onChange={(e) => setQ(e.target.value)}
        />
        <button className="btn-primary" type="submit">
          Chercher
        </button>
      </form>
      {sql && (
        <pre className="parchment-panel overflow-x-auto p-3 text-xs">{sql}</pre>
      )}
      {error && <p className="flag-incorrect text-sm">{error}</p>}
      <table className="wood-panel w-full text-left text-sm">
        <thead>
          <tr className="border-b border-black/30">
            {rows[0] &&
              Object.keys(rows[0]).map((k) => (
                <th key={k} className="px-3 py-2">
                  {k}
                </th>
              ))}
          </tr>
        </thead>
        <tbody>
          {rows.map((r, i) => (
            <tr key={i} className="border-b border-black/15">
              {Object.values(r).map((v, j) => (
                <td key={j} className="px-3 py-2">
                  {String(v)}
                </td>
              ))}
            </tr>
          ))}
        </tbody>
      </table>
    </div>
  );
}
