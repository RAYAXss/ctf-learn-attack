import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { resolveNormal } from "@/lib/challenges/lfi";

export async function GET(req: NextRequest) {
  const page = req.nextUrl.searchParams.get("page") ?? "accueil.txt";
  const logicalPath = resolveNormal(page);
  const file = await db.lfiVirtualFile.findUnique({
    where: { challengeTag_logicalPath: { challengeTag: "lfi", logicalPath } },
  });
  return NextResponse.json({
    resolvedPath: logicalPath,
    content: file?.content ?? "Fichier introuvable.",
  });
}
