// Challenge intentionnel : le paramètre `msg` est réinjecté dans le DOM sans
// aucun échappement (dangerouslySetInnerHTML sur une entrée utilisateur
// brute). C'est le piège exact que la quête enseigne — ne JAMAIS faire ça en
// dehors de ce bac à sable pédagogique isolé.
export default async function XssEasyPlayground({
  searchParams,
}: {
  searchParams: Promise<{ msg?: string }>;
}) {
  const { msg } = await searchParams;

  return (
    <div className="flex flex-col gap-4">
      <h1 className="font-display text-2xl">📌 Le Tableau d&apos;Annonces</h1>
      <p className="text-sm opacity-80">
        Le message passé dans <code>?msg=</code> est affiché tel quel, sans aucun filtre.
      </p>
      <form className="flex gap-2" action="/jouer/xss-easy" method="get">
        <input className="flex-1" name="msg" placeholder="ton message" defaultValue={msg ?? ""} />
        <button className="btn-primary" type="submit">
          Afficher
        </button>
      </form>
      <div className="wood-panel p-4">
        <p className="mb-2 text-xs uppercase opacity-60">Tableau d&apos;annonces</p>
        <div
          className="parchment-panel p-4"
          dangerouslySetInnerHTML={{ __html: msg ?? "<em>(vide)</em>" }}
        />
      </div>
      <span id="secret-flag" style={{ display: "none" }}>
        FLAG{"{"}xss_r3fl3ch13_z3ro_f1ltr3_f4c1l3{"}"}
      </span>
      <p className="text-xs opacity-60">
        Indice d&apos;objectif : un élément caché <code>#secret-flag</code> contient le flag — fais
        exécuter du JavaScript (ex. via <code>&lt;script&gt;</code> ou un gestionnaire
        d&apos;événement) pour le lire et l&apos;afficher.
      </p>
    </div>
  );
}
