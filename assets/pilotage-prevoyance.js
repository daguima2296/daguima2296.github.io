(() => {
  const D = DONNEES, B = Object.keys(D.branches), n = 10; let b = B[0], a = D.assureurs.find(x => x.b === B[0]), an = 2007;
  const M = v => (Math.abs(v) >= 100 ? nf(v) : nf(v, 1)) + " M$", liste = () => D.assureurs.filter(x => x.b === b);
  const jauge = graphique("#jauge", 150, l => { const h = an === 2016, tout = [...a.l, a.reel], e = Math.max(...tout) - Math.min(...tout), lo = Math.max(0, Math.min(...tout) - e * .45), hi = Math.max(...tout) + e * .45, x = v => 12 + (v - lo) / (hi - lo) * (l - 24);
    const barre = (m, y, c, t) => rect(x(m[0]), y, x(m[1]) - x(m[0]), 22, c) + texte(x(m[0]) > l * .5 ? x(m[0]) - 8 : x(m[1]) + 8, y + 16, t, x(m[0]) > l * .5 ? "end" : "start");
    return barre(a.m, 14, "#d9703f", "Marge classique") + barre(a.l, 52, "#3fb0ff", "Marge élargie") + `<line x1="${x(a.cl)}" x2="${x(a.cl)}" y1="8" y2="80" stroke="#2e0619" stroke-width="3"/>` +
      (h ? `<circle cx="${x(a.reel)}" cy="101" r="9" fill="#2e0619"/><line x1="${x(a.reel)}" x2="${x(a.reel)}" y1="8" y2="96" stroke="#2e0619" stroke-dasharray="3 5" stroke-width="2"/>` : "") + texte(12, 144, M(lo)) + texte(l - 12, 144, M(hi), "end"); });
  function maj() {
    const fini = an === 2016, ok = a.reel >= a.m[0] && a.reel <= a.m[1], ok2 = a.reel >= a.l[0] && a.reel <= a.l[1];
    const vu = (i, j) => 1998 + i + j <= an; let paye = 0; for (let i = 0; i < n; i++) paye += a.vrai[i][Math.min(9, an - 1998 - i)] - a.vrai[i][9 - i];
    $("#annee-lu").textContent = an; $("#nom").textContent = a.nom;
    kpis([[M(a.cl), "estimés fin 2007"], [M(paye), fini ? "réellement payés jusqu'en 2016" : `payés à fin ${an}`], [fini ? (a.cl > a.reel ? "+" : "−") + pct(Math.abs(a.cl / a.reel - 1)) : "?", "d'écart entre estimé et réel"], [fini ? (ok ? "Dans la marge" : ok2 ? "Seulement élargie" : "Hors marge") : "?", "réponse en 2016"]]);
    $("#triangle").innerHTML = `<thead><tr><th scope="col">Année</th>${Array.from({ length: n }, (_, k) => `<th scope="col">${k + 1}</th>`).join("")}</tr></thead><tbody>` + a.vrai.map((l, i) => `<tr><th scope="row">${1998 + i}</th>` + l.map((v, j) => {
      const connu = i + j < n, r = vu(i, j), e = a.est[i][j], q = v ? e / v - 1 : 0, d = Math.max(...a.vrai.flat()) >= 100 ? 0 : 1;
      return connu ? `<td style="background:rgba(15,111,184,.25)">${nf(v, d)}</td>` : r ? `<td style="background:${Math.abs(q) < .05 ? "#cfe9d6" : "#ffc2b8"}">${nf(v, d)}</td>` : `<td class="futur" style="background:#ffeede">${nf(e, d)}</td>`; }).join("") + "</tr>").join("") + "</tbody>"; jauge();
  }
  const s = $("#assureur"), remplir = () => { s.innerHTML = liste().map((x, i) => `<option value="${i}">${x.nom}</option>`).join(""); const k = Math.max(0, liste().findIndex(x => x.reel > x.m[1])); a = liste()[k]; s.value = k; };
  s.onchange = () => { a = liste()[+s.value]; maj(); }; $("#annee").oninput = e => { an = +e.target.value; maj(); };
  const h = graphique("#ecarts", 250, l => { const t = D.bilan[b].hist, m = Math.max(...t), p = (l - 20) / 12, x = z => 10 + (z + 6) * p, k = 1.645;
    return rect(x(-k * D.k), 0, 2 * k * D.k * p, 200, "#e3f2fd") + rect(x(-k), 0, 2 * k * p, 200, "#fbdcca") + t.map((v, i) => rect(10 + i * p + 2, 200 - v / m * 170, p - 4, v / m * 170, "#0f6fb8") + (v ? texte(10 + (i + .5) * p, 194 - v / m * 170, v, "middle") : "")).join("") + texte(10, 226, "payé moins que prévu") + texte(l - 10, 226, "payé plus", "end"); });
  function branche(i) { b = B[i]; remplir(); const r = D.bilan[b]; maj(); h();
    $("#bilan").innerHTML = `Sur ${r.n} assureurs, la marge classique contient la réalité <b>${pct(r.couv)}</b> du temps, au lieu de 90&nbsp;%. Élargie, elle atteint <b>${pct(r.couv_large)}</b>.`; }
  choix("#branches", B.map(x => D.branches[x]), branche); branche(0);
})();
