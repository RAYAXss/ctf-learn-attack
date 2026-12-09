import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { createSession, hashPassword } from "@/lib/auth";
import { registerSchema } from "@/lib/validation";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const parsed = registerSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json(
      { error: parsed.error.issues[0]?.message ?? "Données invalides" },
      { status: 400 }
    );
  }
  const { pseudo, email, password } = parsed.data;

  const existing = await db.user.findFirst({
    where: { OR: [{ email }, { pseudo }] },
    select: { id: true },
  });
  if (existing) {
    return NextResponse.json(
      { error: "Ce pseudo ou cet email est déjà pris." },
      { status: 409 }
    );
  }

  const passwordHash = await hashPassword(password);
  const user = await db.user.create({
    data: { pseudo, email, passwordHash },
  });

  await createSession({ userId: user.id, pseudo: user.pseudo });

  return NextResponse.json({ pseudo: user.pseudo });
}
