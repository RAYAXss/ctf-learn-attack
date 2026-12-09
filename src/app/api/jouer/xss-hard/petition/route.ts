import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Liste noire de motifs dangereux "connus" — contournable par un
// gestionnaire d'événement moins courant (autofocus + onfocus).
const BLOCKLIST = ["<script", "onerror", "onload", "javascript:"];

export async function GET() {
  const petitions = await db.xssPetition.findMany({
    where: { challengeTag: "xss-hard" },
    orderBy: { createdAt: "desc" },
    take: 20,
  });
  return NextResponse.json({ petitions });
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const content = typeof body?.content === "string" ? body.content.slice(0, 4000) : "";
  if (!content) return NextResponse.json({ error: "content requis" }, { status: 400 });

  const lower = content.toLowerCase();
  if (BLOCKLIST.some((bad) => lower.includes(bad))) {
    return NextResponse.json(
      { error: "Contenu rejeté par le filtre de sécurité (motif interdit détecté)." },
      { status: 400 }
    );
  }

  const petition = await db.xssPetition.create({
    data: { challengeTag: "xss-hard", title: "petition", body: content },
  });
  return NextResponse.json({ id: petition.id });
}
