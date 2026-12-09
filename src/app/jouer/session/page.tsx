"use client";

import { useState } from "react";

export default function SessionPlayground() {
  const [username, setUsername] = useState("alice");
  const [password, setPassword] = useState("alicepass123");
  const [cookieValue, setCookieValue] = useState("");
  const [result, setResult] = useState("");

  async function login(e: React.FormEvent) {
    e.preventDefault();
    await fetch("/api/jouer/session/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    setCookieValue(document.cookie.match(/session_token=([^;]+)/)?.[1] ?? "");
  }

  function setTamperedCookie(value: string) {
    document.cookie = `session_token=${value}; path=/`;
    setCookieValue(value);
  }

  async function readDossier(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/session/dossier");
    setResult(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">🔏 Le Sceau Falsifiable</h1>
      <p className="text-sm opacity-80">
        Connecte-toi (<code>alice / alicepass123</code>), puis examine le cookie{" "}
        <code>session_token</code> — il n&apos;est pas signé.
      </p>
      <form onSubmit={login} className="wood-panel flex flex-col gap-2 p-4">
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="username" />
        <input value={password} onChange={(e) => setPassword(e.target.value)} placeholder="password" />
        <button className="btn-primary self-start" type="submit">
          Se connecter
        </button>
      </form>
      {cookieValue && (
        <div className="wood-panel flex flex-col gap-2 p-4">
          <p className="text-xs break-all opacity-70">cookie actuel : {cookieValue}</p>
          <p className="text-xs opacity-70">
            décodé :{" "}
            {(() => {
              try {
                return atob(cookieValue);
              } catch {
                return "(illisible)";
              }
            })()}
          </p>
          <input
            placeholder="colle ici ton cookie modifié (base64)"
            onChange={(e) => setTamperedCookie(e.target.value)}
          />
        </div>
      )}
      <form onSubmit={readDossier}>
        <button className="btn-primary" type="submit">
          📁 Consulter mon dossier
        </button>
      </form>
      {result && <pre className="wood-panel overflow-x-auto p-3 text-xs">{result}</pre>}
    </div>
  );
}
