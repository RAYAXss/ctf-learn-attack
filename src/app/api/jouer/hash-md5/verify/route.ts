import { NextRequest, NextResponse } from "next/server";
import { checkGuess } from "@/lib/challenges/hashCrack";

const FLAG = "FLAG{md5_sans_sel_tombe_a_la_wordlist}";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const guess = typeof body?.guess === "string" ? body.guess : "";
  if (!guess) return NextResponse.json({ error: "guess manquant" }, { status: 400 });
  const ok = checkGuess(guess);
  return NextResponse.json(ok ? { ok: true, flag: FLAG } : { ok: false });
}
