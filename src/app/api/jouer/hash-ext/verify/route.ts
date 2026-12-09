import { NextRequest, NextResponse } from "next/server";
import { verifyForgedMessage } from "@/lib/challenges/hashExt";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const messageHex = typeof body?.messageHex === "string" ? body.messageHex : "";
  const mac = typeof body?.mac === "string" ? body.mac : "";
  if (!messageHex || !mac) {
    return NextResponse.json({ error: "messageHex et mac requis" }, { status: 400 });
  }
  const result = verifyForgedMessage(messageHex, mac);
  return NextResponse.json(result);
}
