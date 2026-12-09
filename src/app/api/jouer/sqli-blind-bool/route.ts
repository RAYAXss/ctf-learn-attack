import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Oracle booléen pur : jamais d'erreur, jamais de contenu réfléchi — seulement
// "Disponible" / "Indisponible", selon qu'au moins une ligne corresponde à la
// condition injectée dans `sku` (concaténée sans paramétrage, volontairement).
export async function GET(req: NextRequest) {
  const sku = req.nextUrl.searchParams.get("sku") ?? "";
  const sql = `SELECT COUNT(*) AS n FROM "BlindSku" WHERE sku = '${sku}' AND available = true`;
  try {
    const rows = await db.$queryRawUnsafe<{ n: bigint }[]>(sql);
    const available = Number(rows[0]?.n ?? 0) > 0;
    return NextResponse.json({ available });
  } catch {
    // même en cas d'erreur SQL, on ne renvoie rien de distinctif (pur oracle)
    return NextResponse.json({ available: false });
  }
}
