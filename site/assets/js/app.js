(function () {
  "use strict";

  var ICON_EXTERNAL = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="1.4"><path d="M6 3H3v10h10v-3M9 3h4v4M12.5 3.5 7 9"/></svg>';

  var state = { data: null, activeId: null, statuses: {} };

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
    return c ? c.color : "#e8a33d";
  }

  function catLabel(catId) {
    var c = state.data.categories[catId];
    return c ? c.label : catId;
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
    sidebar.innerHTML = '<div class="sidebar-label">Index des postes</div>';
    groupByCategory(state.data.postes).forEach(function (group) {
      var wrap = el("div", { class: "cat-group" });
      wrap.appendChild(el("div", { class: "cat-head", style: "color:" + catColor(group.cat) }, [
        el("span", { class: "cat-dot", style: "background:" + catColor(group.cat) }),
        catLabel(group.cat),
      ]));
      var list = el("ul", { class: "poste-list" });
      group.items.forEach(function (p) {
        var item = el("li", {});
        var btn = el("button", { class: "poste-item", type: "button", "data-id": p.id }, [
          p.app,
          el("span", { class: "led", id: "led-" + p.id }),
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
      var chip = el("button", { class: "chip", type: "button", "data-id": p.id }, [p.app]);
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

  function renderDossier(p) {
    var main = document.getElementById("main");
    main.style.setProperty("--cat-accent", catColor(p.category));
    main.innerHTML = "";

    var head = el("div", { class: "dossier-head" });
    head.appendChild(el("div", { class: "cat-tag", style: "color:" + catColor(p.category) }, [
      el("span", { class: "cat-dot", style: "background:" + catColor(p.category) }),
      catLabel(p.category),
    ]));
    head.appendChild(el("h1", { class: "dossier-title" }, [p.attack]));
    head.appendChild(el("p", { class: "dossier-app" }, [p.app]));
    head.appendChild(el("p", { class: "dossier-tagline" }, [p.tagline]));

    var row = el("div", { class: "target-row" });
    row.appendChild(el("span", { class: "target-label" }, ["cible"]));
    row.appendChild(el("span", { class: "target-url" }, ["localhost:" + p.port]));
    row.appendChild(el("span", { class: "target-points" }, [p.points + " pts"]));
    row.appendChild(el("span", { class: "spacer" }));
    var btn = el("a", { class: "attack-btn", href: "http://localhost:" + p.port, target: "_blank", rel: "noopener" }, []);
    btn.innerHTML = "Attaquer ce poste " + ICON_EXTERNAL;
    row.appendChild(btn);
    head.appendChild(row);

    main.appendChild(head);

    var body = el("div", { class: "dossier-body", html: p.html });
    main.appendChild(body);
    attachCopyButtons(body);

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

  fetch("assets/data.json")
    .then(function (r) { return r.json(); })
    .then(function (data) {
      state.data = data;
      renderSidebar();
      renderMobileNav();
      var fromHash = location.hash.replace("#", "");
      var startId = data.postes.some(function (p) { return p.id === fromHash; }) ? fromHash : data.postes[0].id;
      selectPoste(startId);
      refreshStatuses();
      setInterval(refreshStatuses, 20000);
    });
})();
