import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { pythonStyleJoin } from "@/lib/challenges/lfi";

export async function GET(req: NextRequest) {
  const filename = req.nextUrl.searchParams.get("filename") ?? "almanach.txt";
  const logicalPath = pythonStyleJoin("/app/bibliotheque", filename);
  const file = await db.lfiVirtualFile.findUnique({
    where: { challengeTag_logicalPath: { challengeTag: "lfi-easy", logicalPath } },
  });
  return NextResponse.json({
    resolvedPath: logicalPath,
    content: file?.content ?? "Fichier introuvable.",
  });
}
