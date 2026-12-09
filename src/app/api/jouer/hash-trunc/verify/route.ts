import { NextRequest, NextResponse } from "next/server";
import { checkCandidate } from "@/lib/challenges/hashTrunc";

const FLAG = "FLAG{16_bits_ne_sont_jamais_une_preuve_valable}";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const candidate = typeof body?.candidate === "string" ? body.candidate : "";
  if (!candidate) {
    return NextResponse.json({ error: "candidate manquant" }, { status: 400 });
  }
  const ok = checkCandidate(candidate);
  return NextResponse.json(ok ? { ok: true, flag: FLAG } : { ok: false });
}
