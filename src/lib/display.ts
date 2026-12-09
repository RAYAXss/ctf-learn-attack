import { Difficulty } from "@/generated/prisma/enums";

export const DIFFICULTY_LABEL: Record<Difficulty, string> = {
  FACILE: "Facile",
  NORMAL: "Normal",
  DIFFICILE: "Difficile",
};

export const DIFFICULTY_COLOR: Record<Difficulty, string> = {
  FACILE: "#7A9B5C",
  NORMAL: "#C98A2C",
  DIFFICILE: "#B4432F",
};
