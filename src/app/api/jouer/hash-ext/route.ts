import { NextResponse } from "next/server";
import { getOracleChallenge } from "@/lib/challenges/hashExt";

export async function GET() {
  return NextResponse.json(getOracleChallenge());
}
