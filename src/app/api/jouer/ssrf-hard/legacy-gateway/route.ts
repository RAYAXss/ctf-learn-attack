import { NextRequest } from "next/server";
import { handleInternal } from "../_internal-handler";

// Alias hérité d'un ancien renommage, jamais retiré de l'infrastructure.
export async function GET(req: NextRequest) {
  return handleInternal(req);
}
