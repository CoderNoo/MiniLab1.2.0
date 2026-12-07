/* Cherche les derniers fichiers publiés et met leurs liens directs dans la page (aucune donnée n'est envoyée). */
(async () => {
  const $ = id => document.getElementById(id), L = window.MINILAB_L || {};
  if (!$("dl-win") && !$("dl-deb")) return;
  try {
    const list = await (await fetch(`https://api.github.com/repos/${window.MINILAB_REPO}/releases?per_page=12`, {headers: {Accept: "application/vnd.github+json"}})).json();
    const assets = list.filter(r => !r.draft).flatMap(r => r.assets || []);
    const find = re => assets.find(a => re.test(a.name));
    const set = (id, a, label) => { if (a && $(id)) { $(id).href = a.browser_download_url; $(id).hidden = false; if (label) $(id).textContent = label; } };
    const exe = find(/Setup.*\.exe$/i), deb = find(/\.deb$/i), tgz = find(/\.tar\.gz$/i);
    const ver = a => (a && (/(\d+\.\d+\.\d+)/.exec(a.name) || [])[1]) || "";
    set("dl-win", exe, "⬇ MiniLab " + ver(exe));
    set("dl-deb", deb || tgz, "⬇ " + (deb ? ".deb " : ".tar.gz ") + ver(deb || tgz));
    if (deb && tgz) set("dl-tgz", tgz, ".tar.gz");
    const sha = find(/Setup.*\.sha256$/i);
    if (sha && $("sha-win")) {
      const text = (await (await fetch(sha.browser_download_url)).text()).trim().split(/\s+/)[0];
      if (/^[0-9a-f]{64}$/i.test(text)) $("sha-win").textContent = `${L.sha} ${text}`;
    }
  } catch (e) { /* hors ligne ou limite atteinte : les boutons mènent à la page des versions */ }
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
