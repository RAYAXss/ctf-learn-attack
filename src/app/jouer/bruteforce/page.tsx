"use client";

import { useState } from "react";

export default function BruteforcePlayground() {
  const [username, setUsername] = useState("admin");
  const [password, setPassword] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  async function login(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/bruteforce/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    setMessage(res.ok ? `✅ ${data.flag}` : `❌ ${data.error}`);
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🚪 La Porte sans Verrou</h1>
      <p className="text-sm opacity-80">
        Aucune limite de tentatives sur ce formulaire de connexion. Wordlist fournie :{" "}
        <a href="/wordlist.txt" className="underline">
          /wordlist.txt
        </a>
        .
      </p>
      <form onSubmit={login} className="flex flex-col gap-2">
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="username" />
        <input value={password} onChange={(e) => setPassword(e.target.value)} placeholder="password" />
        <button className="btn-primary self-start" type="submit">
          Se connecter
        </button>
      </form>
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
    </div>
  );
}
