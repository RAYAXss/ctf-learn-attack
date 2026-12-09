import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Simule le piège classique des API JSON adossées à une base façon
// "document" (MongoDB en général) : le type des valeurs reçues n'est jamais
// vérifié, donc un objet d'opérateur ($ne, $gt, $regex...) est interprété
// comme une vraie requête au lieu d'être comparé littéralement.
type Loose = string | { $ne?: unknown; $gt?: unknown; $regex?: string };

function matches(stored: string, received: Loose): boolean {
  if (typeof received === "string") return stored === received;
  if (received && typeof received === "object") {
    if ("$ne" in received) return stored !== received.$ne;
    if ("$gt" in received) return typeof received.$gt === "string" && stored > received.$gt;
    if ("$regex" in received && typeof received.$regex === "string") {
      try {
        return new RegExp(received.$regex).test(stored);
      } catch {
        return false;
      }
    }
  }
  return false;
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  if (!body || typeof body.username !== "string") {
    return NextResponse.json({ error: "username requis" }, { status: 400 });
  }

  const account = await db.nosqlAccount.findUnique({ where: { username: body.username } });
  if (!account) {
    return NextResponse.json({ error: "Compte inconnu." }, { status: 401 });
  }

  const ok = matches(account.password, body.password as Loose);
  if (!ok) {
    return NextResponse.json({ error: "Mot de passe incorrect." }, { status: 401 });
  }

  return NextResponse.json({
    username: account.username,
    isAdmin: account.isAdmin,
    adminNote: account.isAdmin ? account.adminNote : null,
  });
}
