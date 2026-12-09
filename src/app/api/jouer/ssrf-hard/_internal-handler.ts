import { NextRequest, NextResponse } from "next/server";
import { INTERNAL_SECRET } from "@/lib/challenges/ssrf";

// Même service, servi sous deux chemins différents (voir les deux routes
// qui importent cette fonction) — comme un vrai service renommé dont
// l'ancien alias réseau a été oublié dans la liste noire.
export function handleInternal(req: NextRequest) {
  if (req.headers.get("x-internal-token") !== INTERNAL_SECRET) {
    return NextResponse.json({ error: "Accès réservé au réseau interne." }, { status: 403 });
  }
  return NextResponse.json({ flag: "FLAG{blacklist_forgot_the_legacy_alias}" });
}
