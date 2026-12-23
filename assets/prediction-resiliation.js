(() => {
  const D = DONNEES, C = D.coef, MOIS = 36;
  function risque(c) { // mêmes variables que resiliation/survie.py
    const a = c.anciennete, e = c.mois_depuis_echeance, h = Math.max(c.hausse_prime, 0) * 100;
    const v = { client_recent: Math.exp(-a / 14), log_anciennete: Math.log1p(a), juste_apres_echeance: +(e <= 2 && a >= 12), hausse_recente: h * (e <= 3), reclamations: c.reclamations_6m, reclamation_et_hausse: (c.reclamations_6m > 0) * h,
      contrats_en_plus: c.nb_contrats - 1, souscrit_web: c.souscrit_web, age: (c.age - 46) / 10, sans_contact: Math.min(c.mois_sans_contact, 24) / 12, sinistre: c.sinistre_12m };
    return 1 / (1 + Math.exp(-(C.constante + Object.entries(v).reduce((s, [k, x]) => s + C[k] * x, 0))));
  }
  window.controle = () => Math.max(...D.controle.map(c => Math.abs(risque(c) - c.p)));
  // Projection : la hausse revient à chaque échéance, les réclamations s'effacent après six mois
  const survie = p => { let s = 1; const l = [[0, 1]]; for (let t = 0; t < MOIS; t++) { const a = p.anciennete + t;
    s *= 1 - risque({ anciennete: a, mois_depuis_echeance: a % 12, hausse_prime: a >= 12 ? p.hausse / 100 : 0, reclamations_6m: t < 6 ? p.reclamations : 0, nb_contrats: p.contrats, souscrit_web: 0, age: p.age, mois_sans_contact: 6 + t, sinistre_12m: 0 }); l.push([t + 1, s]); } return l; };
  const REF = { anciennete: 24, hausse: 4, reclamations: 0, contrats: 1, age: 46 }, P = { anciennete: 24, hausse: 12, reclamations: 1, contrats: 1, age: 35 }; let s = [], r = survie(REF);
  const f = graphique("#courbe", l => l < 600 ? 280 : 360, (l, h) => {
    const x = v => 52 + v / MOIS * (l - 72), y = v => 14 + (1 - v) * (h - 58);
    return grille(y, l, 52, 20, [0, .25, .5, .75, 1], v => pct(v)) + `<path d="${chemin(s, x, y)}L${x(MOIS)} ${y(0)}L${x(0)} ${y(0)}Z" fill="#0f6fb8" opacity=".12"/><path d="${chemin(r, x, y)}" stroke="#7d95a3" stroke-width="3" stroke-dasharray="5 6" fill="none"/><path d="${chemin(s, x, y)}" stroke="#0f6fb8" stroke-width="5" fill="none"/>` +
      [0, 12, 24, 36].map(v => texte(x(v), h - 18, v, v === 0 ? "start" : v === 36 ? "end" : "middle")).join("");
  });
  const lu = { anciennete: v => v < 12 ? v + " mois" : nf(v / 12, v % 12 ? 1 : 0) + (v < 24 ? " an" : " ans"), hausse: v => "+" + v + " %", reclamations: v => v, contrats: v => v, age: v => v + " ans" };
  function maj() {
    s = survie(P); f(); const p3 = 1 - s[3][1], gain = p3 * .25 * 45 * .22 * 24 - 12;
    kpis([[pct(p3, 1), "de risque de départ d'ici trois mois"], [pct(s[24][1]), "de chances de rester deux ans"], [nf(gain, 0) + " €", "gain attendu d'un appel"], [gain > 0 ? "Appeler" : "Ne pas appeler", "décision du modèle"]]);
    for (const k in P) $("#" + k + "-lu").textContent = lu[k](P[k]);
  }
  for (const k in P) { const e = $("#" + k); e.value = P[k]; e.oninput = () => { P[k] = +e.value; maj(); }; } maj();
  graphique("#ciblage", 250, (l, h) => { const x = v => 48 + v * (l - 66), y = v => 12 + (1 - v) * (h - 52), g = (n, c) => `<path d="${chemin(D.bilan[n].ciblage.map((v, i) => [i / 20, v]), x, y)}" stroke="${c}" stroke-width="4" fill="none"/>`;
    return grille(y, l, 48, 18, [0, .5, 1], v => pct(v)) + `<path d="${chemin([[0, 0], [1, 1]], x, y)}" stroke="#7d95a3" stroke-dasharray="4 6" stroke-width="2"/>` + g("Règle simple", "#d9703f") + g("Modèle de survie", "#0f6fb8") + [0, .5, 1].map(v => texte(x(v), h - 14, pct(v), v === 1 ? "end" : "middle")).join(""); });
  graphique("#calib", 250, (l, h) => { const M = .12, x = v => 48 + v / M * (l - 66), y = v => 12 + (1 - v / M) * (h - 52);
    return grille(y, l, 48, 18, [0, .05, .1], v => pct(v)) + `<path d="${chemin([[0, 0], [M, M]], x, y)}" stroke="#7d95a3" stroke-dasharray="4 6" stroke-width="2"/>` + D.calibration.map(([a, b]) => `<circle cx="${x(a)}" cy="${y(b)}" r="7" fill="#0f6fb8" opacity=".85"/>`).join("") + [0, .05, .1].map(v => texte(x(v), h - 14, pct(v), "middle")).join(""); });
})();
