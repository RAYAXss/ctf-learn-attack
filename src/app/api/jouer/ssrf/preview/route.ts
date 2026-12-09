import { NextRequest, NextResponse } from "next/server";
import { isSameOrigin, relayFetch } from "@/lib/challenges/ssrf";

export async function GET(req: NextRequest) {
  const target = req.nextUrl.searchParams.get("url");
  if (!target) return NextResponse.json({ error: "url requis" }, { status: 400 });

  let url: URL;
  try {
    url = new URL(target, req.nextUrl.origin);
  } catch {
    return NextResponse.json({ error: "URL invalide" }, { status: 400 });
  }
  if (!isSameOrigin(url, req.nextUrl.origin)) {
    return NextResponse.json(
      { error: "Hôte externe refusé (SSRF contenu à l'application)." },
      { status: 400 }
    );
  }

  const { status, body } = await relayFetch(url.toString());
  return NextResponse.json({ status, body });
}
