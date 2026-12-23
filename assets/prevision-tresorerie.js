(() => {
  const D = DONNEES.modeles, noms = Object.keys(D).reverse(); let m = 0, o = 0;
  const G = v => (v > 0 ? "+" : v < 0 ? "−" : "") + nf(Math.abs(v)) + " Md$", n0 = D[noms[0]].origines.length; o = n0 - 6; $("#mois").max = n0 - 1; $("#mois").value = o;
  const f = graphique("#courbe", l => l < 600 ? 320 : 420, (l, h) => {
    const g = D[noms[m]].origines[o], n = g.reel.length, t = [...g.reel, ...g.prevu.map(v => v + g.marge), ...g.prevu.map(v => v - g.marge)], hi = Math.ceil(Math.max(...t) / 50) * 50, lo = Math.floor(Math.min(...t) / 50) * 50;
    const x = v => 54 + v / (n - 1) * (l - 72), y = v => 14 + (hi - v) / (hi - lo) * (h - 58), pts = t => t.map((v, i) => [i, v]), pas = hi - lo > 300 ? 100 : 50, vals = []; for (let v = Math.ceil(lo / pas) * pas; v <= hi; v += pas) vals.push(v);
    const bande = chemin(g.prevu.map((v, i) => [i, v + g.marge]), x, y) + g.prevu.map((v, i) => [i, v - g.marge]).reverse().map(p => "L" + x(p[0]).toFixed(1) + " " + y(p[1]).toFixed(1)).join("") + "Z";
    return grille(y, l, 54, 18, vals, v => nf(v)) + `<path d="${bande}" fill="#3fb0ff" opacity=".22"/><line x1="54" x2="${l - 18}" y1="${y(0)}" y2="${y(0)}" stroke="#2e0619" stroke-width="1.5"/><path d="${chemin(pts(g.prevu), x, y)}" stroke="#0f6fb8" stroke-width="4" fill="none"/>` +
      g.reel.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="5.5" fill="${Math.abs(v - g.prevu[i]) > g.marge ? "#ff4b3e" : "#2e0619"}"/>`).join("") + [0, n >> 1, n - 1].map((v, i) => texte(x(v), h - 16, g.dates[v].slice(0, 5), ["start", "middle", "end"][i])).join("");
  });
  function maj() { const e = D[noms[m]].erreurs, g = D[noms[m]].origines[o], s = t => t.reduce((a, b) => a + b, 0);
    $("#mois-lu").textContent = `du ${g.dates[0]} au ${g.dates.at(-1)}`; kpis([[nf(e.mae, 1) + " Md$", "d'erreur moyenne par jour, depuis 2024"], [e.dm === undefined ? "Référence" : (e.gain > 0 ? "−" : "+") + pct(Math.abs(e.gain)), e.dm === undefined ? "les autres doivent faire mieux" : "d'erreur par rapport à la moyenne"], [pct(e.couverture), "des jours dans la marge, pour 90 % visés"], [`${G(s(g.prevu))}`, `prévus sur 21 jours, ${G(s(g.reel))} en réalité`]]); f(); }
  choix("#modeles", noms, i => { m = i; maj(); }); $("#mois").oninput = e => { o = +e.target.value; maj(); }; maj();
  graphique("#echeances", l => l < 600 ? 372 : 270, (l, h) => { const E = DONNEES.echeances, p = l < 600, pas = p ? 62 : 45, g = p ? 0 : 420, X = v => g + (v + 60) / 175 * (l - g - 70);
    return `<line x1="${X(0)}" x2="${X(0)}" y1="0" y2="${h}" stroke="#2e0619" stroke-width="1.5"/>` + E.map(([t, v], i) => { const y = i * pas; return rect(Math.min(X(0), X(v)), p ? y + 24 : y + 6, Math.abs(X(v) - X(0)), 26, v > 0 ? "#0f6fb8" : "#c8322b") + texte(0, p ? y + 16 : y + 25, t, "start", 'class="petit2"') + texte(X(Math.max(v, 0)) + 8, p ? y + 43 : y + 25, G(Math.round(v))); }).join(""); });
})();
