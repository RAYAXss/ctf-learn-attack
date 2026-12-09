import { NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { usePotion } from "@/lib/progress";

// "Boire la potion magique" : révèle l'indice, plafonne définitivement les
// points de ce challenge à 50% pour ce joueur (appliqué au prochain submit).
export async function POST(_req: Request, { params }: { params: Promise<{ slug: string }> }) {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "Connecte-toi pour boire une potion." }, { status: 401 });
  }

  const { slug } = await params;
  const result = await usePotion(session.userId, slug);

  if (result.status === "not_found") {
    return NextResponse.json({ error: "Pas d'indice pour cette quête." }, { status: 404 });
  }
  if (result.status === "already_solved") {
    return NextResponse.json({ error: "Déjà résolue, plus besoin de potion." }, { status: 409 });
  }

  return NextResponse.json({
    hint: result.hint,
    pointsIfSolvedNow: result.pointsIfSolvedNow,
  });
}
