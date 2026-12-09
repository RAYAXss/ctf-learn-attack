import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Cookie "maison" volontairement non signé : juste du JSON en base64,
// librement modifiable côté client.
export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const username = typeof body?.username === "string" ? body.username : "";
  const password = typeof body?.password === "string" ? body.password : "";

  const account = await db.sessionDemoAccount.findUnique({ where: { username } });
  if (!account || account.password !== password) {
    return NextResponse.json({ error: "Identifiants invalides." }, { status: 401 });
  }

  const payload = Buffer.from(JSON.stringify({ username: account.username, role: account.role })).toString(
    "base64"
  );
  const res = NextResponse.json({ ok: true });
  res.cookies.set("session_token", payload, { httpOnly: false, path: "/" });
  return res;
}
