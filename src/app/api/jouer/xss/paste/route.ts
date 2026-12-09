import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

export async function GET() {
  const pastes = await db.xssPetition.findMany({
    where: { challengeTag: "xss" },
    orderBy: { createdAt: "desc" },
    take: 20,
  });
  return NextResponse.json({ pastes });
}

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const content = typeof body?.content === "string" ? body.content.slice(0, 4000) : "";
  if (!content) return NextResponse.json({ error: "content requis" }, { status: 400 });

  // Aucun filtre, aucun échappement : c'est exactement la faille enseignée.
  const paste = await db.xssPetition.create({
    data: { challengeTag: "xss", title: "paste", body: content },
  });
  return NextResponse.json({ id: paste.id });
}
