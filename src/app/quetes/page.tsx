import Link from "next/link";
import { db } from "@/lib/db";
import { getSession } from "@/lib/auth";
import { DIFFICULTY_LABEL, DIFFICULTY_COLOR } from "@/lib/display";

export default async function QuestsPage() {
  const [categories, session] = await Promise.all([
    db.category.findMany({
      orderBy: { order: "asc" },
      include: { challenges: { orderBy: { order: "asc" } } },
    }),
    getSession(),
  ]);

  const solvedIds = session
    ? new Set(
        (
          await db.challengeProgress.findMany({
            where: { userId: session.userId, solved: true },
            select: { challengeId: true },
          })
        ).map((p) => p.challengeId)
      )
    : new Set<string>();

  return (
    <div className="flex flex-col gap-10">
      <h1 className="font-display text-3xl text-[var(--copper-light)]">🗺️ Les quêtes</h1>

      {categories.map((cat) => (
        <section key={cat.id} className="flex flex-col gap-3">
          <h2 className="font-display flex items-center gap-2 text-xl" style={{ color: cat.color }}>
            <span>{cat.icon}</span> {cat.label}
          </h2>
          <div className="grid gap-3 md:grid-cols-2">
            {cat.challenges.map((ch) => {
              const solved = solvedIds.has(ch.id);
              return (
                <Link
                  key={ch.id}
                  href={`/quetes/${ch.slug}`}
                  className="wood-panel flex flex-col gap-2 p-4 transition hover:brightness-110"
                  style={{ borderLeft: `4px solid ${DIFFICULTY_COLOR[ch.difficulty]}` }}
                >
                  <div className="flex items-center justify-between gap-2">
                    <span className="font-display text-lg">{ch.title}</span>
                    {solved && <span title="Résolue">✅</span>}
                  </div>
                  <p className="text-sm text-[var(--parchment-dim)]">{ch.attackType}</p>
                  <div className="flex flex-wrap gap-2">
                    <span
                      className="pill"
                      style={{ background: DIFFICULTY_COLOR[ch.difficulty], color: "#1b1206" }}
                    >
                      {DIFFICULTY_LABEL[ch.difficulty]}
                    </span>
                    <span className="pill" style={{ background: "rgba(0,0,0,0.25)" }}>
                      {ch.points} pts
                    </span>
                  </div>
                </Link>
              );
            })}
          </div>
        </section>
      ))}
    </div>
  );
}
