import { NextResponse } from "next/server";
import { db } from "@/lib/db";
import { getSession } from "@/lib/auth";

// Authentifié... mais pas autorisé : être connecté suffit à consulter
// N'IMPORTE QUEL coffre, pas seulement le sien.
export async function GET(_req: Request, { params }: { params: Promise<{ id: string }> }) {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "Connecte-toi pour accéder aux coffres." }, { status: 401 });
  }
  const { id } = await params;
  const receipt = await db.idorReceipt.findFirst({ where: { id: Number(id), challengeTag: "idor" } });
  if (!receipt) return NextResponse.json({ error: "Coffre introuvable." }, { status: 404 });
  return NextResponse.json(receipt);
}
