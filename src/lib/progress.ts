import { db } from "@/lib/db";
import { checkSubmission } from "@/lib/flag";

export const POTION_COST_RATIO = 0.5; // la potion magique coûte 50% des points du challenge

export async function getOrCreateProgress(userId: string, challengeId: string) {
  return db.challengeProgress.upsert({
    where: { userId_challengeId: { userId, challengeId } },
    update: {},
    create: { userId, challengeId },
  });
}

export type SubmitResult =
  | { status: "already_solved"; pointsAwarded: number }
  | { status: "correct"; pointsAwarded: number; hintUsed: boolean }
  | { status: "incorrect" };

export async function submitFlag(userId: string, slug: string, submitted: string): Promise<SubmitResult | { status: "not_found" }> {
  const challenge = await db.challenge.findUnique({ where: { slug } });
  if (!challenge) return { status: "not_found" };

  const progress = await getOrCreateProgress(userId, challenge.id);

  if (progress.solved) {
    return { status: "already_solved", pointsAwarded: progress.pointsAwarded };
  }

  const isCorrect = checkSubmission(submitted, challenge.flagHash);

  if (!isCorrect) {
    await db.challengeProgress.update({
      where: { userId_challengeId: { userId, challengeId: challenge.id } },
      data: { attempts: { increment: 1 } },
    });
    return { status: "incorrect" };
  }

  const pointsAwarded = progress.hintUsed
    ? Math.round(challenge.points * POTION_COST_RATIO)
    : challenge.points;

  await db.challengeProgress.update({
    where: { userId_challengeId: { userId, challengeId: challenge.id } },
    data: {
      solved: true,
      solvedAt: new Date(),
      pointsAwarded,
      attempts: { increment: 1 },
    },
  });

  return { status: "correct", pointsAwarded, hintUsed: progress.hintUsed };
}

export type HintResult =
  | { status: "not_found" }
  | { status: "already_solved" }
  | { status: "ok"; hint: string; pointsIfSolvedNow: number };

export async function usePotion(userId: string, slug: string): Promise<HintResult> {
  const challenge = await db.challenge.findUnique({ where: { slug } });
  if (!challenge) return { status: "not_found" };
  if (!challenge.hint) return { status: "not_found" };

  const progress = await getOrCreateProgress(userId, challenge.id);
  if (progress.solved) return { status: "already_solved" };

  if (!progress.hintUsed) {
    await db.challengeProgress.update({
      where: { userId_challengeId: { userId, challengeId: challenge.id } },
      data: { hintUsed: true, hintUsedAt: new Date() },
    });
  }

  return {
    status: "ok",
    hint: challenge.hint,
    pointsIfSolvedNow: Math.round(challenge.points * POTION_COST_RATIO),
  };
}

export async function getScoreboard(limit = 50) {
  const users = await db.user.findMany({
    select: {
      id: true,
      pseudo: true,
      createdAt: true,
      progress: { where: { solved: true }, select: { pointsAwarded: true, solvedAt: true } },
    },
  });

  return users
    .map((u) => ({
      pseudo: u.pseudo,
      total: u.progress.reduce((sum, p) => sum + p.pointsAwarded, 0),
      solved: u.progress.length,
      lastSolvedAt: u.progress.reduce<Date | null>((latest, p) => {
        if (!p.solvedAt) return latest;
        return !latest || p.solvedAt > latest ? p.solvedAt : latest;
      }, null),
    }))
    .filter((u) => u.solved > 0)
    .sort((a, b) => b.total - a.total || a.lastSolvedAt!.getTime() - b.lastSolvedAt!.getTime())
    .slice(0, limit);
}
