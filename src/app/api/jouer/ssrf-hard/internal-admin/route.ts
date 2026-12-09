import { NextRequest } from "next/server";
import { handleInternal } from "../_internal-handler";

export async function GET(req: NextRequest) {
  return handleInternal(req);
}
