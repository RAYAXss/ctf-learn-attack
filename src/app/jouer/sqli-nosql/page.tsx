"use client";

import { useState } from "react";

export default function NosqlPlayground() {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("");
  const [result, setResult] = useState<string | null>(null);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    let parsedPassword: unknown = password;
    try {
      parsedPassword = JSON.parse(password);
    } catch {
      // reste une simple chaîne si ce n'est pas du JSON valide
    }
    const res = await fetch("/api/jouer/sqli-nosql/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password: parsedPassword }),
    });
    const data = await res.json();
    setResult(JSON.stringify(data, null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📖 Le Grimoire Sans Loi</h1>
      <p className="text-sm opacity-80">
        API JSON : POST username/password. Le champ mot de passe accepte aussi un objet JSON brut
        (ex. <code>{"{\"$ne\": null}"}</code>) — le type reçu n&apos;est jamais vérifié.
      </p>
      <form onSubmit={submit} className="flex flex-col gap-2">
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="username" />
        <input
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          placeholder='mot de passe, ou {"$ne": null}'
        />
        <button className="btn-primary self-start" type="submit">
          Se connecter
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
