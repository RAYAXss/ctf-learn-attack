import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";

// Oracle temporel pur : la réponse HTTP est TOUJOURS identique quel que soit
// le résultat réel de la requête — seul le délai fuit de l'information via
// pg_sleep() injecté dans `code` (concaténé sans paramétrage, volontaire).
export async function GET(req: NextRequest) {
  const code = req.nextUrl.searchParams.get("code") ?? "";
  const sql = `SELECT id FROM "CouponCode" WHERE code = '${code}'`;
  try {
    await db.$queryRawUnsafe(sql);
  } catch {
    // ignoré volontairement : toujours la même réponse
  }
  return NextResponse.json({ message: "Code vérifié. Merci de votre patience." });
}
