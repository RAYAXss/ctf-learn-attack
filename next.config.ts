import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // CHRONOS est une appli entièrement dynamique (sessions, scores, DB par
  // requête) : pas de prerendering statique à forcer ici.
  turbopack: {
    rules: {
      "*.css": {
        loaders: ["@tailwindcss/turbopack"],
        as: "*.css",
      },
    },
  },
};

export default nextConfig;
