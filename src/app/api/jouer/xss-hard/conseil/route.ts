import { NextRequest, NextResponse } from "next/server";
import { db } from "@/lib/db";
import { runAdminBot } from "@/lib/challenges/xssBot";

const SECRET_COOKIE = "council_sess_b91d4f";
const FLAG = "FLAG{csp_unsafe_inline_blocklist_bypassed}";

export async function POST(req: NextRequest) {
  const body = await req.json().catch(() => null);
  const id = Number(body?.id);
  if (!id) return NextResponse.json({ error: "id requis" }, { status: 400 });

  const petition = await db.xssPetition.findFirst({ where: { id, challengeTag: "xss-hard" } });
  if (!petition) return NextResponse.json({ error: "pétition introuvable" }, { status: 404 });

  const { leaked } = runAdminBot(petition.body, SECRET_COOKIE);

  if (leaked) {
    await db.xssLeak.create({
      data: { challengeTag: "xss-hard", petitionId: petition.id, leakedValue: SECRET_COOKIE },
    });
    return NextResponse.json({ leaked: true, flag: FLAG });
  }
  return NextResponse.json({ leaked: false });
}
