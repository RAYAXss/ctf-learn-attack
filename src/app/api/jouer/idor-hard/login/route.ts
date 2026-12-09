import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { verifyPassword } from "@/lib/auth";
import { signIdorToken } from "@/lib/challenges/idorHard";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const username = typeof body?.username === "string" ? body.username : "";
  const password = typeof body?.password === "string" ? body.password : "";

  const account = await db.idorAccount.findUnique({ where: { username } });
  if (!account || !(await verifyPassword(password, account.passwordHash))) {
    return NextResponse.json({ error: "Identifiants invalides." }, { status: 401 });
  }

  const token = await signIdorToken({ sub: account.id, username: account.username });
  return NextResponse.json({ token, id: account.id, username: account.username });
}
