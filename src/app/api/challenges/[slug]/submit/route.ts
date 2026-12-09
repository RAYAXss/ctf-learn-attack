import { NextRequest, NextResponse } from "next/server";
import { getSession } from "@/lib/auth";
import { submitFlag } from "@/lib/progress";
import { submitSchema } from "@/lib/validation";

export async function POST(req: NextRequest, { params }: { params: Promise<{ slug: string }> }) {
  const session = await getSession();
  if (!session) {
    return NextResponse.json({ error: "Connecte-toi pour soumettre un flag." }, { status: 401 });
  }

  const { slug } = await params;
  const body = await req.json().catch(() => null);
  const parsed = submitSchema.safeParse(body);
  if (!parsed.success) {
    return NextResponse.json({ error: "Flag manquant." }, { status: 400 });
  }

  const result = await submitFlag(session.userId, slug, parsed.data.flag);

  if (result.status === "not_found") {
    return NextResponse.json({ error: "Quête inconnue." }, { status: 404 });
  }
  if (result.status === "incorrect") {
    return NextResponse.json({ status: "incorrect" }, { status: 200 });
  }
  if (result.status === "already_solved") {
    return NextResponse.json({
      status: "already_solved",
      pointsAwarded: result.pointsAwarded,
    });
  }

  return NextResponse.json({
    status: "correct",
    pointsAwarded: result.pointsAwarded,
    hintUsed: result.hintUsed,
  });
}
