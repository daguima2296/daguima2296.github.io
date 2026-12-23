// Petits outils partagés par les démos : nombres français et graphiques à la taille réelle de l'écran.
const $ = s => document.querySelector(s), nf = (v, d = 0) => v.toLocaleString("fr-FR", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (v, d = 0) => nf(v * 100, d) + " %", borner = (v, a, b) => Math.max(a, Math.min(b, v));
const kpis = l => $(".kpi").innerHTML = l.map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join("");
function choix(zone, noms, agir, depart = 0) {
  const z = $(zone); noms.forEach((n, i) => { const b = document.createElement("button"); b.type = "button"; b.textContent = n; b.setAttribute("aria-pressed", i === depart);
    b.onclick = () => { z.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); agir(i); }; z.append(b); });
}
// Le graphique est redessiné quand sa largeur change : le texte garde toujours sa taille
function graphique(sel, hauteur, dessiner) {
  const s = $(sel); let l = 0;
  const f = () => { l = s.clientWidth; if (!l) return; const h = typeof hauteur === "function" ? hauteur(l) : hauteur; s.setAttribute("viewBox", `0 0 ${l} ${h}`); s.style.height = h + "px"; s.innerHTML = dessiner(l, h); };
  new ResizeObserver(() => s.clientWidth !== l && f()).observe(s); f(); return f;
}
const chemin = (pts, x, y) => pts.map((p, i) => (i ? "L" : "M") + x(p[0]).toFixed(1) + " " + y(p[1]).toFixed(1)).join("");
const texte = (x, y, t, a = "start", s = "") => `<text x="${x}" y="${y}" text-anchor="${a}" ${s}>${t}</text>`;
const rect = (x, y, l, h, c, s = "") => `<rect x="${x.toFixed(1)}" y="${y.toFixed(1)}" width="${Math.max(l, 0).toFixed(1)}" height="${Math.max(h, 0).toFixed(1)}" fill="${c}" ${s}/>`;
const grille = (y, l, g, d, vals, fmt) => vals.map(v => `<line x1="${g}" x2="${l - d}" y1="${y(v)}" y2="${y(v)}" stroke="#dbe5ec"/>` + texte(g - 8, y(v) + 5, fmt(v), "end")).join("");
