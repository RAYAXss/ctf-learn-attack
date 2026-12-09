// Interpréteur shell factice : aucune commande système n'est jamais exécutée
// (pas de child_process, pas de VM). Un vrai shell public serait une
// invitation à l'abus de l'infrastructure ; ceci reproduit exactement le
// piège pédagogique (construire une commande par concaténation non filtrée)
// contre un faux système de fichiers en mémoire.

const VFS: Record<string, string> = {
  "/etc/hostname": "chronos-cmdi-sandbox",
  "/etc/passwd": "root:x:0:0:root:/root:/bin/bash\nguest:x:1000:1000::/home/guest:/bin/sh",
  "/home/guest/notes.txt": "Penser a changer le mot de passe du routeur.",
  "/flag.txt": "FLAG{commande_injectee_dans_un_faux_shell_isole}",
};

type FakeResult = { output: string };

function runOne(cmd: string): string {
  const parts = cmd.trim().split(/\s+/);
  const name = parts[0];
  const arg = parts.slice(1).join(" ");

  switch (name) {
    case "ping": {
      const host = arg || "localhost";
      return [
        `PING ${host} (203.0.113.42): 56 data bytes`,
        `64 bytes from 203.0.113.42: icmp_seq=0 ttl=54 time=11.2 ms`,
        `64 bytes from 203.0.113.42: icmp_seq=1 ttl=54 time=10.8 ms`,
        `--- ${host} ping statistics ---`,
        `2 packets transmitted, 2 received, 0% packet loss`,
      ].join("\n");
    }
    case "ls": {
      const dir = arg || "/home/guest";
      const entries = Object.keys(VFS).filter((p) => p.startsWith(dir === "/" ? "/" : dir + "/"));
      return entries.length ? entries.join("\n") : `ls: ${dir}: aucun fichier`;
    }
    case "cat": {
      if (!arg) return "cat: argument manquant";
      const content = VFS[arg];
      return content ?? `cat: ${arg}: fichier introuvable`;
    }
    case "whoami":
      return "guest";
    case "id":
      return "uid=1000(guest) gid=1000(guest) groups=1000(guest)";
    case "":
      return "";
    default:
      return `sh: ${name}: commande inconnue (environnement simulé)`;
  }
}

/**
 * Reproduit la construction vulnérable `sh -c "ping " + input` : le texte
 * complet est découpé sur les métacaractères de shell (;, &&, ||, |), comme
 * le ferait un vrai shell, puis chaque segment est exécuté par notre faux
 * interpréteur. Aucune commande réelle n'est jamais lancée.
 */
export function runPingVulnerable(userInput: string): FakeResult {
  const fullCommand = `ping ${userInput}`;
  const segments = fullCommand.split(/;|&&|\|\|/).map((s) => s.trim());
  const outputs = segments.filter(Boolean).map(runOne);
  return { output: outputs.join("\n") };
}
