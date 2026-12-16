/* CHRONOS — comportements du thème, chargés sur toutes les pages CTFd.
   Vanilla JS, aucune dépendance. Chaque bloc ne s'active que si la page
   contient ce qu'il cible (accueil, liste des défis, fenêtre de quête...). */
(function () {
  "use strict";

  var REDUCED = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  // Les blocs .cx-reveal ne sont masqués (pour apparaître au défilement) que si
  // ce script tourne : sans JS, tout le contenu reste visible.
  document.documentElement.classList.add("cx-js");
  var TUTORIAL = "Le Premier Pas — Bienvenue dans Elyndor";
  var CAT_RE = /^(\d+)\s*—\s*(.*?)\s*\(([^)]*)\)\s*$/;

  function parseCategory(raw) {
    var m = CAT_RE.exec((raw || "").trim());
    if (!m) return null;
    return { num: m[1], name: m[2], topic: m[3] };
  }
  function splitName(raw) {
    // la quête 0 n'a pas de faille : on affiche ce qu'elle enseigne
    if (raw === TUTORIAL) return { title: "Le Premier Pas", flaw: "Règles et format du flag" };
    var i = (raw || "").indexOf(" — ");
    if (i < 0) return { title: raw, flaw: "" };
    return { title: raw.slice(0, i), flaw: raw.slice(i + 3) };
  }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }
  function getJSON(url) {
    return fetch(url, { credentials: "same-origin", headers: { Accept: "application/json" } })
      .then(function (r) { return r.ok ? r.json() : null; })
      .then(function (d) { return d && d.success ? d.data : null; })
      .catch(function () { return null; });
  }
  function challengeLink(name) {
    return "/challenges?open_challenge=" + encodeURIComponent(name);
  }

  /* ---------- ciel étoilé (canvas fixe, scintillement léger) ---------- */
  function sky() {
    if (document.querySelector(".cx-sky")) return;
    var c = el("canvas", "cx-sky");
    c.setAttribute("aria-hidden", "true");
    document.body.insertBefore(c, document.body.firstChild);
    var ctx = c.getContext("2d");
    var stars = [], w = 0, h = 0, dpr = Math.min(window.devicePixelRatio || 1, 2);
    function seed() {
      w = window.innerWidth; h = window.innerHeight;
      c.width = w * dpr; c.height = h * dpr;
      ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
      var n = Math.round((w * h) / 9000);
      stars = [];
      for (var i = 0; i < n; i++) {
        stars.push({
          x: Math.random() * w, y: Math.random() * h,
          r: Math.random() < 0.08 ? 1.3 : 0.4 + Math.random() * 0.7,
          a: 0.25 + Math.random() * 0.6, p: Math.random() * Math.PI * 2,
          s: 0.4 + Math.random() * 1.2, warm: Math.random() < 0.25
        });
      }
    }
    function draw(t) {
      ctx.clearRect(0, 0, w, h);
      for (var i = 0; i < stars.length; i++) {
        var s = stars[i];
        var a = REDUCED ? s.a : s.a * (0.65 + 0.35 * Math.sin(t / 1000 * s.s + s.p));
        ctx.fillStyle = s.warm ? "rgba(232,200,134," + a + ")" : "rgba(210,222,255," + a + ")";
        ctx.beginPath(); ctx.arc(s.x, s.y, s.r, 0, 6.2832); ctx.fill();
      }
    }
    var last = 0;
    function loop(t) {
      if (!document.hidden && t - last > 50) { draw(t); last = t; }
      requestAnimationFrame(loop);
    }
    seed(); draw(0);
    window.addEventListener("resize", function () { seed(); draw(performance.now()); });
    if (!REDUCED) requestAnimationFrame(loop);
  }

  /* ---------- marque CHRONOS + lien courant ---------- */
  var BRAND_SVG =
    '<svg class="cx-brand-mark" viewBox="-16 -16 32 32" aria-hidden="true">' +
    '<circle r="14" fill="none" stroke="currentColor" stroke-width="1.4"/>' +
    '<circle r="9.5" fill="none" stroke="currentColor" stroke-opacity=".45" stroke-width="1"/>' +
    '<g stroke="currentColor" stroke-width="1.4" stroke-linecap="round">' +
    '<line y1="-14" y2="-11"/><line y1="14" y2="11"/><line x1="-14" x2="-11"/><line x1="14" x2="11"/></g>' +
    '<g class="cx-brand-hand"><line y1="2" y2="-9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></g>' +
    '<circle r="2" fill="currentColor"/></svg>';

  function brand() {
    var b = document.querySelector(".navbar-brand");
    if (b && !b.querySelector(".cx-brand-mark")) {
      b.insertAdjacentHTML("afterbegin", BRAND_SVG);
      b.setAttribute("aria-label", "CHRONOS — accueil");
    }
    var path = window.location.pathname.replace(/\/$/, "") || "/";
    document.querySelectorAll(".navbar .nav-link[href]").forEach(function (a) {
      var href = a.getAttribute("href").replace(/\/$/, "") || "/";
      if (href !== "/" && path.indexOf(href) === 0) {
        a.classList.add("cx-current");
        a.setAttribute("aria-current", "page");
      }
    });
    var chal = document.querySelector('.navbar .nav-link[href="/challenges"]');
    if (chal) chal.textContent = "Les Défis";
  }

  /* ---------- modale « Règles », sur toutes les pages ---------- */
  var CLOSE_SVG = '<svg viewBox="0 0 16 16" aria-hidden="true"><path d="M3 3l10 10M13 3L3 13" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/></svg>';
  var RULES_HTML =
    '<div id="chronos-rules-modal" class="chronos-modal" role="dialog" aria-modal="true" aria-labelledby="chronos-rules-title">' +
    '<div class="chronos-modal-backdrop"></div>' +
    '<div class="chronos-modal-box">' +
    '<button type="button" class="chronos-modal-close" aria-label="Fermer">' + CLOSE_SVG + "</button>" +
    '<h3 id="chronos-rules-title">Les trois règles</h3>' +
    '<div class="chronos-rule"><span class="chronos-rune">1</span><h5>Le flag</h5>' +
    "<p>Chaque secret a la forme <code>flag{...}</code>. Seule la partie <strong>entre les accolades</strong> compte : <code>flag{abc}</code> ou <code>abc</code>, les deux sont acceptés.</p></div>" +
    '<div class="chronos-rule"><span class="chronos-rune">2</span><h5>Les indices coûtent des points</h5>' +
    "<p>Une potion d’indice retire des points de ton score. La quête 0 est gratuite et te donne 20 points pour t’en offrir une plus tard.</p></div>" +
    '<div class="chronos-rule"><span class="chronos-rune">3</span><h5>L’explication s’ouvre après la victoire</h5>' +
    "<p>L’onglet <strong>Solution</strong> d’une quête reste verrouillé jusqu’au bon flag : rien n’est dévoilé avant.</p></div>" +
    '<p class="chronos-foot">On n’attaque que les cibles locales de CHRONOS (<code>127.0.0.1</code>), jamais un vrai site sans autorisation.</p>' +
    "</div></div>";
  var lastFocus = null;

  function rulesModal() {
    var m = document.getElementById("chronos-rules-modal");
    if (m) return m;
    document.body.insertAdjacentHTML("beforeend", RULES_HTML);
    m = document.getElementById("chronos-rules-modal");
    function close() {
      m.classList.remove("open");
      if (lastFocus) lastFocus.focus();
    }
    m.querySelector(".chronos-modal-backdrop").addEventListener("click", close);
    m.querySelector(".chronos-modal-close").addEventListener("click", close);
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape" && m.classList.contains("open")) close();
    });
    return m;
  }
  function openRules() {
    lastFocus = document.activeElement;
    var m = rulesModal();
    m.classList.add("open");
    m.querySelector(".chronos-modal-close").focus();
  }
  function rulesButton() {
    var nav = document.querySelector(".navbar-nav.me-auto");
    if (!nav || nav.querySelector(".cx-nav-rules-btn")) return;
    var li = el("li", "nav-item");
    var btn = el("button", "nav-link cx-nav-rules-btn", "Règles");
    btn.type = "button";
    btn.addEventListener("click", openRules);
    li.appendChild(btn);
    nav.appendChild(li);
    document.querySelectorAll("[data-open-rules]").forEach(function (b) {
      b.addEventListener("click", openRules);
    });
  }

  /* ---------- apparition au défilement ---------- */
  function reveal() {
    var items = document.querySelectorAll(".cx-reveal");
    if (!items.length) return;
    if (REDUCED || !("IntersectionObserver" in window)) {
      items.forEach(function (n) { n.classList.add("in"); });
      return;
    }
    var io = new IntersectionObserver(function (entries) {
      entries.forEach(function (e) {
        if (e.isIntersecting) { e.target.classList.add("in"); io.unobserve(e.target); }
      });
    }, { threshold: 0.18 });
    items.forEach(function (n) { io.observe(n); });
  }

  /* ---------- progression partagée (accueil + défis) ---------- */
  function loadProgress() {
    return Promise.all([getJSON("/api/v1/challenges"), getJSON("/api/v1/users/me")]).then(function (r) {
      var list = r[0] || [];
      var me = r[1] || {};
      var byCat = {};
      list.forEach(function (c) {
        var p = parseCategory(c.category);
        var k = p ? p.num : "?";
        (byCat[k] = byCat[k] || { total: 0, solved: 0 });
        byCat[k].total += 1;
        if (c.solved_by_me) byCat[k].solved += 1;
      });
      var ordered = list.slice().sort(function (a, b) {
        var pa = parseCategory(a.category), pb = parseCategory(b.category);
        var ca = pa ? +pa.num : 99, cb = pb ? +pb.num : 99;
        return ca - cb || a.value - b.value || a.id - b.id;
      });
      var next = ordered.filter(function (c) { return !c.solved_by_me; })[0] || null;
      return {
        total: list.length,
        solved: list.filter(function (c) { return c.solved_by_me; }).length,
        score: me.score || 0,
        byCat: byCat,
        next: next,
        nextCat: next ? (parseCategory(next.category) || {}).num : null
      };
    });
  }
  function fillProgress(root, p) {
    if (!root) return;
    var s = root.querySelector("[data-solved]"), t = root.querySelector("[data-total]"),
        sc = root.querySelector("[data-score]"), f = root.querySelector(".cx-track > span");
    if (s) s.textContent = p.solved;
    if (t) t.textContent = p.total;
    if (sc) sc.textContent = p.score;
    if (f) requestAnimationFrame(function () { f.style.width = (p.total ? (100 * p.solved / p.total) : 0) + "%"; });
    root.hidden = false;
  }

  /* ---------- accueil : cadran, parcours, bouton Commencer/Continuer ---------- */
  function home() {
    var dial = document.querySelector(".cx-dial");
    if (!dial) return;
    loadProgress().then(function (p) {
      fillProgress(document.querySelector(".cx-hero .cx-progress"), p);

      var cta = document.getElementById("cx-start");
      if (cta && p.solved > 0) {
        if (p.next) {
          cta.querySelector("span").textContent = "Continuer : " + splitName(p.next.name).title;
          cta.href = challengeLink(p.next.name);
        } else {
          cta.querySelector("span").textContent = "Revoir les défis";
          cta.href = "/challenges";
        }
      }

      dial.querySelectorAll(".realm").forEach(function (g) {
        var k = g.getAttribute("data-cat"), c = p.byCat[k] || { total: 0, solved: 0 };
        var frac = c.total ? c.solved / c.total : 0;
        var arc = g.querySelector(".arc");
        var len = parseFloat(arc.getAttribute("data-len"));
        requestAnimationFrame(function () { arc.style.strokeDashoffset = String(len * (1 - frac)); });
        g.classList.toggle("done", c.total > 0 && c.solved === c.total);
        g.classList.toggle("next", k === p.nextCat);
        var t = g.querySelector("title");
        if (t) t.textContent = t.getAttribute("data-base") + " — " + c.solved + " / " + c.total + " résolues";
      });
      var idx = p.nextCat == null ? 0 : +p.nextCat;
      var hand = dial.querySelector(".hand");
      if (hand) {
        var set = function () { hand.style.setProperty("--hand", idx * 45 + "deg"); };
        if (REDUCED) set(); else setTimeout(set, 60);
      }

      var cap = document.querySelector(".cx-dial-caption");
      if (cap) {
        var nextRealm = dial.querySelector('.realm[data-cat="' + idx + '"] title');
        cap.querySelector("[data-next]").textContent = p.next
          ? (nextRealm ? nextRealm.getAttribute("data-base") : "")
          : "Tous les royaumes sont résolus";
        cap.hidden = false;
      }

      document.querySelectorAll(".cx-realm").forEach(function (row) {
        var k = row.getAttribute("data-cat"), c = p.byCat[k] || { total: 0, solved: 0 };
        var n = row.querySelector("[data-realm-solved]");
        if (n) n.textContent = c.solved;
        var f = row.querySelector(".cx-track > span");
        if (f) requestAnimationFrame(function () { f.style.width = (c.total ? 100 * c.solved / c.total : 0) + "%"; });
        row.classList.toggle("done", c.total > 0 && c.solved === c.total);
      });
    });

    dial.querySelectorAll(".realm").forEach(function (g) {
      function go() { window.location.href = "/challenges#royaume-" + g.getAttribute("data-cat"); }
      g.addEventListener("click", go);
      g.addEventListener("keydown", function (e) { if (e.key === "Enter" || e.key === " ") { e.preventDefault(); go(); } });
    });
  }

  /* ---------- liste des défis : en-têtes et cartes lisibles ---------- */
  function decorateBoard(board) {
    board.querySelectorAll(".pt-5").forEach(function (block) {
      var h = block.querySelector(".category-header h3");
      if (!h) return;
      if (!h.querySelector(".cx-cat-name")) {
        var raw = h.getAttribute("data-raw") || h.textContent;
        var p = parseCategory(raw);
        if (p) {
          h.setAttribute("data-raw", raw);
          block.setAttribute("data-cat", p.num);
          block.id = "royaume-" + p.num;
          h.textContent = "";
          h.appendChild(el("span", "cx-cat-num", p.num));
          h.appendChild(el("span", "cx-cat-name", p.name));
          h.appendChild(el("span", "cx-cat-topic", p.topic));
          h.appendChild(el("span", "cx-cat-count"));
        }
      }
      var k = block.getAttribute("data-cat");
      // ordre 0 → 7 à chaque rendu, quel que soit l'ordre renvoyé par CTFd
      if (k != null && block.style.order !== k) block.style.order = k;
      var cnt = h.querySelector(".cx-cat-count");
      if (cnt) {
        var all = block.querySelectorAll(".challenge-button").length;
        var done = block.querySelectorAll(".challenge-button.challenge-solved").length;
        var label = done + " / " + all + " résolues";
        // seulement si ça change : sinon l'observateur se relancerait sans fin
        if (cnt.textContent !== label) cnt.textContent = label;
      }
    });
    board.querySelectorAll(".challenge-inner > p").forEach(function (pEl) {
      if (pEl.querySelector(".cx-card-title")) return;
      var parts = splitName(pEl.textContent.trim());
      pEl.textContent = "";
      pEl.appendChild(el("span", "cx-card-title", parts.title));
      if (parts.flaw) pEl.appendChild(el("span", "cx-card-flaw", parts.flaw));
    });
  }

  function board() {
    var b = document.querySelector('[x-data="ChallengeBoard"]');
    if (!b) return;
    var jumbo = document.querySelector(".jumbotron .container");
    if (jumbo && !jumbo.querySelector(".cx-board-guide")) {
      var h1 = jumbo.querySelector("h1");
      if (h1) h1.textContent = "Les Défis";
      jumbo.insertAdjacentHTML("beforeend",
        '<div class="cx-board-guide">' +
        "<p>Clique une quête pour lire son énoncé et sa cible. <strong>Commence par le royaume 0</strong>, puis avance dans l’ordre : chaque royaume enseigne une famille de failles.</p>" +
        '<div class="cx-progress" hidden><div class="cx-progress-label"><span><strong data-solved>0</strong> / <span data-total>0</span> quêtes</span><span><strong data-score>0</strong> points</span></div><div class="cx-track"><span></span></div></div>' +
        "</div>");
    }
    var scrolled = false;
    function apply() {
      decorateBoard(b);
      if (!scrolled && window.location.hash.indexOf("#royaume-") === 0) {
        var t = document.getElementById(window.location.hash.slice(1));
        if (t) { scrolled = true; setTimeout(function () { t.scrollIntoView({ behavior: REDUCED ? "auto" : "smooth" }); }, 120); }
      }
    }
    var pending = false;
    new MutationObserver(function () {
      if (pending) return;
      pending = true;
      requestAnimationFrame(function () { pending = false; apply(); });
    }).observe(b, { childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["class"] });
    apply();
    function refresh() { loadProgress().then(function (p) { fillProgress(document.querySelector(".cx-board-guide .cx-progress"), p); }); }
    refresh();
    window.addEventListener("load-challenges", refresh);
    boardChantier(b);
  }

  /* ---------- encart "chantier" en bas de la liste des défis ---------- */
  var CHANTIER_HTML =
    '<div class="cx-chantier">' +
    '<span class="cx-chantier-tag">Chantier en cours</span>' +
    '<div class="cx-chantier-head">' +
    '<span class="cx-chantier-icon"><svg viewBox="0 0 24 24" fill="none" aria-hidden="true">' +
    '<path d="M3 21l9-9" stroke="currentColor" stroke-width="1.6" stroke-linecap="round"/>' +
    '<path d="M12 12c2.5-4 6-5 9-4-2 .5-3.2 2-4 4m-5 0c-2-2.5-1.5-6 .5-8 .5 2 2 3.2 4.5 4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"/></svg></span>' +
    '<div><h2>Le Bastion Binaire</h2>' +
    "<p>Un nouveau royaume se construit : des <strong>vulnérabilités applicatives hors-navigateur</strong>. " +
    "On te fera <strong>télécharger un fichier</strong> (un binaire, une archive), puis tu l'analyseras toi-même.</p></div></div>" +
    '<ul class="cx-chantier-list">' +
    "<li>Rétro-ingénierie</li><li>Dépassement de tampon (buffer overflow)</li>" +
    "<li>Analyse de format de fichier</li><li>Débogage et patching de binaire</li></ul>" +
    '<p class="cx-chantier-foot">Pas encore jouable : ces quêtes ne comptent pas encore dans ton score. Reviens bientôt.</p>' +
    "</div>";

  function boardChantier(board) {
    if (document.querySelector(".cx-board-chantier")) return;
    var host = board.querySelector('[x-show="loaded"]') || board;
    var wrap = el("div", "pt-5 cx-board-chantier");
    wrap.innerHTML = CHANTIER_HTML;
    host.appendChild(wrap);
  }

  /* ---------- lien profond : /challenges?open_challenge=<nom> ---------- */
  function openChallengeFromQuery() {
    var wanted = new URLSearchParams(window.location.search).get("open_challenge");
    if (!wanted) return;
    var tries = 0;
    (function poll() {
      tries += 1;
      var node = document.querySelector('[x-data="ChallengeBoard"]');
      if (node && window.Alpine && Alpine.$data) {
        var data = Alpine.$data(node);
        if (data.loaded && Array.isArray(data.challenges)) {
          var match = data.challenges.filter(function (c) { return c.name === wanted; })[0];
          if (match) data.loadChallenge(match.id);
          return;
        }
      }
      if (tries < 60) setTimeout(poll, 200);
    })();
  }

  /* ---------- fenêtre de quête : textes restés en anglais dans le thème core ---------- */
  function translateModal(win) {
    win.querySelectorAll(".nav-tabs .nav-link").forEach(function (b) {
      if (b.textContent.trim() === "Challenge") b.textContent = "Quête";
    });
    win.querySelectorAll(".challenge-hints summary").forEach(function (s) {
      var t = s.textContent.replace(/\(Cost: (\d+) points?\)/, "(coûte $1 points)");
      if (t !== s.textContent) s.textContent = t;
    });
  }

  /* ---------- fenêtre de quête : le sceau se brise au bon flag ---------- */
  function solveBurst() {
    var win = document.getElementById("challenge-window");
    if (!win) return;
    new MutationObserver(function () {
      translateModal(win);
      var ok = win.querySelector(".notification-row .alert-success:not([data-cx-seen])");
      if (!ok) return;
      ok.setAttribute("data-cx-seen", "1");
      var box = win.querySelector(".modal-content");
      if (!box || REDUCED) return;
      box.classList.remove("cx-burst");
      void box.offsetWidth;
      box.classList.add("cx-burst");
      setTimeout(function () { box.classList.remove("cx-burst"); }, 1200);
    }).observe(win, { childList: true, subtree: true, attributes: true, attributeFilter: ["class"] });
  }

  function init() {
    sky();
    brand();
    rulesButton();
    reveal();
    home();
    board();
    openChallengeFromQuery();
    solveBurst();
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", init);
  else init();
})();
