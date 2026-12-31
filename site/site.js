/* Cherche les derniers fichiers publiés et met leurs liens directs dans la page (aucune donnée n'est envoyée). */
/* Empreinte du fichier Windows (les liens de téléchargement sont fixes et directs). */
(async () => {
  const el = document.getElementById("sha-win"), L = window.MINILAB_L || {};
  if (!el) return;
  try {
    const r = await (await fetch(`https://api.github.com/repos/${window.MINILAB_REPO}/releases/tags/telechargement`)).json();
    const a = (r.assets || []).find(x => /\.exe\.sha256$/i.test(x.name));
    if (!a) return;
    const h = (await (await fetch(a.browser_download_url)).text()).trim().split(/\s+/)[0];
    if (/^[0-9a-f]{64}$/i.test(h)) el.textContent = `${L.sha} ${h}`;
  } catch (e) { /* hors ligne ou limite atteinte : le lien de téléchargement fonctionne quand même */ }
})();

/* Navigation mobile, système recommandé, recherche dans la documentation. */
(() => {
  const b = document.querySelector(".burger"), nav = document.getElementById("nav");
  if (b && nav) b.addEventListener("click", () => { const o = nav.classList.toggle("open"); b.setAttribute("aria-expanded", o); });
  const ua = navigator.userAgent, os = /Windows/.test(ua) ? "win" : /Linux|X11/.test(ua) && !/Android/.test(ua) ? "linux" : "";
  const card = os && document.querySelector(`.card[data-os="${os}"]`);
  if (card) { card.classList.add("reco"); const tag = document.createElement("div"); tag.className = "reco-tag"; tag.textContent = (window.MINILAB_L || {}).reco || "✔"; card.prepend(tag); }
  const q = document.getElementById("fsearch");
  if (q) {
    const links = [...document.querySelectorAll(".fn-grid a")], cnt = document.getElementById("fcount");
    const run = () => { const s = q.value.trim().toLowerCase(); let n = 0;
      links.forEach(a => { const ok = !s || a.dataset.n.includes(s); a.style.display = ok ? "" : "none"; n += ok; });
      document.querySelectorAll(".fn-grid").forEach(g => { const h = g.previousElementSibling; const any = [...g.children].some(a => a.style.display !== "none"); g.style.display = h.style.display = any ? "" : "none"; });
      cnt.textContent = s ? n + " / " + links.length : ""; };
    q.addEventListener("input", run);
  }
})();

/* ?auto=1 : le téléchargement démarre tout seul pour le système détecté. */
(() => {
  if (!/[?&]auto=1/.test(location.search)) return;
  const ua = navigator.userAgent, id = /Windows/.test(ua) ? "dl-win" : /Linux|X11/.test(ua) && !/Android/.test(ua) ? "dl-deb" : "", a = id && document.getElementById(id), m = document.getElementById("auto-msg");
  if (!a) return;
  if (m) { m.hidden = false; m.innerHTML = (window.MINILAB_L || {}).auto + ' <a href="' + a.href + '">' + (window.MINILAB_L || {}).autoLink + "</a>"; }
  setTimeout(() => { const f = document.createElement("a"); f.href = a.href; f.download = ""; document.body.appendChild(f); f.click(); f.remove(); }, 700);
})();

/* Bouton « retour en haut ». Rien n'est envoyé. */
(() => {
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const up = document.createElement("button"); up.className = "totop"; up.type = "button"; up.setAttribute("aria-label", "↑"); up.textContent = "↑"; document.body.appendChild(up);
  up.addEventListener("click", () => scrollTo({ top: 0, behavior: calme ? "auto" : "smooth" }));
  addEventListener("scroll", () => up.classList.toggle("on", document.documentElement.scrollTop > 700), { passive: true });
})();

/* Accueil : démonstrations, visite au défilement et recherche de fonction. Tout se passe dans la page. */
(function () {
  var ide = document.getElementById("ide");
  if (ide) {
    var tabs = ide.querySelectorAll("[data-demo]");
    tabs.forEach(function (b) {
      b.addEventListener("click", function () {
        tabs.forEach(function (o) { o.setAttribute("aria-pressed", String(o === b)); });
        ide.querySelectorAll("[data-pane]").forEach(function (p) { p.hidden = p.getAttribute("data-pane") !== b.getAttribute("data-demo"); });
      });
    });
    document.getElementById("replay").addEventListener("click", function () {
      ide.classList.add("stop"); void ide.offsetWidth; ide.classList.remove("stop");   // relance les animations
    });
  }
  var steps = document.querySelectorAll("[data-step]");
  if (steps.length && "IntersectionObserver" in window) {
    var show = function (i) {
      steps.forEach(function (s) { s.classList.toggle("on", s.getAttribute("data-step") === i); });
      document.querySelectorAll("[data-screen]").forEach(function (m) { m.classList.toggle("on", m.getAttribute("data-screen") === i); });
    };
    var seen = new IntersectionObserver(function (es) { es.forEach(function (e) { if (e.isIntersecting) show(e.target.getAttribute("data-step")); }); }, { rootMargin: "-45% 0px -50% 0px" });
    steps.forEach(function (s) { seen.observe(s); });
    show("0");
  }
  var input = document.getElementById("fq"), out = document.getElementById("fres"), names = window.MINILAB_F, msg = window.MINILAB_M;
  if (!input || !names) return;
  var doc = document.querySelector('#nav a[href*="documentation"]').getAttribute("href");
  function el(tag, text, attrs) { var e = document.createElement(tag); e.textContent = text; for (var k in attrs) e.setAttribute(k, attrs[k]); return e; }
  function link(n) { return el("a", n, { href: doc + n.replace(/\W/g, "_") + ".html" }); }
  input.addEventListener("input", function () {
    var q = input.value.trim(), low = q.toLowerCase();
    out.textContent = "";
    if (!q) return;
    var found = names.indexOf(q) >= 0;
    var near = names.filter(function (n) { return n !== q && n.toLowerCase().indexOf(low) >= 0; }).slice(0, 8);
    if (found) out.append(link(q), el("span", msg.oui, { "class": "yes" }), el("br", ""));
    else out.append(el("span", q + " " + msg.non + " ", { "class": "no" }),
      el("a", msg.ask, { href: "https://github.com/" + window.MINILAB_REPO + "/issues/new?title=" + encodeURIComponent("Fonction demandée : " + q.slice(0, 60)) }), el("br", ""));
    near.forEach(function (n) { out.append(link(n)); });
  });
})();

/* Page vivante : repère de lecture, courbe réglable, compteur de fonctions. Sans bibliothèque, rien n'est envoyé. */
(function () {
  var calme = matchMedia("(prefers-reduced-motion: reduce)").matches, top = document.querySelector(".top");
  if (top) {
    var bar = document.createElement("div"), prevu = false; bar.className = "lu"; top.appendChild(bar);
    var lire = function () { prevu = false; var d = document.documentElement, m = d.scrollHeight - d.clientHeight; bar.style.transform = "scaleX(" + (m > 0 ? Math.min(1, d.scrollTop / m) : 0) + ")"; };
    addEventListener("scroll", function () { if (!prevu) { prevu = true; requestAnimationFrame(lire); } }, { passive: true }); lire();
  }
  var live = document.getElementById("live");
  if (live) {
    var f = live.querySelector("[name=f]"), a = live.querySelector("[name=a]"), path = live.querySelector("path");
    var dessine = function () {
      var F = +f.value, A = +a.value, d = "";
      for (var i = 0; i <= 400; i++) d += (i ? "L" : "M") + (i * 1.5).toFixed(1) + " " + (150 - 60 * A * Math.sin(F * i / 400 * 2 * Math.PI)).toFixed(1);
      path.setAttribute("d", d);
      live.querySelector("[data-f]").textContent = live.querySelector("[data-of]").textContent = F;
      live.querySelector("[data-a]").textContent = live.querySelector("[data-oa]").textContent = A;
    };
    f.addEventListener("input", dessine); a.addEventListener("input", dessine); dessine();
  }
  var n = document.querySelector(".count");
  if (n && !calme && "IntersectionObserver" in window) {
    var total = parseInt(n.textContent, 10), vu = new IntersectionObserver(function (es) {
      if (!es[0].isIntersecting) return; vu.disconnect(); var t0 = performance.now();
      (function pas(t) { var k = Math.min(1, (t - t0) / 1100); n.textContent = Math.round(total * (1 - Math.pow(1 - k, 4))); if (k < 1) requestAnimationFrame(pas); })(t0);
    }, { threshold: .6 });
    if (total) vu.observe(n);
  }
})();
