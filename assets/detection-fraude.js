(() => {
  const D = DONNEES, noms = Object.keys(D.courbes).reverse(), coul = { "Gradient boosting": "#0f6fb8", "Régression logistique": "#8c1846", "Détection d'anomalies": "#d9703f", "Règles métier": "#7d95a3" };
  let k = 300, m = 0; const val = (n, c) => D.courbes[n][c][k / 25];
  const f = graphique("#courbe", l => l < 600 ? 300 : 380, (l, h) => {
    const x = v => 44 + v / 1500 * (l - 60), y = v => h - 44 - v / D.fraudes * (h - 64);
    return grille(y, l, 44, 16, [0, 100, 200, 300], v => v) + `<path d="${chemin([[0, 0], [1500, 1500 * D.fraudes / D.n]], x, y)}" stroke="#7d95a3" stroke-dasharray="4 6" stroke-width="2" fill="none"/>` +
      [...noms].reverse().map(n => `<path d="${chemin(D.pas.map((p, i) => [p, D.courbes[n].fraudes[i]]), x, y)}" stroke="${coul[n]}" stroke-width="${n === noms[m] ? 5 : 2}" opacity="${n === noms[m] ? 1 : .55}" fill="none"/>`).join("") +
      `<line x1="${x(k)}" x2="${x(k)}" y1="12" y2="${h - 44}" stroke="#2e0619" stroke-width="2"/><circle cx="${x(k)}" cy="${y(val(noms[m], "fraudes"))}" r="7" fill="${coul[noms[m]]}" stroke="#fff" stroke-width="2"/>` +
      [0, 500, 1000, 1500].map(v => texte(x(v), h - 20, nf(v), v === 1500 ? "end" : "middle")).join("") + texte(l - 16, h - 2, "dossiers contrôlés", "end");
  });
  function maj() {
    const n = noms[m], t = val(n, "fraudes"), net = val(n, "montant") * .8 - 45 * k;
    $("#k-lu").textContent = nf(k); kpis([[`${t} sur ${D.fraudes}`, "fraudes trouvées"], [k ? pct(t / k) : "0 %", "des contrôles sont utiles"], [nf(Math.round(net / 100) * 100) + " €", "gain net des contrôles"], [nf(k * D.fraudes / D.n), "fraudes trouvées au hasard"]]); f();
  }
  choix("#methodes", noms, i => { m = i; maj(); });
  $("#k").oninput = e => { k = +e.target.value; maj(); }; maj();
  $("#legende").innerHTML = noms.map(n => `<span><i style="background:${coul[n]}"></i>${n}</span>`).join("") + "<span>En pointillés&nbsp;: au hasard</span>";
  $("#cas").innerHTML = D.cas.slice(4, 10).map(c => `<li><b>${pct(c.p)}</b><span>${c.raisons.join(", ")}</span><em class="${c.fraude ? "oui" : "non"}">${c.fraude ? "Fraude confirmée" : "Fausse alerte"}</em></li>`).join("");
})();
