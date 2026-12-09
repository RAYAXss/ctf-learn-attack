import { NextResponse } from "next/server";
import { PUBLISHED_HASH } from "@/lib/challenges/hashCrack";

export async function GET() {
  return NextResponse.json({ publishedHash: PUBLISHED_HASH, algorithm: "md5" });
}
