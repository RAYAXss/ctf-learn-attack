import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { verifyIdorToken } from "@/lib/challenges/idorHard";

function getToken(req: NextRequest) {
  const header = req.headers.get("authorization") ?? "";
  return header.startsWith("Bearer ") ? header.slice(7) : null;
}

// GET : vérifie l'authentification... mais jamais la propriété. N'importe
// quel compte connecté peut lire le dossier de n'importe qui.
export async function GET(req: NextRequest, { params }: { params: Promise<{ id: string }> }) {
  const token = getToken(req);
  const session = token ? await verifyIdorToken(token) : null;
  if (!session) return NextResponse.json({ error: "Non authentifié." }, { status: 401 });

  const { id } = await params;
  const account = await db.idorAccount.findUnique({ where: { id } });
  if (!account) return NextResponse.json({ error: "Dossier introuvable." }, { status: 404 });

  return NextResponse.json({
    id: account.id,
    displayName: account.displayName,
    dossier: account.dossier,
  });
}

// PATCH : celle-ci, elle, vérifie bien la propriété — illustrant le piège
// réel : une protection incohérente entre deux méthodes du même endpoint.
export async function PATCH(req: NextRequest, { params }: { params: Promise<{ id: string }> }) {
  const token = getToken(req);
  const session = token ? await verifyIdorToken(token) : null;
  if (!session) return NextResponse.json({ error: "Non authentifié." }, { status: 401 });

  const { id } = await params;
  if (session.sub !== id) {
    return NextResponse.json({ error: "Interdit : ce dossier ne t'appartient pas." }, { status: 403 });
  }

  const body = await req.json().catch(() => null);
  const dossier = typeof body?.dossier === "string" ? body.dossier : null;
  if (!dossier) return NextResponse.json({ error: "dossier requis" }, { status: 400 });

  const updated = await db.idorAccount.update({ where: { id }, data: { dossier } });
  return NextResponse.json({ ok: true, dossier: updated.dossier });
}
