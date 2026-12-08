(function () {
  "use strict";

  var ICON_EXTERNAL = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M6 3H3v10h10v-3M9 3h4v4M12.5 3.5 7 9"/></svg>';

  var state = { data: null, activeId: null, statuses: {}, progress: { solved: {} }, actusLoaded: false };

  var STORAGE_KEY = "polygone_progress_v1";

  function loadProgress() {
    try {
      var raw = localStorage.getItem(STORAGE_KEY);
      if (!raw) return { solved: {} };
      var parsed = JSON.parse(raw);
      return { solved: parsed.solved || {} };
    } catch (e) {
      return { solved: {} };
    }
  }

  function saveProgress() {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(state.progress));
    } catch (e) { /* stockage indisponible (navigation privée...) : tant pis, pas de persistance */ }
  }

  function isSolved(id) {
    return !!state.progress.solved[id];
  }

  function sha256Hex(text) {
    var bytes = new TextEncoder().encode(text);
    return crypto.subtle.digest("SHA-256", bytes).then(function (buf) {
      var view = new Uint8Array(buf);
      var hex = "";
      for (var i = 0; i < view.length; i++) hex += view[i].toString(16).padStart(2, "0");
      return hex;
    });
  }

  function totalPoints() {
    return state.data.postes.reduce(function (sum, p) { return sum + p.points; }, 0);
  }

  function currentScore() {
    return state.data.postes.reduce(function (sum, p) {
      return sum + (isSolved(p.id) ? p.points : 0);
    }, 0);
  }

  function updateScoreDisplay() {
    var scoreEl = document.getElementById("score-value");
    var totalEl = document.getElementById("score-total");
    if (!scoreEl) return;
    scoreEl.textContent = currentScore();
    totalEl.textContent = totalPoints();
    var solvedCount = state.data.postes.filter(function (p) { return isSolved(p.id); }).length;
    document.getElementById("score-count").textContent =
      " (" + solvedCount + "/" + state.data.postes.length + " résolus)";
  }

  function markSidebarSolved(id) {
    var btn = document.querySelector('.poste-item[data-id="' + id + '"]');
    if (btn) btn.classList.add("solved");
    var chip = document.querySelector('.mobile-nav .chip[data-id="' + id + '"]');
    if (chip) chip.classList.add("solved");
  }

  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    for (var k in attrs || {}) {
      if (k === "class") node.className = attrs[k];
      else if (k === "html") node.innerHTML = attrs[k];
      else node.setAttribute(k, attrs[k]);
    }
    (children || []).forEach(function (c) {
      if (typeof c === "string") node.appendChild(document.createTextNode(c));
      else if (c) node.appendChild(c);
    });
    return node;
  }

  function catColor(catId) {
    var c = state.data.categories[catId];
    return c ? c.color : "#c98a2c";
  }

  function catLabel(catId) {
    var c = state.data.categories[catId];
    return c ? c.label : catId;
  }

  function catIcon(catId) {
    var c = state.data.categories[catId];
    return c && c.icon ? c.icon : "";
  }

  function diffInfo(diffId) {
    var d = state.data.difficulty && state.data.difficulty[diffId];
    return d || { label: diffId || "Normal", color: "#c98a2c" };
  }

  function groupByCategory(postes) {
    var order = [];
    var groups = {};
    postes.forEach(function (p) {
      if (!groups[p.category]) { groups[p.category] = []; order.push(p.category); }
      groups[p.category].push(p);
    });
    return order.map(function (cat) { return { cat: cat, items: groups[cat] }; });
  }

  function renderSidebar() {
    var sidebar = document.getElementById("sidebar");
    sidebar.innerHTML = '<div class="sidebar-label">Grimoire des quêtes</div>';
    groupByCategory(state.data.postes).forEach(function (group) {
      var wrap = el("div", { class: "cat-group" });
      wrap.appendChild(el("div", { class: "cat-head", style: "color:" + catColor(group.cat) }, [
        el("span", { class: "cat-dot", style: "background:" + catColor(group.cat) }),
        catIcon(group.cat) + " " + catLabel(group.cat),
      ]));
      var list = el("ul", { class: "poste-list" });
      group.items.forEach(function (p) {
        var item = el("li", {});
        var diff = diffInfo(p.difficulty);
        var main = el("span", { class: "poste-item-main" }, [
          el("span", { class: "poste-item-name" }, [p.app]),
          el("span", { class: "solved-badge" }, ["✓"]),
          el("span", { class: "led", id: "led-" + p.id }),
        ]);
        var btn = el("button", {
          class: "poste-item" + (isSolved(p.id) ? " solved" : ""), type: "button", "data-id": p.id,
          style: "--diff-color:" + diff.color,
        }, [
          main,
          el("span", { class: "poste-item-attack" }, [p.attack]),
        ]);
        btn.addEventListener("click", function () { selectPoste(p.id); });
        item.appendChild(btn);
        list.appendChild(item);
      });
      wrap.appendChild(list);
      sidebar.appendChild(wrap);
    });
  }

  function renderMobileNav() {
    var nav = document.getElementById("mobile-nav");
    nav.innerHTML = "";
    state.data.postes.forEach(function (p) {
      var chip = el("button", {
        class: "chip" + (isSolved(p.id) ? " solved" : ""), type: "button", "data-id": p.id,
      }, [p.app]);
      chip.addEventListener("click", function () { selectPoste(p.id); });
      nav.appendChild(chip);
    });
  }

  function attachCopyButtons(container) {
    container.querySelectorAll("pre").forEach(function (pre) {
      var code = pre.querySelector("code");
      var langMatch = code && code.className.match(/language-(\w+)/);
      var lang = langMatch ? langMatch[1] : "texte";

      var wrap = el("div", { class: "code-block" });
      var head = el("div", { class: "code-head" });
      head.appendChild(el("span", { class: "code-lang" }, [lang]));
      var btn = el("button", { class: "copy-btn", type: "button" }, ["copier"]);
      btn.addEventListener("click", function () {
        var text = code ? code.innerText : pre.innerText;
        navigator.clipboard.writeText(text.trim()).then(function () {
          btn.textContent = "copié";
          btn.classList.add("copied");
          setTimeout(function () { btn.textContent = "copier"; btn.classList.remove("copied"); }, 1500);
        });
      });
      head.appendChild(btn);
      wrap.appendChild(head);

      pre.parentNode.insertBefore(wrap, pre);
      wrap.appendChild(pre);
    });
  }

  var SVGNS = "http://www.w3.org/2000/svg";
  function svgEl(tag, attrs) {
    var node = document.createElementNS(SVGNS, tag);
    for (var k in attrs || {}) node.setAttribute(k, attrs[k]);
    return node;
  }

  function diagramDiv(className, text) {
    var div = document.createElement("div");
    div.className = className;
    div.textContent = text;
    return div;
  }

  function renderDiagram(container, spec) {
    var actors = spec.actors;
    var n = actors.length;
    var width = 720;
    var marginX = 110;
    var usable = width - marginX * 2;
    var xs = actors.map(function (_, i) {
      return n > 1 ? marginX + (usable * i) / (n - 1) : width / 2;
    });
    var headerH = 56;
    var stepH = 70;
    var height = headerH + spec.steps.length * stepH + 24;

    var svg = svgEl("svg", {
      viewBox: "0 0 " + width + " " + height,
      class: "diagram-svg",
      role: "img",
      "aria-label": "Schéma de l'attaque",
    });

    var defs = svgEl("defs", {});
    [["arrowhead", "#7fae9c"], ["arrowhead-bad", "#b4432f"]].forEach(function (m) {
      var marker = svgEl("marker", {
        id: m[0], markerWidth: "8", markerHeight: "8",
        refX: "6", refY: "3", orient: "auto",
      });
      marker.appendChild(svgEl("path", { d: "M0,0 L6,3 L0,6 Z", fill: m[1] }));
      defs.appendChild(marker);
    });
    svg.appendChild(defs);

    xs.forEach(function (x, i) {
      var line = svgEl("line", {
        x1: x, x2: x, y1: headerH, y2: height - 8, class: "diagram-lifeline",
      });
      svg.appendChild(line);

      var boxW = Math.min(180, usable / Math.max(n - 1, 1) + 40);
      var fo = svgEl("foreignObject", {
        x: x - boxW / 2, y: 2, width: boxW, height: headerH - 10,
      });
      fo.appendChild(diagramDiv("diagram-actor", actors[i]));
      svg.appendChild(fo);
    });

    spec.steps.forEach(function (step, i) {
      var y = headerH + i * stepH + stepH / 2;
      if (step.type === "arrow") {
        var x1 = xs[step.from], x2 = xs[step.to];
        var dir = x2 >= x1 ? 1 : -1;
        var line = svgEl("line", {
          x1: x1, y1: y, x2: x2 - dir * 8, y2: y,
          class: "diagram-arrow" + (step.bad ? " bad" : ""),
          "marker-end": "url(#" + (step.bad ? "arrowhead-bad" : "arrowhead") + ")",
        });
        svg.appendChild(line);

        var labelW = Math.max(Math.abs(x2 - x1) - 10, 110);
        var fo = svgEl("foreignObject", {
          x: Math.min(x1, x2) + 5, y: y - stepH + 16, width: labelW, height: stepH - 20,
        });
        fo.appendChild(diagramDiv("diagram-label" + (step.bad ? " bad" : ""), step.label));
        svg.appendChild(fo);
      } else if (step.type === "note") {
        var x = xs[step.at];
        var boxW = 230;
        var fo = svgEl("foreignObject", {
          x: Math.max(Math.min(x - boxW / 2, width - boxW), 0), y: y - 18, width: boxW, height: 42,
        });
        fo.appendChild(diagramDiv("diagram-note" + (step.bad ? " bad" : ""), step.label));
        svg.appendChild(fo);
      }
    });

    container.innerHTML = "";
    container.appendChild(svg);
  }

  function buildFlagSection(p, onSolved) {
    var section = el("div", { class: "flag-section" });

    function renderSolvedState() {
      section.innerHTML = "";
      section.classList.add("solved");
      section.appendChild(el("div", { class: "flag-title" }, ["Flag"]));
      section.appendChild(el("div", { class: "flag-solved-msg" }, [
        "✓ Résolu — " + p.points + " pts obtenus. Section Défense débloquée ci-dessous.",
      ]));
    }

    if (isSolved(p.id)) {
      renderSolvedState();
      return section;
    }

    section.appendChild(el("div", { class: "flag-title" }, ["Soumettre le flag"]));
    var row = el("div", { class: "flag-row" });
    var input = el("input", {
      class: "flag-input", type: "text", placeholder: "CTF{...}",
      autocomplete: "off", spellcheck: "false",
    });
    var submitBtn = el("button", { class: "flag-submit", type: "button" }, ["Valider"]);
    var feedback = el("div", { class: "flag-feedback" });
    row.appendChild(input);
    row.appendChild(submitBtn);
    section.appendChild(row);
    section.appendChild(feedback);

    function submit() {
      var val = input.value.trim();
      if (!val) return;
      submitBtn.disabled = true;
      sha256Hex(val).then(function (hex) {
        submitBtn.disabled = false;
        if (hex === p.flagHash) {
          state.progress.solved[p.id] = true;
          saveProgress();
          updateScoreDisplay();
          markSidebarSolved(p.id);
          renderSolvedState();
          onSolved();
        } else {
          feedback.textContent = "Flag incorrect — réessaie.";
          feedback.className = "flag-feedback bad";
          input.select();
        }
      });
    }
    submitBtn.addEventListener("click", submit);
    input.addEventListener("keydown", function (e) { if (e.key === "Enter") submit(); });

    return section;
  }

  function buildDefenseSection(p) {
    var section = el("div", { class: "defense-section" });
    if (isSolved(p.id)) {
      section.classList.add("unlocked");
      section.appendChild(el("div", { class: "defense-body", html: p.defenseHtml }));
      attachCopyButtons(section);
    } else {
      section.classList.add("locked");
      section.appendChild(el("div", { class: "defense-lock-icon" }, ["\u{1F512}"]));
      section.appendChild(el("div", { class: "defense-lock-msg" }, [
        "Résous ce poste (flag correct) pour débloquer la section Défense.",
      ]));
    }
    return section;
  }

  function renderDossier(p) {
    var main = document.getElementById("main");
    main.style.setProperty("--cat-accent", catColor(p.category));
    main.innerHTML = "";

    var diff = diffInfo(p.difficulty);
    var head = el("div", { class: "dossier-head" });
    var tagRow = el("div", { class: "cat-tag-row" });
    tagRow.appendChild(el("div", { class: "cat-tag", style: "color:" + catColor(p.category) }, [
      el("span", { class: "cat-dot", style: "background:" + catColor(p.category) }),
      catLabel(p.category),
    ]));
    tagRow.appendChild(el("span", { class: "attack-pill" }, [p.attack]));
    if (p.difficulty && p.difficulty !== "normal") {
      tagRow.appendChild(el("span", { class: "diff-pill", style: "--pill-color:" + diff.color }, [diff.label]));
    }
    head.appendChild(tagRow);
    head.appendChild(el("h1", { class: "dossier-title" }, [p.app]));
    head.appendChild(el("p", { class: "dossier-tagline" }, [p.tagline]));

    var row = el("div", { class: "target-row" });
    row.appendChild(el("span", { class: "target-label" }, ["cible"]));
    row.appendChild(el("span", { class: "target-url" }, ["localhost:" + p.port]));
    row.appendChild(el("span", { class: "target-points" }, [p.points + " pts"]));
    row.appendChild(el("span", { class: "spacer" }));
    var btn = el("a", { class: "attack-btn", href: "http://localhost:" + p.port, target: "_blank", rel: "noopener" }, []);
    btn.innerHTML = "Partir en quête " + ICON_EXTERNAL;
    row.appendChild(btn);
    head.appendChild(row);

    main.appendChild(head);

    var defenseSection = buildDefenseSection(p);
    var flagSection = buildFlagSection(p, function () {
      var fresh = buildDefenseSection(p);
      defenseSection.replaceWith(fresh);
      defenseSection = fresh;
    });
    main.appendChild(flagSection);

    if (p.diagram) {
      var diagSection = el("div", { class: "diagram-section" });
      diagSection.appendChild(el("div", { class: "diagram-title" }, ["Schéma de l'attaque"]));
      var mount = el("div", { class: "diagram-mount" });
      diagSection.appendChild(mount);
      main.appendChild(diagSection);
      renderDiagram(mount, p.diagram);
    }

    var body = el("div", { class: "dossier-body", html: p.html });
    main.appendChild(body);
    attachCopyButtons(body);

    main.appendChild(defenseSection);

    main.scrollTop = 0;
  }

  function selectPoste(id) {
    state.activeId = id;
    var p = state.data.postes.find(function (x) { return x.id === id; });
    if (!p) return;
    document.querySelectorAll(".poste-item").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-id") === id);
    });
    document.querySelectorAll(".mobile-nav .chip").forEach(function (b) {
      b.classList.toggle("active", b.getAttribute("data-id") === id);
    });
    history.replaceState(null, "", "#" + id);
    renderDossier(p);
  }

  function setLed(id, status) {
    var led = document.getElementById("led-" + id);
    if (led) { led.classList.remove("on", "off"); led.classList.add(status); }
  }

  function checkStatus(p) {
    var url = "http://localhost:" + p.port + "/";
    var controller = new AbortController();
    var timer = setTimeout(function () { controller.abort(); }, 2500);
    return fetch(url, { mode: "no-cors", cache: "no-store", signal: controller.signal })
      .then(function () { clearTimeout(timer); return true; })
      .catch(function () { clearTimeout(timer); return false; });
  }

  function refreshStatuses() {
    var checks = state.data.postes.map(function (p) {
      return checkStatus(p).then(function (ok) {
        state.statuses[p.id] = ok;
        setLed(p.id, ok ? "on" : "off");
      });
    });
    Promise.all(checks).then(function () {
      var up = Object.values(state.statuses).filter(Boolean).length;
      var total = state.data.postes.length;
      var fleetLed = document.getElementById("fleet-led");
      fleetLed.classList.remove("on", "off", "partial");
      fleetLed.classList.add(up === total ? "on" : (up === 0 ? "off" : "partial"));
      document.getElementById("fleet-status").lastChild.textContent =
        " " + up + "/" + total + " postes en ligne";
    });
  }

  function fmtDate(iso) {
    if (!iso) return "date inconnue";
    var d = new Date(iso + "T00:00:00Z");
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleDateString("fr-FR", { year: "numeric", month: "long", day: "numeric" });
  }

  function fmtDateTime(iso) {
    if (!iso) return "date inconnue";
    var d = new Date(iso);
    if (isNaN(d.getTime())) return iso;
    return d.toLocaleString("fr-FR", { dateStyle: "medium", timeStyle: "short" });
  }

  function buildActusCard(item) {
    var card = el("article", { class: "actus-card" + (item.ransomware ? " ransomware" : "") });
    var head = el("div", { class: "actus-card-head" });
    head.appendChild(el("span", { class: "actus-cve" }, [item.id || "CVE inconnu"]));
    if (item.ransomware) head.appendChild(el("span", { class: "actus-badge" }, ["ransomware connu"]));
    card.appendChild(head);
    card.appendChild(el("h3", { class: "actus-title" }, [item.title || "(sans titre)"]));
    card.appendChild(el("p", { class: "actus-summary" }, [item.summary || ""]));
    var meta = el("div", { class: "actus-meta" });
    meta.appendChild(el("span", {}, ["Ajoutée au catalogue KEV le " + fmtDate(item.dateAdded)]));
    if (item.dueDate) meta.appendChild(el("span", {}, ["Correctif attendu avant le " + fmtDate(item.dueDate)]));
    card.appendChild(meta);
    if (item.link) {
      var a = el("a", { class: "actus-link", href: item.link, target: "_blank", rel: "noopener" }, []);
      a.innerHTML = "Détails sur NVD " + ICON_EXTERNAL;
      card.appendChild(a);
    }
    return card;
  }

  function renderActusStatus(bar, data) {
    if (data.status === "live") {
      bar.className = "actus-status live";
      bar.textContent = "Flux CISA KEV en direct — mis à jour le " + fmtDateTime(data.fetched_at);
    } else if (data.status === "cache") {
      bar.className = "actus-status cache";
      bar.textContent = "Flux en direct injoignable — dernier résultat connu du " + fmtDateTime(data.fetched_at);
    } else {
      bar.className = "actus-status error";
      bar.textContent = data.error || "Flux indisponible pour le moment.";
    }
  }

  function loadActus() {
    var container = document.getElementById("actus-view");
    container.innerHTML = "";
    var statusBar = el("div", { class: "actus-status loading" }, ["Chargement du flux CISA KEV…"]);
    var refreshBtn = el("button", { class: "actus-refresh", type: "button" }, ["actualiser"]);
    var statusRow = el("div", { class: "actus-status-row" }, [statusBar, refreshBtn]);
    container.appendChild(statusRow);
    var grid = el("div", { class: "actus-grid" });
    container.appendChild(grid);

    refreshBtn.addEventListener("click", loadActus);

    fetch("api/feed", { cache: "no-store" })
      .then(function (r) {
        if (!r.ok) throw new Error("HTTP " + r.status);
        return r.json();
      })
      .then(function (data) {
        renderActusStatus(statusBar, data);
        grid.innerHTML = "";
        if (!data.items || !data.items.length) {
          grid.appendChild(el("div", { class: "actus-empty" }, [
            "Aucune entrée à afficher pour l'instant.",
          ]));
          return;
        }
        data.items.forEach(function (item) { grid.appendChild(buildActusCard(item)); });
      })
      .catch(function (err) {
        statusBar.className = "actus-status error";
        statusBar.textContent =
          "Service d'actus indisponible (" + err.message + "). Lance le portail via docker-compose " +
          "(nginx proxifie /api/ vers news-api) plutôt qu'un serveur statique simple.";
      });
  }

  function switchView(view) {
    document.querySelectorAll(".view-tab").forEach(function (t) {
      t.classList.toggle("active", t.getAttribute("data-view") === view);
    });
    document.getElementById("postes-view").style.display = view === "postes" ? "" : "none";
    document.getElementById("actus-view").style.display = view === "actus" ? "" : "none";
    document.getElementById("mobile-nav").style.display = view === "postes" ? "" : "none";
    if (view === "actus" && !state.actusLoaded) {
      state.actusLoaded = true;
      loadActus();
    }
  }

  document.querySelectorAll(".view-tab").forEach(function (t) {
    t.addEventListener("click", function () { switchView(t.getAttribute("data-view")); });
  });

  fetch("assets/data.json")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      state.data = data;
      state.progress = loadProgress();
      renderSidebar();
      renderMobileNav();
      updateScoreDisplay();
      var fromHash = location.hash.replace("#", "");
      var startId = data.postes.some(function (p) { return p.id === fromHash; }) ? fromHash : data.postes[0].id;
      selectPoste(startId);
      refreshStatuses();
      setInterval(refreshStatuses, 20000);
    });
})();
