"use client";

import { useState } from "react";

type Props = {
  slug: string;
  points: number;
  hasHint: boolean;
  initialSolved: boolean;
  initialHintUsed: boolean;
  initialPointsAwarded: number;
  isLoggedIn: boolean;
};

export default function ChallengePanel({
  slug,
  points,
  hasHint,
  initialSolved,
  initialHintUsed,
  initialPointsAwarded,
  isLoggedIn,
}: Props) {
  const [flag, setFlag] = useState("");
  const [solved, setSolved] = useState(initialSolved);
  const [hintUsed, setHintUsed] = useState(initialHintUsed);
  const [pointsAwarded, setPointsAwarded] = useState(initialPointsAwarded);
  const [hintText, setHintText] = useState<string | null>(null);
  const [message, setMessage] = useState<{ ok: boolean; text: string } | null>(null);
  const [busy, setBusy] = useState(false);

  const potionPoints = Math.round(points * 0.5);

  async function submit(e: React.FormEvent) {
    e.preventDefault();
    if (!isLoggedIn) {
      setMessage({ ok: false, text: "Connecte-toi pour soumettre un flag." });
      return;
    }
    setBusy(true);
    setMessage(null);
    const res = await fetch(`/api/challenges/${slug}/submit`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ flag }),
    });
    const data = await res.json();
    setBusy(false);

    if (!res.ok) {
      setMessage({ ok: false, text: data.error ?? "Erreur." });
      return;
    }
    if (data.status === "incorrect") {
      setMessage({ ok: false, text: "Flag incorrect. Réessaie." });
      return;
    }
    if (data.status === "already_solved" || data.status === "correct") {
      setSolved(true);
      setPointsAwarded(data.pointsAwarded);
      setMessage({
        ok: true,
        text:
          data.status === "already_solved"
            ? "Déjà résolue."
            : `Flag correct ! +${data.pointsAwarded} points${
                data.hintUsed ? " (potion bue : -50%)" : ""
              }.`,
      });
    }
  }

  async function drinkPotion() {
    if (!isLoggedIn) {
      setMessage({ ok: false, text: "Connecte-toi pour boire une potion." });
      return;
    }
    if (!confirm(`Boire la potion révèle un indice mais plafonne cette quête à ${potionPoints} points (au lieu de ${points}). Continuer ?`)) {
      return;
    }
    setBusy(true);
    const res = await fetch(`/api/challenges/${slug}/hint`, { method: "POST" });
    const data = await res.json();
    setBusy(false);
    if (!res.ok) {
      setMessage({ ok: false, text: data.error ?? "Erreur." });
      return;
    }
    setHintUsed(true);
    setHintText(data.hint);
  }

  if (solved) {
    return (
      <div className="wood-panel p-5">
        <p className="flag-correct font-display text-lg">✅ Quête résolue — {pointsAwarded} points</p>
      </div>
    );
  }

  return (
    <div className="wood-panel flex flex-col gap-4 p-5">
      <form onSubmit={submit} className="flex flex-col gap-2 sm:flex-row">
        <input
          className="flex-1"
          placeholder="FLAG{...}"
          value={flag}
          onChange={(e) => setFlag(e.target.value)}
        />
        <button type="submit" disabled={busy} className="btn-primary justify-center">
          Soumettre le flag
        </button>
      </form>

      {message && (
        <p className={message.ok ? "flag-correct" : "flag-incorrect"}>{message.text}</p>
      )}

      {hasHint && !hintText && (
        <button type="button" onClick={drinkPotion} disabled={busy} className="potion-btn self-start">
          <span className="potion-icon">🧪</span> Boire la potion magique (-50% → {potionPoints} pts)
        </button>
      )}

      {hintText && (
        <div className="parchment-panel p-4 text-sm">
          <p className="font-display mb-1 text-[var(--potion-violet)]">🧪 Indice de la potion</p>
          <p>{hintText}</p>
          <p className="mt-2 text-xs opacity-70">
            Cette quête ne rapportera plus que {potionPoints} points si tu la résous.
          </p>
        </div>
      )}
      {hintUsed && !hintText && (
        <p className="text-xs opacity-70">
          🧪 Potion déjà bue pour cette quête — elle ne rapportera que {potionPoints} points.
        </p>
      )}
    </div>
  );
}
