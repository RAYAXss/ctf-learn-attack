import { NextRequest, NextResponse } from "next/server";
import { INTERNAL_SECRET } from "@/lib/challenges/ssrf";

// Jamais lié depuis aucune page, et refuse toute requête directe : seul un
// appel serveur-à-serveur (via le relais SSRF) connaît le jeton interne.
export async function GET(req: NextRequest) {
  if (req.headers.get("x-internal-token") !== INTERNAL_SECRET) {
    return NextResponse.json({ error: "Accès réservé au réseau interne." }, { status: 403 });
  }
  return NextResponse.json({ flag: "FLAG{ssrf_facile_panneau_admin_pivote}" });
}
