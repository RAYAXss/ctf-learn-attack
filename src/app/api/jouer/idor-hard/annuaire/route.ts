import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Annuaire "pratique" qui fuite l'identifiant opaque (façon UUID) de
// n'importe qui à partir de son seul nom affiché — première étape d'une
// attaque BOLA : il faut d'abord trouver l'id avant de pouvoir l'exploiter.
export async function GET(req: NextRequest) {
  const nom = req.nextUrl.searchParams.get("nom") ?? "";
  const accounts = await db.idorAccount.findMany({
    where: { displayName: { contains: nom, mode: "insensitive" } },
    select: { id: true, displayName: true },
  });
  return NextResponse.json({ results: accounts });
}
