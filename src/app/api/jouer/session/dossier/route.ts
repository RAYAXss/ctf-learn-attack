import { NextRequest, NextResponse } from "next/server";

const FLAG = "FLAG{tamper_my_cookie_and_become_admin}";

export async function GET(req: NextRequest) {
  const raw = req.cookies.get("session_token")?.value;
  if (!raw) return NextResponse.json({ error: "Pas de session." }, { status: 401 });

  let parsed: { username?: string; role?: string };
  try {
    parsed = JSON.parse(Buffer.from(raw, "base64").toString("utf8"));
  } catch {
    return NextResponse.json({ error: "Cookie illisible." }, { status: 400 });
  }

  if (parsed.role !== "admin") {
    return NextResponse.json({ error: "Accès réservé au rôle admin.", role: parsed.role }, { status: 403 });
  }
  return NextResponse.json({ flag: FLAG });
}
