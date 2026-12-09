import Link from "next/link";
import { notFound } from "next/navigation";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import { db } from "@/lib/db";
import { getSession } from "@/lib/auth";
import { DIFFICULTY_LABEL, DIFFICULTY_COLOR } from "@/lib/display";
import ChallengePanel from "@/components/ChallengePanel";

export default async function ChallengePage({
  params,
}: {
  params: Promise<{ slug: string }>;
}) {
  const { slug } = await params;
  const challenge = await db.challenge.findUnique({
    where: { slug },
    include: { category: true },
  });
  if (!challenge) notFound();

  const session = await getSession();
  const progress = session
    ? await db.challengeProgress.findUnique({
        where: { userId_challengeId: { userId: session.userId, challengeId: challenge.id } },
      })
    : null;

  return (
    <article className="flex flex-col gap-6">
      <Link href="/quetes" className="text-sm opacity-70">
        ← Retour aux quêtes
      </Link>

      <header className="flex flex-col gap-2">
        <div className="flex flex-wrap gap-2">
          <span className="pill" style={{ background: challenge.category.color, color: "#1b1206" }}>
            {challenge.category.icon} {challenge.category.label}
          </span>
          <span className="pill" style={{ background: "rgba(0,0,0,0.3)" }}>
            {challenge.attackType}
          </span>
          <span
            className="pill"
            style={{ background: DIFFICULTY_COLOR[challenge.difficulty], color: "#1b1206" }}
          >
            {DIFFICULTY_LABEL[challenge.difficulty]}
          </span>
          <span className="pill" style={{ background: "rgba(0,0,0,0.3)" }}>
            {challenge.points} pts
          </span>
        </div>
        <h1 className="font-display text-3xl text-[var(--copper-light)]">{challenge.title}</h1>
        <p className="text-[var(--parchment-dim)]">{challenge.tagline}</p>
        {challenge.playPath && (
          <Link href={challenge.playPath} target="_blank" className="btn-primary self-start">
            ⚔️ Affronter ce défi
          </Link>
        )}
      </header>

      <ChallengePanel
        slug={challenge.slug}
        points={challenge.points}
        hasHint={Boolean(challenge.hint)}
        initialSolved={progress?.solved ?? false}
        initialHintUsed={progress?.hintUsed ?? false}
        initialPointsAwarded={progress?.pointsAwarded ?? 0}
        isLoggedIn={Boolean(session)}
      />

      <section className="parchment-panel prose prose-sm max-w-none p-6 prose-headings:font-display prose-headings:text-[var(--wood)]">
        <h2>Résumé</h2>
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{challenge.summary}</ReactMarkdown>
        <h2>Sous-types</h2>
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{challenge.subtypes}</ReactMarkdown>
        <h2>Exploitation</h2>
        <ReactMarkdown remarkPlugins={[remarkGfm]}>{challenge.body}</ReactMarkdown>
      </section>

      {progress?.solved ? (
        <section className="parchment-panel prose prose-sm max-w-none p-6 prose-headings:font-display prose-headings:text-[var(--wood)]">
          <h2>🛡️ Défense</h2>
          <ReactMarkdown remarkPlugins={[remarkGfm]}>{challenge.defense}</ReactMarkdown>
        </section>
      ) : (
        <section className="wood-panel p-6 text-center text-sm opacity-70">
          🔒 La section Défense se débloque une fois le flag soumis avec succès.
        </section>
      )}
    </article>
  );
}
