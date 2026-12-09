import { NextRequest, NextResponse } from "next/server";
import { Prisma } from "@/generated/prisma/client";
import { db } from "@/lib/db";

// Vulnérable par construction : le terme de recherche est concaténé
// directement dans le SQL brut, sans paramétrage — exactement le piège que
// la quête enseigne (jamais `$queryRawUnsafe` avec une entrée utilisateur).
export async function GET(req: NextRequest) {
  const q = req.nextUrl.searchParams.get("q") ?? "";
  const sql = `SELECT id, name, price, description FROM "ShopProduct" WHERE name ILIKE '%${q}%'`;
  try {
    const rows = await db.$queryRawUnsafe<unknown[]>(sql);
    return NextResponse.json({ sql, rows });
  } catch (e) {
    const message = e instanceof Prisma.PrismaClientKnownRequestError ? e.message : String(e);
    return NextResponse.json({ sql, error: message }, { status: 200 });
  }
}
