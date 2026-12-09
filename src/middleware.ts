import { NextResponse } from "next/server";
import type { NextRequest } from "next/server";

// CSP volontairement mal configurée pour "Le Conseil Sous Scellés" : sa
// présence ne garantit rien si `script-src` contient encore `'unsafe-inline'`.
export function middleware(req: NextRequest) {
  const res = NextResponse.next();
  if (req.nextUrl.pathname.startsWith("/jouer/xss-hard")) {
    res.headers.set(
      "Content-Security-Policy",
      "default-src 'self'; script-src 'self' 'unsafe-inline'; object-src 'none'; base-uri 'none'"
    );
  }
  return res;
}

export const config = {
  matcher: ["/jouer/xss-hard"],
};
