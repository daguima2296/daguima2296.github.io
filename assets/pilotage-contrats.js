(() => {
  const D = DONNEES; let k = 6, ref = null; const jj = d => new Date(d + "T12:00").toLocaleDateString("fr-FR", { day: "numeric", month: "short", year: "numeric" });
  const NOM = { 1: "Cette semaine", 2: "À préparer", 3: "À surveiller" }, COUL = { 1: "#c8322b", 2: "#d9703f", 3: "#0f6fb8" };
  const f = graphique("#frise", 8 * 46 + 30, (l, h) => { const v = D[k], p = l < 640, g = p ? 0 : 190, a = Date.parse("2025-07-01"), b = Date.parse("2028-01-01"), x = d => g + borner((Date.parse(d) - a) / (b - a), 0, 1) * (l - g - 4);
    return [2026, 2027].map(y => `<line x1="${x(y + "-01-01")}" x2="${x(y + "-01-01")}" y1="0" y2="${h - 24}" stroke="#dbe5ec"/>` + texte(x(y + "-01-01"), h - 6, y, "middle")).join("") + v.contrats.map((c, i) => { const y = i * 46, al = v.alertes.filter(z => z.ref === c.ref), q = al.length ? Math.min(...al.map(z => z.p)) : 0, off = ref && ref !== c.ref;
      return `<g opacity="${off ? .3 : 1}">` + rect(x(c.debut), p ? y + 18 : y + 10, x(c.fin) - x(c.debut), p ? 16 : 26, q ? COUL[q] : "#8ba6b6") + "</g>"; }).join("") + `<line x1="${x(v.jour)}" x2="${x(v.jour)}" y1="0" y2="${h - 24}" stroke="#2e0619" stroke-width="3"/>` + v.contrats.map((c, i) => texte(0, i * 46 + (p ? 13 : 27), c.client)).join(""); });
  function maj() { const v = D[k], ca = v.contrats.reduce((s, c) => s + c.ca, 0), j = v.contrats.reduce((s, c) => s + c.jours, 0), st = v.contrats.reduce((s, c) => s + c.sst, 0);
    $("#jour-lu").textContent = jj(v.jour); kpis([[nf(ca / 1e6, 2) + " M€", "facturés depuis janvier"], [nf(ca / j) + " €", "de tarif journalier moyen"], [pct(st / ca), "en sous-traitance"], [v.alertes.filter(a => a.p === 1).length, "alertes à traiter cette semaine"]]);
    const s = $("#client"), noms = v.contrats; if (!s.options.length) s.innerHTML = '<option value="">Tous les clients</option>' + noms.map(c => `<option value="${c.ref}">${c.client}</option>`).join("");
    const l = v.alertes.filter(a => !ref || a.ref === ref);
    $("#alertes").innerHTML = l.length ? l.map(a => `<li><i style="background:${COUL[a.p]}">${NOM[a.p]}</i><div><b>${a.client}&nbsp;: ${a.regle.toLowerCase()}</b><span>${a.action}</span></div><time>${jj(a.date)}</time></li>`).join("") : "<li><div><b>Rien à signaler</b><span>Aucune règle ne se déclenche à cette date.</span></div></li>"; f(); }
  $("#jour").oninput = e => { k = +e.target.value; maj(); }; $("#client").onchange = e => { ref = e.target.value || null; maj(); }; maj();
})();
