/* Cherche les derniers fichiers publiés et met leurs liens directs dans la page (aucune donnée n'est envoyée). */
(async () => {
  const $ = id => document.getElementById(id), L = window.MINILAB_L || {};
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
