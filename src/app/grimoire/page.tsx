import { getScoreboard } from "@/lib/progress";

export default async function ScoreboardPage() {
  const rows = await getScoreboard(100);

  return (
    <div className="flex flex-col gap-6">
      <h1 className="font-display text-3xl text-[var(--copper-light)]">📜 Le Grimoire des héros</h1>
      <div className="wood-panel overflow-x-auto">
        <table className="w-full text-left text-sm">
          <thead>
            <tr className="border-b border-black/30 text-[var(--copper-light)]">
              <th className="px-4 py-3">#</th>
              <th className="px-4 py-3">Aventurier</th>
              <th className="px-4 py-3">Quêtes résolues</th>
              <th className="px-4 py-3">Points</th>
            </tr>
          </thead>
          <tbody>
            {rows.length === 0 && (
              <tr>
                <td colSpan={4} className="px-4 py-6 text-center opacity-70">
                  Le grimoire est encore vierge — sois le premier héros à y inscrire ton nom.
                </td>
              </tr>
            )}
            {rows.map((r, i) => (
              <tr key={r.pseudo} className="border-b border-black/15">
                <td className="px-4 py-3">{i + 1}</td>
                <td className="px-4 py-3 font-display">🧙 {r.pseudo}</td>
                <td className="px-4 py-3">{r.solved}</td>
                <td className="px-4 py-3 text-[var(--copper-light)]">{r.total}</td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
