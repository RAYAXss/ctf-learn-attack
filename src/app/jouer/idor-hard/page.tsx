"use client";

import { useState } from "react";

export default function IdorHardPlayground() {
  const [username, setUsername] = useState("alice");
  const [password, setPassword] = useState("alicepass123");
  const [token, setToken] = useState("");
  const [nom, setNom] = useState("");
  const [annuaire, setAnnuaire] = useState("");
  const [targetId, setTargetId] = useState("");
  const [dossier, setDossier] = useState("");

  async function login(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/idor-hard/login", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ username, password }),
    });
    const data = await res.json();
    setToken(data.token ?? "");
  }

  async function searchAnnuaire(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/idor-hard/annuaire?nom=${encodeURIComponent(nom)}`);
    setAnnuaire(JSON.stringify(await res.json(), null, 2));
  }

  async function readDossier(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch(`/api/jouer/idor-hard/registre/${encodeURIComponent(targetId)}`, {
      headers: { Authorization: `Bearer ${token}` },
    });
    setDossier(JSON.stringify(await res.json(), null, 2));
  }

  return (
    <div className="flex flex-col gap-6">
      <h1 className="font-display text-2xl">🏰 Le Registre du Chancelier</h1>
      <p className="text-sm opacity-80">
        Comptes de test : <code>alice / alicepass123</code>, <code>bob / bobpass123</code>.
      </p>

      <form onSubmit={login} className="wood-panel flex flex-col gap-2 p-4">
        <h2 className="font-display text-lg">1. Connexion</h2>
        <input value={username} onChange={(e) => setUsername(e.target.value)} placeholder="username" />
        <input value={password} onChange={(e) => setPassword(e.target.value)} placeholder="password" />
        <button className="btn-primary self-start" type="submit">
          Se connecter
        </button>
        {token && <p className="text-xs break-all opacity-70">token : {token}</p>}
      </form>

      <form onSubmit={searchAnnuaire} className="wood-panel flex flex-col gap-2 p-4">
        <h2 className="font-display text-lg">2. Annuaire</h2>
        <input value={nom} onChange={(e) => setNom(e.target.value)} placeholder="nom à rechercher (ex: Chancelier)" />
        <button className="btn-primary self-start" type="submit">
          Rechercher
        </button>
        {annuaire && <pre className="parchment-panel overflow-x-auto p-3 text-xs">{annuaire}</pre>}
      </form>

      <form onSubmit={readDossier} className="wood-panel flex flex-col gap-2 p-4">
        <h2 className="font-display text-lg">3. Lire un dossier (registre)</h2>
        <input value={targetId} onChange={(e) => setTargetId(e.target.value)} placeholder="id cible" />
        <button className="btn-primary self-start" type="submit">
          Lire
        </button>
        {dossier && <pre className="parchment-panel overflow-x-auto p-3 text-xs">{dossier}</pre>}
      </form>
    </div>
  );
}
