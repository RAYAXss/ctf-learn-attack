import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { createSession, verifyPassword } from "@/lib/auth";
import { loginSchema } from "@/lib/validation";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const parsed = loginSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json(
      { error: parsed.error.issues[0]?.message ?? "Données invalides" },
      { status: 400 }
    );
  }
  const { email, password } = parsed.data;

  const user = await db.user.findUnique({ where: { email } });
  const genericError = () =>
    NextResponse.json({ error: "Email ou mot de passe incorrect." }, { status: 401 });

  if (!user) return genericError();

  const valid = await verifyPassword(password, user.passwordHash);
  if (!valid) return genericError();

  await createSession({ userId: user.id, pseudo: user.pseudo });

  return NextResponse.json({ pseudo: user.pseudo });
}
