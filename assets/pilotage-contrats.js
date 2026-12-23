(() => {
  const D = DONNEES, T = Object.keys(D.types); let t = T[0], dom = "", mois = 6, mot = "", plus = 12;
  const eur = v => v >= 1e6 ? nf(v / 1e6, 1) + " M€" : nf(Math.round(v / 1e3)) + " k€", jj = d => new Date(d + "T12:00").toLocaleDateString("fr-FR", { month: "long", year: "numeric" });
  const barre = graphique("#hausses", l => l < 600 ? 290 : 360, (l, h) => { const r = D.types[t], m = Math.max(...r.h) * 1.05, x = v => 46 + (v - 2) / 28 * (l - 60), y = v => 14 + (1 - v / m) * (h - 62), w = x(2.25) - x(2), pas = m > 700 ? 250 : m > 250 ? 100 : 50;
    return grille(y, l, 46, 14, Array.from({ length: Math.floor(m / pas) + 1 }, (_, i) => i * pas), v => nf(v)) + r.h.map((v, i) => rect(x(r.x[i]) + .5, y(v), w - 1, y(0) - y(v), r.x[i] >= r.seuil - 1 && r.x[i] < r.seuil ? "#c8322b" : "#8ba6b6")).join("") +
      `<path d="${chemin(r.lisse.map((v, i) => [r.x[i] + .125, v]), x, y)}" stroke="#2e0619" stroke-width="3" stroke-dasharray="6 5" fill="none"/><line x1="${x(r.seuil)}" x2="${x(r.seuil)}" y1="4" y2="${y(0)}" stroke="#2e0619" stroke-width="2"/>` + texte(x(r.seuil) + 8, 20, `seuil légal, ${r.seuil} %`) + (l < 600 ? [5, 15, 30] : [5, 10, 15, 20, 25, 30]).map(v => texte(x(v), h - 26, "+" + v + " %", v === 30 ? "end" : "middle")).join("") + texte(l - 14, h - 4, "hausse par rapport au montant de départ", "end"); });
  const temoin = graphique("#temoins", 240, (l, h) => { const r = D.types[t].temoins, c = Object.keys(r), m = 2.6, x = i => 40 + (i + .5) / c.length * (l - 54), y = v => 10 + (1 - Math.min(v, m) / m) * (h - 50);
    return grille(y, l, 40, 14, [0, 1, 2], v => v) + `<line x1="40" x2="${l - 14}" y1="${y(1)}" y2="${y(1)}" stroke="#2e0619" stroke-width="2"/>` + c.map((s, i) => { const o = +s === D.types[t].seuil; return `<circle cx="${x(i)}" cy="${y(r[s])}" r="${o ? 9 : 6}" fill="${o ? "#c8322b" : "#8ba6b6"}"/>` + (s % 5 ? "" : texte(x(i), h - 14, s + " %", "middle")); }).join(""); });
  function etude(i) { t = T[i]; const r = D.types[t]; kpis([[nf(r.n), "marchés étudiés"], [pct(r.augmentes), "finissent plus chers que prévu"], ["+" + nf(r.exces), `marchés de trop juste avant ${r.seuil} %`], [`${nf(r.ic[0])} à ${nf(r.ic[1])}`, "marge à 95 % de ce surplus"]]); barre(); temoin();
    $("#lecture").textContent = t === "Travaux" ? `${nf(r.juste_avant)} marchés s'arrêtent dans le dernier quart de point avant 15 %, contre ${nf(r.juste_apres)} dans le quart de point suivant.` : "Le surplus existe, mais les hausses rondes (10 % pile) brouillent la lecture. La trace du seuil est nette surtout pour les travaux."; }
  choix("#types", T, etude); etude(0);

  const limite = m => { const d = new Date(D.jour + "T12:00"); d.setMonth(d.getMonth() + m); return d.toISOString().slice(0, 10); }, sans = s => s.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  function radar() { const f = limite(mois), l = D.echeances.filter(e => (!dom || e[2] === dom) && e[4] <= f && (!mot || sans(e[0] + " " + e[1]).includes(sans(mot))));
    $("#mois-lu").textContent = mois + " mois"; $("#compte").textContent = `${nf(l.length)} marché${l.length > 1 ? "s" : ""}, ${eur(l.reduce((s, e) => s + e[3], 0))} au total`;
    const z = $("#echeances"); z.textContent = "";
    for (const [a, o, d, m, fin, duree, cadre] of l.slice(0, plus)) { const li = document.createElement("li"), v = document.createElement("div"), b = document.createElement("b"), s = document.createElement("span"), i = document.createElement("i"), q = document.createElement("time");
      i.textContent = jj(fin); b.textContent = a; s.textContent = `${o} (${d.toLowerCase()}, ${duree} mois${cadre ? ", accord-cadre" : ""})`; q.textContent = eur(m); v.append(b, s); li.append(i, v, q); z.append(li); }
    if (!l.length) z.innerHTML = "<li><div><b>Aucun marché trouvé</b><span>Élargissez la période ou changez de domaine.</span></div></li>"; $("#plus").hidden = l.length <= plus; }
  $("#domaine").innerHTML = '<option value="">Tous les domaines</option>' + [...new Set(D.echeances.map(e => e[2]))].sort((a, b) => a.localeCompare(b, "fr")).map(d => `<option>${d}</option>`).join("");
  $("#domaine").onchange = e => { dom = e.target.value; plus = 12; radar(); }; $("#mois").oninput = e => { mois = +e.target.value; radar(); }; $("#mot").oninput = e => { mot = e.target.value.trim(); plus = 12; radar(); }; $("#plus").onclick = () => { plus += 12; radar(); }; radar();
})();
