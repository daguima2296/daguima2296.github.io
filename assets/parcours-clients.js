(() => {
  const D = DONNEES, M = Object.keys(D.attribution).reverse(); let m = 0, seg = "Tous";
  const f = graphique("#canaux", 300, (l, h) => { const g = l < 600 ? 104 : 130, max = 3400, a = D.attribution[M[m]];
    return D.canaux.map((c, i) => { const y = i * 58, v = a[c], d = D.attribution["Dernier contact"][c], w = (l - g - 74) / max; return texte(0, y + 25, c) + rect(g, y + 6, v * w, 28, "#0f6fb8") + (m === M.indexOf("Dernier contact") ? "" : rect(g + d * w - 1.5, y, 3, 40, "#ff4b3e")) + texte(g + (m === M.indexOf("Dernier contact") ? v : Math.max(v, d)) * w + 9, y + 26, nf(v)); }).join(""); });
  function maj() { const a = D.attribution[M[m]]; f();
    $("#couts").innerHTML = [...D.canaux].map(c => [c, D.visites[c] * D.couts[c] / a[c]]).sort((x, y) => x[1] - y[1]).map(([c, v]) => `<li><span>${c}</span><b>${nf(v, 2)} €</b></li>`).join(""); }
  choix("#methodes", M, i => { m = i; maj(); }); maj();
  const E = ["visite", "simulation", "dossier", "signature"], N = ["Visite", "Simulation", "Dossier", "Signature"];
  const e = graphique("#entonnoir", 270, (l, h) => { const x = D.entonnoir.filter(r => seg === "Tous" || r.segment === seg), t = E.map(k => x.reduce((s, r) => s + r[k], 0)), g = 100;
    return t.map((v, i) => { const y = i * 66, w = (l - g - 130) * v / t[0]; return texte(0, y + 30, N[i]) + rect(g, y + 6, w, 38, ["#2e0619", "#6b2340", "#c8322b", "#0f6fb8"][i]) + texte(g + w + 8, y + 31, nf(v) + (i ? ` (${pct(v / t[i - 1])})` : "")); }).join(""); });
  const S = ["Tous", "Jeunes", "Familles", "Seniors"]; choix("#segments", S, i => { seg = S[i]; e(); });
  graphique("#ab", 190, (l, h) => { const x = v => 20 + (v + .01) / .065 * (l - 40);
    return [-.01, 0, .02, .04].map(v => `<line x1="${x(v)}" x2="${x(v)}" y1="0" y2="156" stroke="${v ? "#dbe5ec" : "#2e0619"}" stroke-width="${v ? 1 : 2}"/>` + texte(x(v), 178, (v > 0 ? "+" : "") + nf(v * 100) + " pt" + (Math.abs(v) > .015 ? "s" : ""), "middle")).join("") +
      Object.entries(D.ab).map(([n, r], i) => { const y = 48 + i * 76, c = r.bas > 0 ? "#0f6fb8" : "#d9703f"; return texte(x(0) + 10, y - 20, n) + `<line x1="${x(r.bas)}" x2="${x(r.haut)}" y1="${y}" y2="${y}" stroke="${c}" stroke-width="8"/><circle cx="${x(r.ecart)}" cy="${y}" r="10" fill="${c}"/>`; }).join(""); });
})();
