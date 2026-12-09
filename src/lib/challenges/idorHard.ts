import { SignJWT, jwtVerify } from "jose";

// JWT isolé de la session CHRONOS : ce challenge simule sa propre petite
// application ("le Registre"), avec sa propre authentification.
const SECRET = new TextEncoder().encode("idor-hard-demo-secret-do-not-reuse");

export async function signIdorToken(payload: { sub: string; username: string }) {
  return new SignJWT(payload)
    .setProtectedHeader({ alg: "HS256" })
    .setIssuedAt()
    .setExpirationTime("2h")
    .sign(SECRET);
}

export async function verifyIdorToken(token: string) {
  try {
    const { payload } = await jwtVerify(token, SECRET);
    if (typeof payload.sub !== "string") return null;
    return { sub: payload.sub, username: payload.username as string };
  } catch {
    return null;
  }
}
