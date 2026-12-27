/* Langue de l'interface. Le code reste écrit en français ; en anglais, chaque texte affiché
   par MiniLab est remplacé ici. Les fichiers, le code et les sorties du programme ne sont jamais touchés. */
"use strict";
const I18N = (() => {
  let lang = "fr", exact = null, patterns = null;
  const SKIP = "#src,#hl,#cmd,#files,#tabs,#vars tbody,#history,#out>span:not(.block):not(.sys),#out pre,.detail pre,.detail code,.browser ul,textarea,.nofr";
  const ATTRIBUTES = ["title", "placeholder", "aria-label"];
  const seen = new WeakMap();                       // nœud -> {fr, shown}
  function build() {
    exact = new Map(); patterns = [];
    for (const [fr, en] of Object.entries(window.ENGLISH || {})) {
      exact.set(fr, en);
      const parts = fr.split("{}");
      const literal = parts.join("").trim().length;
      if (parts.length > 1 && literal >= 3) {
        const re = new RegExp("^" + parts.map(p => p.replace(/[.*+?^${}()|[\]\\]/g, "\\$&")).join("([\\s\\S]*?)") + "$");
        patterns.push({re, en, literal});
      }
    }
    patterns.sort((a, b) => b.literal - a.literal);
  }
  function one(text) {
    if (exact.has(text)) return exact.get(text);
    for (const p of patterns) {
      const m = p.re.exec(text);
      if (m) { let i = 1; return p.en.replace(/\{\}/g, () => { const v = m[i++] || ""; return exact.get(v) || (v.length > 25 ? one(v) || v : v); }); }
    }
    return null;
  }
  function translate(text) {
    if (lang !== "en") return text;
    if (!exact) build();
    const [, before, core, after] = /^(\s*)([\s\S]*?)(\s*)$/.exec(text);
    if (!core) return text;
    let result = one(core);
    if (result === null) {                           // « ✖ Ligne 3 » : on garde le symbole
      const m = /^([^\p{L}«»%{(]+)([\s\S]+)$/u.exec(core);
      const rest = m && one(m[2]);
      if (rest) result = m[1] + rest;
    }
    if (result === null && core.includes("\n      ")) result = core.split("\n      ").map(translate).join("\n      ");        // sortie de « help nom »
    if (result === null && core.includes(" | ")) result = core.split(" | ").map(translate).join(" | ");
    if (result === null && /[.!?…»)]\s+\S/.test(core)) {            // conseils composés de plusieurs phrases : chacune se traduit seule
      const parts = core.split(/(?<=[.!?…»)])\s+/), out = parts.map(p => one(p) ?? p);
      if (out.some((o, i) => o !== parts[i])) result = out.join(" ");
    }
    return result === null ? text : before + result + after;
  }
  function update(node, key, value, write) {
    let slots = seen.get(node);
    if (!slots) seen.set(node, slots = {});
    let slot = slots[key];
    if (!slot || value !== slot.shown) slot = slots[key] = {fr: value, shown: value};   // nouveau texte
    const wanted = translate(slot.fr);
    slot.shown = wanted;
    if (wanted !== value) write(wanted);
  }
  function text(node) {
    const parent = node.parentElement;
    // les messages de liste vide (variables, historique) sont de MiniLab, pas de l'utilisateur : on les traduit
    if (!parent || (parent.closest(SKIP) && !parent.closest(".empty-row,li.empty")) || parent.tagName === "SCRIPT") return;
    update(node, "text", node.data, v => node.data = v);
  }
  function attributes(element) {
    if ((element.parentElement && element.parentElement.closest("#files,#tabs,#vars tbody,#history")) || element.closest(".nofr")) return;
    for (const name of ATTRIBUTES) if (element.hasAttribute(name))
      update(element, name, element.getAttribute(name), v => element.setAttribute(name, v));
  }
  function walk(root) {
    if (root.nodeType === 3) return text(root);
    if (root.nodeType !== 1) return;
    attributes(root);
    const walker = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT | NodeFilter.SHOW_TEXT);
    let node;
    while ((node = walker.nextNode())) node.nodeType === 3 ? text(node) : attributes(node);
  }
  new MutationObserver(list => {
    for (const m of list) {
      if (m.type === "childList") m.addedNodes.forEach(walk);
      else if (m.type === "characterData") text(m.target);
      else attributes(m.target);
    }
  }).observe(document.documentElement, {subtree: true, childList: true, characterData: true, attributes: true, attributeFilter: ATTRIBUTES});
  // messages que le moteur écrit lui-même dans la console (le reste est la sortie du programme)
  const SYSTEM = /^(Temps écoulé : |Attention : |Enregistrement annulé|Tapez « help|  Colonnes |  … \(affichage|  « .+ » est un mot-clé|  \S.*\n      |Bienvenue dans MiniLab|Travail non enregistré|La mise à jour )/;
  return {
    get lang() { return lang; },
    t: translate,
    isSystem: s => SYSTEM.test(s),
    set(value) {
      const next = value === "en" ? "en" : "fr";
      if (next === lang) return false;
      lang = next;
      document.documentElement.lang = lang;
      walk(document.body);
      return true;
    }
  };
})();
