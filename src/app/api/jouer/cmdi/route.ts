import { NextRequest, NextResponse } from "next/server";
import { runPingVulnerable } from "@/lib/challenges/fakeShell";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const host = typeof body?.host === "string" ? body.host : "";
  const { output } = runPingVulnerable(host);
  return NextResponse.json({ output });
}
