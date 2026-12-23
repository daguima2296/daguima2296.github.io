// Un dessin en points par projet. Seuls « avis » et « usage » reprennent de vraies répartitions, les autres sont des illustrations.
(() => {
  let g = 7; const alea = () => (g = (g * 16807) % 2147483647) / 2147483647, norm = () => alea() + alea() + alea() - 1.5;
  const V = "#2e0619", R = "#ff4b3e", O = "#ff8f66", C = "#f6cdbd", P = "#9fd6ef", B = "#3fb0ff", W = "#fff5f6";
  const colonne = (o, x, l, h, c, n) => { for (let i = 0; i < n; i++) o.push([x + alea() * l, .88 - alea() * h, c]); };
  const FORMES = {
    avis: [V, o => [11994, 1379, 2088, 5972, 20049].forEach((n, k) => colonne(o, .1 + k * .165, .135, n / 20049 * .74, [R, O, C, P, B][k], n / 14 | 0))],
    usage: [B, o => { for (let k = 0; k < 42; k++) { const h = .76 * Math.exp(-k / 11); colonne(o, .08 + k * .02, .015, h, k < 13 ? V : W, 10 + h * 190 | 0); } }],
    assistant: [B, o => { [[.1, .14, .46, .13, W], [.44, .34, .46, .11, V], [.1, .52, .54, .18, W], [.64, .77, .26, .1, V]].forEach(([x, y, l, h, c]) => { for (let i = 0; i < l * h * 9500; i++) o.push([x + alea() * l, y + alea() * h, c]); }); }],
    contrats: ["#6b2340", o => { for (let l = 0; l < 9; l++) { const a = .08 + alea() * .3, b = a + .22 + alea() * .32; for (let i = 0; i < 170; i++) o.push([a + alea() * (b - a), .13 + l * .085 + alea() * .03, C]); for (let i = 0; i < 40; i++) o.push([b + alea() * .03, .13 + l * .085 + alea() * .03, l % 3 ? P : R]); } }],
    fraude: [P, o => { for (let i = 0; i < 1500; i++) o.push([.45 + norm() * .2, .55 + norm() * .2, V]); for (const [x, y] of [[.82, .2], [.88, .3], [.78, .14]]) for (let i = 0; i < 55; i++) { const a = alea() * 6.28, r = Math.sqrt(alea()) * .022; o.push([x + Math.cos(a) * r, y + Math.sin(a) * r * 1.6, R]); } }],
    resiliation: [R, o => { for (let i = 0; i < 2300; i++) { const x = alea(), y = .16 + .5 * (1 - Math.exp(-x * 2.1)); const h = .88 - y; o.push([.08 + x * .84, .88 - alea() * h, V]); if (i % 7 === 0) o.push([.08 + x * .84, .14 + alea() * (y - .16), W]); } }],
    prevision: [V, o => { const f = x => .56 - x * .22 + Math.sin(x * 21) * .1 + Math.sin(x * 47) * .025; for (let i = 0; i < 1300; i++) { const x = alea() * .62; o.push([.07 + x, f(x) + norm() * .012, W]); } for (let i = 0; i < 900; i++) { const x = .62 + alea() * .25; o.push([.07 + x, f(x) + norm() * (x - .6) * .42, i % 3 ? B : P]); } }],
    parcours: [C, o => [.8, .58, .38, .2].forEach((l, k) => { for (let i = 0; i < 1000 * l; i++) o.push([.5 + (alea() - .5) * l, .13 + k * .195 + alea() * .15, [V, "#6b2340", R, B][k]]); })],
    prevoyance: ["#0f5f9e", o => { for (let k = 0; k < 11; k++) { const h = [.3, .34, .32, .4, .43, .39, .5, .55, .52, .61, .68][k]; colonne(o, .09 + k * .076, .055, h, k > 7 ? O : W, h * 330 | 0); } }]
  };
  const calme = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const doux = t => t * t * (3 - 2 * t);
  document.querySelectorAll("canvas[data-forme]").forEach(c => {
    const [fond, f] = FORMES[c.dataset.forme], pts = []; f(pts);
    const vrac = pts.map(() => [alea(), alea(), alea()]); let debut = 0, tourne = false;
    function dessiner(t) {
      const l = c.clientWidth, h = c.clientHeight, d = Math.min(devicePixelRatio || 1, 2), x = c.getContext("2d");
      if (!l) return; if (c.width !== Math.round(l * d)) { c.width = Math.round(l * d); c.height = Math.round(h * d); }
      x.setTransform(d, 0, 0, d, 0, 0); x.fillStyle = fond; x.fillRect(0, 0, l, h); const r = Math.max(2.2, Math.min(5.5, l / 175));
      pts.forEach(([a, b, k], i) => { const v = vrac[i], u = doux(Math.max(0, Math.min(1, t * 1.6 - v[2] * .6))); x.fillStyle = k; x.fillRect(-r / 2 + (v[0] + (a - v[0]) * u) * l, (v[1] + (b - v[1]) * u) * h, r, r); });
    }
    function jouer() {
      if (tourne || calme) return; tourne = true; debut = performance.now();
      (function suite(m) { const t = Math.max(0, m - debut) / 900; dessiner(t < .3 ? 1 - t / .3 * .55 : .45 + (t - .3) / .7 * .55); if (t < 1) requestAnimationFrame(suite); else { tourne = false; dessiner(1); } })(debut);
    }
    dessiner(1); new ResizeObserver(() => dessiner(1)).observe(c);
    const lien = c.closest("a"); if (lien) { lien.addEventListener("pointerenter", e => e.pointerType === "mouse" && jouer()); lien.addEventListener("focus", jouer); }
  });

  // Filtres de l'accueil
  const boutons = document.querySelectorAll("[data-filtre]"), tuiles = document.querySelectorAll(".tuiles li");
  boutons.forEach(b => b.addEventListener("click", () => {
    boutons.forEach(x => x.setAttribute("aria-pressed", x === b));
    tuiles.forEach(t => t.hidden = b.dataset.filtre !== "tous" && !t.dataset.type.split(" ").includes(b.dataset.filtre));
  }));
})();
