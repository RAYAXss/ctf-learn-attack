"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";

type Props = { mode: "login" | "register" };

export default function AuthForm({ mode }: Props) {
  const [pseudo, setPseudo] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const router = useRouter();

  async function onSubmit(e: React.FormEvent) {
    e.preventDefault();
    setError(null);
    setLoading(true);
    const url = mode === "login" ? "/api/auth/login" : "/api/auth/register";
    const payload = mode === "login" ? { email, password } : { pseudo, email, password };

    const res = await fetch(url, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    const data = await res.json();
    setLoading(false);

    if (!res.ok) {
      setError(data.error ?? "Une erreur est survenue.");
      return;
    }
    router.push("/quetes");
    router.refresh();
  }

  return (
    <form onSubmit={onSubmit} className="wood-panel mx-auto flex max-w-sm flex-col gap-4 p-6">
      <h1 className="font-display text-xl text-[var(--copper-light)]">
        {mode === "login" ? "Entrer dans la taverne" : "Rejoindre CHRONOS"}
      </h1>

      {mode === "register" && (
        <label className="flex flex-col gap-1 text-sm">
          Pseudo d&apos;aventurier
          <input value={pseudo} onChange={(e) => setPseudo(e.target.value)} required maxLength={24} />
        </label>
      )}

      <label className="flex flex-col gap-1 text-sm">
        Email
        <input
          type="email"
          value={email}
          onChange={(e) => setEmail(e.target.value)}
          required
          autoComplete="email"
        />
      </label>

      <label className="flex flex-col gap-1 text-sm">
        Mot de passe
        <input
          type="password"
          value={password}
          onChange={(e) => setPassword(e.target.value)}
          required
          minLength={8}
          autoComplete={mode === "login" ? "current-password" : "new-password"}
        />
      </label>

      {error && <p className="flag-incorrect text-sm">{error}</p>}

      <button type="submit" disabled={loading} className="btn-primary justify-center">
        {loading ? "..." : mode === "login" ? "Entrer" : "Créer mon compte"}
      </button>
    </form>
  );
}
