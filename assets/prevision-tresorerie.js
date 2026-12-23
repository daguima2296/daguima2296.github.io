(() => {
  const D = DONNEES.modeles, noms = Object.keys(D).reverse(); let m = 0, o = 9;
  const total = D[noms[0]].origines.length; $("#mois").max = total - 1; $("#mois").value = o;
  const f = graphique("#courbe", l => l < 600 ? 300 : 390, (l, h) => {
    const g = D[noms[m]].origines[o], n = g.reel.length, x = v => 48 + v / (n - 1) * (l - 66), y = v => 14 + (75 - v) / 135 * (h - 58), pts = t => t.map((v, i) => [i, v]);
    const bande = chemin(g.prevu.map((v, i) => [i, v + g.marge]), x, y) + g.prevu.map((v, i) => [i, v - g.marge]).reverse().map(p => "L" + x(p[0]).toFixed(1) + " " + y(p[1]).toFixed(1)).join("") + "Z";
    return grille(y, l, 48, 18, [-50, -25, 0, 25, 50, 75], v => v) + `<path d="${bande}" fill="#3fb0ff" opacity=".25"/><path d="${chemin(pts(g.prevu), x, y)}" stroke="#0f6fb8" stroke-width="4" fill="none"/>` +
      g.reel.map((v, i) => `<circle cx="${x(i)}" cy="${y(v)}" r="5.5" fill="${Math.abs(v - g.prevu[i]) > g.marge ? "#ff4b3e" : "#2e0619"}"/>`).join("") + [0, n >> 1, n - 1].map((v, i) => texte(x(v), h - 16, g.dates[v].slice(0, 5), ["start", "middle", "end"][i])).join("");
  });
  function maj() { const e = D[noms[m]].erreurs, g = D[noms[m]].origines[o], er = g.reel.reduce((s, v, i) => s + Math.abs(v - g.prevu[i]), 0) / g.reel.length;
    $("#mois-lu").textContent = `du ${g.dates[0]} au ${g.dates.at(-1)}`; kpis([[nf(e.mae, 1) + " M€", "d'erreur moyenne par jour, sur deux ans"], [e.gain ? "−" + pct(e.gain) : "Référence", e.gain ? "d'erreur par rapport à la référence" : "les autres doivent faire mieux"], [nf(er, 1) + " M€", "d'erreur sur la période affichée"], [pct(e.couverture), "des jours dans la marge, pour 90 % visés"]]); f(); }
  choix("#modeles", noms, i => { m = i; maj(); }); $("#mois").oninput = e => { o = +e.target.value; maj(); }; maj();
})();
