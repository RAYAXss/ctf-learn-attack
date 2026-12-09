import { NextRequest, NextResponse } from "next/server";
import { INTERNAL_SECRET } from "@/lib/challenges/ssrf";

export async function GET(req: NextRequest) {
  if (req.headers.get("x-internal-token") !== INTERNAL_SECRET) {
    return NextResponse.json({ error: "Accès réservé au réseau interne." }, { status: 403 });
  }
  return NextResponse.json({ flag: "FLAG{ssrf_pivot_vers_un_service_non_lie}" });
}
