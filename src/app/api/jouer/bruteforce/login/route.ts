import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Aucune limite de tentatives, volontairement : la leçon porte sur
// l'absence de rate-limit face à un mot de passe faible, pas sur un vrai
// piratage d'infrastructure.
export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const username = typeof body?.username === "string" ? body.username : "";
  const password = typeof body?.password === "string" ? body.password : "";

  const account = await db.bruteforceAccount.findUnique({ where: { username } });
  if (!account || account.password !== password) {
    return NextResponse.json({ error: "Identifiants invalides." }, { status: 401 });
  }
  return NextResponse.json({ ok: true, flag: account.flagNote });
}
