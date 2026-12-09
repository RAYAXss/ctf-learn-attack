"use client";

import { useState } from "react";

export default function BlindBoolPlayground() {
  const [sku, setSku] = useState("");
  const [result, setResult] = useState<string | null>(null);

  async function check(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/sqli-blind-bool?sku=${encodeURIComponent(sku)}`);
    const data = await res.json();
    setResult(data.available ? "✅ Disponible" : "❌ Indisponible");
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🔨 Le Forgeron Silencieux</h1>
      <p className="text-sm opacity-80">
        Entre une référence (SKU). Le forgeron ne répond que par &quot;Disponible&quot; ou
        &quot;Indisponible&quot; — jamais d&apos;erreur, jamais de contenu.
      </p>
      <form onSubmit={check} className="flex gap-2">
        <input className="flex-1" placeholder="SKU" value={sku} onChange={(e) => setSku(e.target.value)} />
        <button className="btn-primary" type="submit">
          Vérifier
        </button>
      </form>
      {result && <p className="wood-panel p-3 text-lg">{result}</p>}
    </div>
  );
}
