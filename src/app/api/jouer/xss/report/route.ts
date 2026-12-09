import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { runAdminBot } from "@/lib/challenges/xssBot";

const SECRET_COOKIE = "adm_sess_7f3a9c1e";
const FLAG = "FLAG{xss_cookie_stealing_works_on_the_admin_bot}";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const id = Number(body?.id);
  if (!id) return NextResponse.json({ error: "id requis" }, { status: 400 });

  const paste = await db.xssPetition.findFirst({ where: { id, challengeTag: "xss" } });
  if (!paste) return NextResponse.json({ error: "paste introuvable" }, { status: 404 });

  const { leaked } = runAdminBot(paste.body, SECRET_COOKIE);

  if (leaked) {
    await db.xssLeak.create({
      data: { challengeTag: "xss", petitionId: paste.id, leakedValue: SECRET_COOKIE },
    });
    return NextResponse.json({ leaked: true, flag: FLAG });
  }
  return NextResponse.json({ leaked: false });
}
