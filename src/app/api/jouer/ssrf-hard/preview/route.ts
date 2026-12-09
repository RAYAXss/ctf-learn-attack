import { NextRequest, NextResponse } from "next/server";
import { isSameOrigin, relayFetch } from "@/lib/challenges/ssrf";

const BLOCKED_PATH_SUBSTRINGS = ["internal", "admin", "127.0.0.1", "localhost"];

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

  const lowerPath = url.pathname.toLowerCase();
  if (BLOCKED_PATH_SUBSTRINGS.some((bad) => lowerPath.includes(bad))) {
    return NextResponse.json(
      { error: "Hôte bloqué par la politique de sécurité réseau." },
      { status: 400 }
    );
  }

  const { status, body } = await relayFetch(url.toString());
  return NextResponse.json({ status, body });
}
