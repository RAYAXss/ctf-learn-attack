import { NextResponse } from "next/server";
import { getPublishedPrefix } from "@/lib/challenges/hashTrunc";

export async function GET() {
  return NextResponse.json({
    publishedPrefix: getPublishedPrefix(),
    algorithm: "sha256",
  });
}
