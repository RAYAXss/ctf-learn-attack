import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { resolveHard } from "@/lib/challenges/lfi";

export async function GET(req: NextRequest) {
  const name = req.nextUrl.searchParams.get("name") ?? "edit-du-jour.txt";
  const logicalPath = resolveHard(name);
  const file = await db.lfiVirtualFile.findUnique({
    where: { challengeTag_logicalPath: { challengeTag: "lfi-hard", logicalPath } },
  });
  return NextResponse.json({
    resolvedPath: logicalPath,
    content: file?.content ?? "Fichier introuvable (extension .txt uniquement, et le filtre anti-../ a nettoyé votre entrée).",
  });
}
