(() => {
  const D = DONNEES, n = D.annees.length; let estime = true, q = 75, cible = 80;
  function triangle() { const max = Math.max(...D.complet.flat());
    $("#triangle").innerHTML = `<thead><tr><th scope="col">Année</th>${D.annees.map((_, k) => `<th scope="col">${k + 1}</th>`).join("")}</tr></thead><tbody>` + D.annees.map((a, i) => `<tr><th scope="row">${a}</th>` + D.complet[i].map((v, k) => { const vu = i + k < n; return `<td class="${vu ? "" : "futur"}" style="background:${vu ? `rgba(15,111,184,${.12 + .5 * v / max})` : estime ? "#ffe3d6" : "transparent"}">${vu || estime ? nf(v, 1) : ""}</td>`; }).join("") + "</tr>").join("") + "</tbody>"; }
  choix("#vues", ["Payé et estimé", "Seulement payé"], i => { estime = !i; triangle(); }); triangle();
  const h = graphique("#histo", 260, (l, H) => { const { n: c, bornes: b } = D.histo, m = Math.max(...c), x = v => 10 + (v - b[0]) / (b.at(-1) - b[0]) * (l - 20), s = D.quantiles[q * 2];
    return c.map((v, i) => rect(x(b[i]) + 1, 212 - v / m * 190, x(b[i + 1]) - x(b[i]) - 2, v / m * 190, b[i] < s ? "#0f6fb8" : "#c3dae7")).join("") + `<line x1="${x(s)}" x2="${x(s)}" y1="6" y2="214" stroke="#ff4b3e" stroke-width="3"/>` + [b[0], (b[0] + b.at(-1)) / 2, b.at(-1)].map((v, i) => texte(x(v), 238, nf(v, 1) + " M€", ["start", "middle", "end"][i])).join(""); });
  const S = [...D.segments].sort((a, b) => b.sp_credible - a.sp_credible);
  const g = graphique("#segments", S.length * 44 + 30, (l, H) => { const p = l < 600, d = p ? 0 : 250, pas = p ? 62 : 44, x = v => d + v / 1.15 * (l - d - 110);
    return `<line x1="${x(cible / 100)}" x2="${x(cible / 100)}" y1="0" y2="${H - 22}" stroke="#2e0619" stroke-width="2"/>` + S.map((s, i) => { const y = i * (S.length * 44 / S.length), e = s.sp_credible, up = Math.max(e / (cible / 100) - 1, 0), nom = s.secteur + ", " + s.taille.toLowerCase(); return (p ? texte(0, y + 14, nom, "start", 'class="petit2"') : texte(0, y + 25, nom)) + rect(x(0), p ? y + 19 : y + 6, x(e) - x(0), p ? 15 : 27, up ? "#c8322b" : "#0f6fb8") + texte(x(e) < x(cible / 100) && x(e) > x(cible / 100) - 52 ? x(cible / 100) + 8 : x(e) + 8, p ? y + 32 : y + 25, pct(e) + (up ? `, +${nf(up * 100)} %` : "")); }).join("") + texte(x(cible / 100), H - 4, "cible " + cible + " %", "middle"); });
  function maj() { const s = D.quantiles[q * 2], t = S.filter(s => s.sp_credible > cible / 100);
    kpis([[nf(D.total, 1) + " M€", "à payer, meilleure estimation"], [nf(s, 1) + " M€", `pour être suffisant ${nf(q, q % 1 ? 1 : 0)} fois sur 100`], ["± " + nf(D.mack, 1) + " M€", "d'incertitude (erreur de Mack)"], [`${t.length} sur 12`, "segments au-dessus de la cible"]]);
    $("#q-lu").textContent = nf(q, q % 1 ? 1 : 0) + " %"; $("#cible-lu").textContent = cible + " %"; h(); g(); }
  $("#q").oninput = e => { q = +e.target.value; maj(); }; $("#cible").oninput = e => { cible = +e.target.value; maj(); }; maj();
})();
