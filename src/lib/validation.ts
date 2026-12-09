import { z } from "zod";

export const registerSchema = z.object({
  pseudo: z
    .string()
    .trim()
    .min(3, "3 caractères minimum")
    .max(24, "24 caractères maximum")
    .regex(/^[a-zA-Z0-9_\-]+$/, "lettres, chiffres, - et _ uniquement"),
  email: z.string().trim().toLowerCase().email("email invalide"),
  password: z.string().min(8, "8 caractères minimum"),
});

export const loginSchema = z.object({
  email: z.string().trim().toLowerCase().email("email invalide"),
  password: z.string().min(1, "mot de passe requis"),
});

export const submitSchema = z.object({
  flag: z.string().trim().min(1).max(500),
});
