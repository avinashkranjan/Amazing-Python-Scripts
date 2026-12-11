/* Amazing Python Scripts site.
 *
 * The script list comes from amazing_scripts/registry.json on the main branch,
 * which CI keeps in step with the folders. assets/registry.json is a snapshot
 * used only when GitHub's raw host cannot be reached.
 */
(function () {
  "use strict";

  var REPO = "avinashkranjan/Amazing-Python-Scripts";
  var REPO_URL = "https://github.com/" + REPO;
  var SOURCES = [
    "https://raw.githubusercontent.com/" + REPO + "/main/amazing_scripts/registry.json",
    "assets/registry.json"
  ];
  var PAGE = 48;

  var $ = function (sel) { return document.querySelector(sel); };
  var state = { q: "", cat: "", tags: new Set(), limit: PAGE };
  var data = { scripts: [], categories: [], byKey: {}, filtered: [] };

  // ---------- helpers ----------
  function el(tag, attrs, children) {
    var node = document.createElement(tag);
    if (attrs) {
      Object.keys(attrs).forEach(function (k) {
        if (k === "text") node.textContent = attrs[k];
        else if (k === "class") node.className = attrs[k];
        else node.setAttribute(k, attrs[k]);
      });
    }
    (children || []).forEach(function (c) { if (c) node.appendChild(c); });
    return node;
  }
  function svgCopy() {
    var s = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    s.setAttribute("width", "14"); s.setAttribute("height", "14"); s.setAttribute("viewBox", "0 0 24 24");
    s.setAttribute("fill", "none"); s.setAttribute("stroke", "currentColor"); s.setAttribute("stroke-width", "2");
    s.setAttribute("aria-hidden", "true");
    s.innerHTML = '<rect x="9" y="9" width="12" height="12" rx="2"/><path d="M5 15V5a2 2 0 012-2h10"/>';
    return s;
  }
  function fmt(n) { return n >= 1000 ? (n / 1000).toFixed(1).replace(/\.0$/, "") + "k" : String(n); }
  function folderUrl(s) { return REPO_URL + "/tree/main/" + s.path.split("/").map(encodeURIComponent).join("/"); }
  function norm(s) { return (s || "").toLowerCase(); }

  var toastTimer;
  function toast(msg) {
    var t = $("#toast");
    t.textContent = msg;
    t.classList.add("is-on");
    clearTimeout(toastTimer);
    toastTimer = setTimeout(function () { t.classList.remove("is-on"); }, 1800);
  }
  function copy(text) {
    var done = function () { toast("Copied: " + (text.length > 48 ? text.slice(0, 45) + "…" : text)); };
    if (navigator.clipboard && window.isSecureContext) {
      navigator.clipboard.writeText(text).then(done, fallback);
    } else { fallback(); }
    function fallback() {
      var ta = el("textarea", { readonly: "", style: "position:fixed;opacity:0" });
      ta.value = text; document.body.appendChild(ta); ta.select();
      try { document.execCommand("copy"); done(); } catch (e) { toast("Press Ctrl+C to copy"); }
      ta.remove();
    }
  }

  function fetchJSON(url, ms) {
    var ctrl = "AbortController" in window ? new AbortController() : null;
    var timer = ctrl && setTimeout(function () { ctrl.abort(); }, ms || 6000);
    return fetch(url, ctrl ? { signal: ctrl.signal } : {}).then(function (r) {
      if (timer) clearTimeout(timer);
      if (!r.ok) throw new Error(r.status + " " + url);
      return r.json();
    });
  }
  function loadRegistry(i) {
    i = i || 0;
    if (i >= SOURCES.length) return Promise.reject(new Error("registry unavailable"));
    return fetchJSON(SOURCES[i], 5000).then(function (reg) {
      if (!reg || !Array.isArray(reg.scripts)) throw new Error("bad registry");
      return reg;
    }).catch(function () { return loadRegistry(i + 1); });
  }

  // ---------- theme ----------
  function setupTheme() {
    var root = document.documentElement;
    $("#theme-toggle").addEventListener("click", function () {
      var current = root.dataset.theme ||
        (matchMedia("(prefers-color-scheme: dark)").matches ? "dark" : "light");
      var next = current === "dark" ? "light" : "dark";
      root.dataset.theme = next;
      localStorage.setItem("aps-theme", next);
    });
  }

  // ---------- URL state ----------
  function readURL() {
    var p = new URLSearchParams(location.search);
    state.q = p.get("q") || "";
    state.cat = p.get("category") || "";
    state.tags = new Set((p.get("type") || "").split(",").filter(Boolean));
  }
  function writeURL() {
    var p = new URLSearchParams();
    if (state.q) p.set("q", state.q);
    if (state.cat) p.set("category", state.cat);
    if (state.tags.size) p.set("type", Array.from(state.tags).join(","));
    var qs = p.toString();
    history.replaceState(null, "", location.pathname + (qs ? "?" + qs : "") + location.hash);
  }

  // ---------- data ----------
  function prepare(reg) {
    data.categories = reg.categories || [];
    data.categories.forEach(function (c) { data.byKey[c.key] = c; c.count = 0; });
    data.scripts = reg.scripts.map(function (s) {
      var cat = data.byKey[s.category];
      if (cat) cat.count++;
      s.nameL = norm(s.name) + " " + norm(s.slug);
      s.hay = [s.description, (s.packages || []).join(" "), (s.aliases || []).join(" "),
        (s.tags || []).join(" "), cat ? cat.title : s.category, s.path].map(norm).join(" ");
      s.nodeps = !(s.packages && s.packages.length);
      return s;
    });
  }

  function matchesTags(s) {
    var ok = true;
    state.tags.forEach(function (t) {
      if (t === "nodeps") ok = ok && s.nodeps;
      else if (t === "web") ok = ok && (s.kind === "web" || s.kind === "django" || (s.tags || []).indexOf("web") >= 0);
      else if (t === "notebook") ok = ok && (s.kind === "notebook" || (s.tags || []).indexOf("notebook") >= 0);
      else ok = ok && (s.tags || []).indexOf(t) >= 0;
    });
    return ok;
  }

  function filter() {
    var tokens = norm(state.q).split(/\s+/).filter(Boolean);
    var out = [];
    data.scripts.forEach(function (s) {
      if (state.cat && s.category !== state.cat) return;
      if (!matchesTags(s)) return;
      var score = 0;
      for (var i = 0; i < tokens.length; i++) {
        var t = tokens[i];
        if (s.nameL.indexOf(t) >= 0) score += 3;
        else if (s.hay.indexOf(t) >= 0) score += 1;
        else return;
      }
      out.push({ s: s, score: score });
    });
    if (tokens.length) out.sort(function (a, b) { return b.score - a.score || a.s.name.localeCompare(b.s.name); });
    data.filtered = out.map(function (o) { return o.s; });
  }

  // ---------- rendering ----------
  function card(s) {
    var cat = data.byKey[s.category];
    var catBtn = el("button", { type: "button", class: "tag", text: cat ? cat.title : s.category, title: "Show " + (cat ? cat.title : s.category) });
    catBtn.addEventListener("click", function () { setCategory(s.category); });

    var meta = el("div", { class: "card__meta" }, [catBtn]);
    if (s.kind === "notebook") meta.appendChild(el("span", { class: "tag tag--plain", text: "Notebook" }));
    else if (s.kind === "web" || s.kind === "django") meta.appendChild(el("span", { class: "tag tag--plain", text: "Web app" }));
    else if ((s.tags || []).indexOf("gui") >= 0) meta.appendChild(el("span", { class: "tag tag--plain", text: "GUI" }));
    if (s.nodeps) meta.appendChild(el("span", { class: "tag tag--plain", text: "No dependencies" }));

    var title = el("h3", null, [el("a", { href: folderUrl(s), rel: "noopener", text: s.name })]);
    var desc = el("p", { class: "card__desc", text: s.description || "No description yet." });
    if (s.description) desc.title = s.description;

    var pkgs = el("div", { class: "card__pkgs" });
    var list = s.packages || [];
    list.slice(0, 4).forEach(function (p) { pkgs.appendChild(el("span", { class: "pkg", text: p })); });
    if (list.length > 4) pkgs.appendChild(el("span", { class: "pkg", text: "+" + (list.length - 4) }));

    var command = "aps run " + s.slug + (s.nodeps ? "" : " --venv");
    var cmd = el("button", { type: "button", class: "cmd", title: "Copy the command that runs this script", "aria-label": "Copy command: " + command },
      [el("span", { text: command }), svgCopy()]);
    cmd.addEventListener("click", function () { copy(command); });
    var code = el("a", { class: "btn btn--ghost", href: folderUrl(s), rel: "noopener", text: "Code" });

    return el("li", { class: "card", id: "s-" + s.slug }, [meta, title, desc, pkgs, el("div", { class: "card__foot" }, [cmd, code])]);
  }

  function render() {
    var grid = $("#grid");
    var total = data.scripts.length;
    var n = data.filtered.length;
    var frag = document.createDocumentFragment();
    data.filtered.slice(0, state.limit).forEach(function (s) { frag.appendChild(card(s)); });
    grid.replaceChildren(frag);

    var active = state.q || state.cat || state.tags.size;
    $("#count").textContent = active
      ? n + (n === 1 ? " script" : " scripts") + " found, out of " + total
      : "Showing all " + total + " scripts";
    $("#empty").hidden = n > 0;
    $("#more").hidden = n <= state.limit;
    $("#more").textContent = "Show more (" + (n - state.limit) + " left)";
    $("#clear").hidden = !active;
    $("#random").hidden = n === 0;
  }

  function update(opts) {
    state.limit = PAGE;
    filter();
    render();
    writeURL();
    if (opts && opts.scroll) $("#browse").scrollIntoView();
  }

  function syncControls() {
    $("#q").value = state.q;
    $("#category").value = state.cat;
    document.querySelectorAll(".chip").forEach(function (c) {
      c.setAttribute("aria-pressed", String(state.tags.has(c.dataset.tag)));
    });
  }

  function setCategory(key) {
    state.cat = key;
    syncControls();
    update({ scroll: true });
  }

  function renderCategories() {
    var grid = $("#cat-grid");
    var sel = $("#category");
    data.categories.forEach(function (c) {
      var b = el("button", { type: "button", class: "cat" }, [
        el("span", { class: "cat__top" }, [el("span", { class: "cat__title", text: c.title }), el("span", { class: "cat__count", text: c.count + " scripts" })]),
        el("span", { class: "cat__desc", text: c.description || "" })
      ]);
      b.addEventListener("click", function () { setCategory(c.key); });
      grid.appendChild(b);
      sel.appendChild(el("option", { value: c.key, text: c.title + " (" + c.count + ")" }));
    });
  }

  function renderStats() {
    var total = data.scripts.length;
    var nodeps = data.scripts.filter(function (s) { return s.nodeps; }).length;
    $("#stat-scripts").textContent = total;
    $("#stat-categories").textContent = data.categories.length;
    $("#stat-nodeps").textContent = nodeps;
    $("#hero-count").textContent = Math.floor(total / 100) * 100 + "+";
    $("#q").placeholder = "Search " + total + " scripts, e.g. pdf, instagram, snake…";
  }

  // ---------- controls ----------
  function setupControls() {
    var q = $("#q");
    var t;
    q.addEventListener("input", function () {
      clearTimeout(t);
      t = setTimeout(function () { state.q = q.value.trim(); update(); }, 120);
    });
    q.addEventListener("keydown", function (e) {
      if (e.key === "Escape") { q.value = ""; state.q = ""; update(); }
    });
    $("#category").addEventListener("change", function (e) { state.cat = e.target.value; update(); });
    document.querySelectorAll(".chip").forEach(function (c) {
      c.addEventListener("click", function () {
        var tag = c.dataset.tag;
        if (state.tags.has(tag)) state.tags.delete(tag); else state.tags.add(tag);
        c.setAttribute("aria-pressed", String(state.tags.has(tag)));
        update();
      });
    });
    $("#more").addEventListener("click", function () {
      var first = state.limit;
      state.limit += PAGE * 2;
      render();
      var next = $("#grid").children[first];
      if (next) { var a = next.querySelector("h3 a"); if (a) a.focus({ preventScroll: true }); }
    });
    $("#clear").addEventListener("click", function () {
      state.q = ""; state.cat = ""; state.tags.clear();
      syncControls(); update();
    });
    $("#random").addEventListener("click", function () {
      var list = data.filtered;
      if (!list.length) return;
      var i = Math.floor(Math.random() * list.length);
      if (i >= state.limit) { state.limit = i + 1; render(); }
      var node = document.getElementById("s-" + list[i].slug);
      if (!node) return;
      node.scrollIntoView({ block: "center", behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "auto" : "smooth" });
      node.classList.remove("is-flash"); void node.offsetWidth; node.classList.add("is-flash");
      var a = node.querySelector("h3 a"); if (a) a.focus({ preventScroll: true });
    });
    document.addEventListener("keydown", function (e) {
      var tag = (e.target.tagName || "").toLowerCase();
      if (e.key === "/" && tag !== "input" && tag !== "textarea" && tag !== "select") {
        e.preventDefault();
        q.focus();
        q.scrollIntoView({ block: "center" });
      }
    });
    document.querySelectorAll(".code .copy").forEach(function (b) {
      b.addEventListener("click", function () { copy(b.previousElementSibling.textContent.trim()); });
    });
  }

  // ---------- GitHub extras (stars, contributors); cached for an hour ----------
  function cached(key, url, ms) {
    try {
      var hit = JSON.parse(sessionStorage.getItem(key) || "null");
      if (hit && Date.now() - hit.t < 3600e3) return Promise.resolve(hit.v);
    } catch (e) { /* ignore */ }
    return fetchJSON(url, ms).then(function (v) {
      try { sessionStorage.setItem(key, JSON.stringify({ t: Date.now(), v: v })); } catch (e) { /* ignore */ }
      return v;
    });
  }

  function loadGitHub() {
    cached("aps-repo", "https://api.github.com/repos/" + REPO).then(function (r) {
      if (r && r.stargazers_count) {
        var s = $("#stars");
        s.textContent = "★ " + fmt(r.stargazers_count);
        s.hidden = false;
      }
    }).catch(function () {});

    var pages = [1, 2, 3].map(function (p) {
      return cached("aps-contrib-" + p, "https://api.github.com/repos/" + REPO + "/contributors?per_page=100&page=" + p)
        .catch(function () { return []; });
    });
    Promise.all(pages).then(function (lists) {
      var all = [].concat.apply([], lists);
      var people = all.filter(function (u) { return u && u.type === "User"; });
      if (!people.length) { $("#avatars").closest(".people").hidden = true; return; }
      // The API returns at most 300 here; a full third page means there are more.
      $("#stat-contributors").textContent = lists[2] && lists[2].length === 100 ? "300+" : people.length;
      var ul = $("#avatars");
      people.forEach(function (u) {
        var img = el("img", { src: u.avatar_url + (u.avatar_url.indexOf("?") >= 0 ? "&" : "?") + "s=104", alt: u.login, loading: "lazy", width: "52", height: "52" });
        var li = el("li", { "data-login": u.login.toLowerCase() }, [
          el("a", { href: u.html_url, rel: "noopener", title: u.login + " · " + u.contributions + " contributions" }, [img])
        ]);
        ul.appendChild(li);
      });
      $("#people-q").addEventListener("input", function (e) {
        var v = norm(e.target.value.trim());
        ul.querySelectorAll("li").forEach(function (li) { li.hidden = v && li.dataset.login.indexOf(v) < 0; });
      });
    });
  }

  // ---------- boot ----------
  $("#year").textContent = new Date().getFullYear();
  setupTheme();
  readURL();
  setupControls();
  loadRegistry().then(function (reg) {
    prepare(reg);
    renderCategories();
    renderStats();
    syncControls();
    filter();
    render();
    if (location.search && !location.hash) {
      requestAnimationFrame(function () { $("#browse").scrollIntoView({ behavior: "instant" }); });
    }
  }).catch(function () {
    $("#count").textContent = "";
    $("#error").hidden = false;
  });
  loadGitHub();
})();
