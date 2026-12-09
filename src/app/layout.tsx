import type { Metadata } from "next";
import "./globals.css";
import NavBar from "@/components/NavBar";

export const metadata: Metadata = {
  title: "CHRONOS — la taverne hors du temps",
  description:
    "CHRONOS : CTF public de cryptographie et de sécurité web, thème bois & magie. Résous des quêtes, bois une potion si tu es bloqué (-50% des points), grimpe au grimoire des héros.",
};

export default function RootLayout({ children }: LayoutProps<"/">) {
  return (
    <html lang="fr" className="h-full antialiased">
      <body className="flex min-h-full flex-col pb-10">
        <NavBar />
        <main className="mx-auto w-full max-w-5xl flex-1 px-3 py-6 md:px-6">{children}</main>
      </body>
    </html>
  );
}
