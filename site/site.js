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

/* Animations douces : apparition au défilement, compteurs, barre de progression, retour en haut. Rien n'est envoyé. */
(() => {
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const els = [...document.querySelectorAll(".reveal")];
  els.forEach((e, i) => e.style.setProperty("--d", ((i % 4) * 0.08) + "s"));
  if (calme || !("IntersectionObserver" in window)) els.forEach(e => e.classList.add("in"));
  else {
    const io = new IntersectionObserver(es => es.forEach(x => { if (x.isIntersecting) { x.target.classList.add("in"); io.unobserve(x.target); } }), { threshold: .12, rootMargin: "0px 0px -6% 0px" });
    els.forEach(e => io.observe(e));
    setTimeout(() => els.forEach(e => e.classList.add("in")), 4000 + els.length * 0);  /* filet de sécurité : tout finit visible */
  }
  document.querySelectorAll(".stat b").forEach(b => {
    const n = parseInt(b.textContent, 10); if (!n || calme) return;
    const go = () => { const t0 = performance.now(); const f = t => { const k = Math.min(1, (t - t0) / 1100); b.textContent = Math.round(n * (1 - Math.pow(1 - k, 3))); if (k < 1) requestAnimationFrame(f); }; requestAnimationFrame(f); };
    if (!("IntersectionObserver" in window)) return;
    const o = new IntersectionObserver(es => { if (es[0].isIntersecting) { o.disconnect(); go(); } }); o.observe(b);
  });
  const bar = document.createElement("div"); bar.className = "progress"; document.body.appendChild(bar);
  const up = document.createElement("button"); up.className = "totop"; up.type = "button"; up.setAttribute("aria-label", "↑"); up.textContent = "↑"; document.body.appendChild(up);
  up.addEventListener("click", () => scrollTo({ top: 0, behavior: calme ? "auto" : "smooth" }));
  const maj = () => { const h = document.documentElement; const p = h.scrollTop / Math.max(1, h.scrollHeight - h.clientHeight); bar.style.width = (p * 100) + "%"; up.classList.toggle("on", h.scrollTop > 700); };
  addEventListener("scroll", maj, { passive: true }); maj();
})();
