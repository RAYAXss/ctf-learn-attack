"use client";

import { useEffect, useState } from "react";

export default function HashExtPlayground() {
  const [oracle, setOracle] = useState<{ message: string; mac: string; secretLength: number } | null>(null);
  const [messageHex, setMessageHex] = useState("");
  const [mac, setMac] = useState("");
  const [message, setMessage] = useState<string | null>(null);

  useEffect(() => {
    fetch("/api/jouer/hash-ext")
      .then((r) => r.json())
      .then(setOracle);
  }, []);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    const res = await fetch("/api/jouer/hash-ext/verify", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ messageHex, mac }),
    });
    const data = await res.json();
    setMessage(data.ok ? `✅ Message forgé accepté ! Flag : ${data.flag}` : "❌ Rejeté par l'oracle.");
  }

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📜 Le Parchemin Allongé</h1>
      <p className="text-sm opacity-80">
        Un contrôle d&apos;accès maison calcule <code>MAC = SHA256(SECRET || message)</code> — ce
        n&apos;est pas du HMAC. SHA-256 est une construction de Merkle–Damgård, vulnérable à
        l&apos;extension de longueur : à partir d&apos;un (message, mac) valide et de la longueur
        du secret, on peut forger un nouveau message étendu (avec le bourrage MD intercalé) et son
        mac valide, sans jamais connaître le secret. Un outil comme <code>hashpump</code> ou{" "}
        <code>hlextend</code> fait ce calcul pour toi ; ajoute <code>role=admin</code> au message
        étendu.
      </p>
      {oracle && (
        <div className="wood-panel flex flex-col gap-1 p-3 text-xs break-all">
          <p>message original : {oracle.message}</p>
          <p>mac (SHA-256 hex) : {oracle.mac}</p>
          <p>longueur du secret (octets) : {oracle.secretLength}</p>
        </div>
      )}
      <form onSubmit={submit} className="flex flex-col gap-2">
        <input
          placeholder="messageHex (message étendu forgé, en hexadécimal)"
          value={messageHex}
          onChange={(e) => setMessageHex(e.target.value)}
        />
        <input placeholder="mac forgé (sha256 hex)" value={mac} onChange={(e) => setMac(e.target.value)} />
        <button className="btn-primary self-start" type="submit">
          Soumettre à l&apos;oracle
        </button>
      </form>
      {message && <p className="wood-panel p-3 text-sm">{message}</p>}
    </div>
  );
}
