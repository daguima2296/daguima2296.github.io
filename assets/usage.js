(() => {
  const { directions, effectifs, rapports, mois } = USAGE, nf = new Intl.NumberFormat("fr-FR"), $ = s => document.querySelector(s);
  const barre = (x, y, l, h, c, extra = "") => `<rect x="${x}" y="${y}" width="${l}" height="${h}" fill="${c}" ${extra}/>`;
  function afficher(d) {
    const vues = r => d < 0 ? r.slice(1, 7).reduce((a, b) => a + b) : r[d + 1];
    const tri = rapports.map(r => ({ nom: r[0], v: vues(r), arret: r[7] })).sort((a, b) => b.v - a.v);
    const total = tri.reduce((s, r) => s + r.v, 0), ouverts = tri.filter(r => r.v).length; let cumul = 0, n80 = 0;
    for (const r of tri) { if (cumul < total * .8) n80++; cumul += r.v; }
    const eff = d < 0 ? effectifs.reduce((a, b) => a + b) : effectifs[d];
    $(".kpi").innerHTML = [[nf.format(total), "vues en 2025"], [nf.format(Math.round(total / eff)), "vues par personne"], [n80 + " sur 120", "rapports font 80 % des vues"], [120 - ouverts, "rapports jamais ouverts"]].map(([a, b]) => `<div><b>${a}</b>${b}</div>`).join("");
    const max = tri[0].v || 1;
    $("#pareto").innerHTML = tri.map((r, i) => { const h = r.v / max * 250;
      return barre(i * 10, 260 - Math.max(h, 3), 8, Math.max(h, 3), !r.v ? "#ff4b3e" : r.arret ? "#e08a5f" : i < n80 ? "#2e0619" : "#8ba6b6") + barre(i * 10, 0, 10, 262, "transparent", `data-i="${i}"`); }).join("");
    $("#pareto").onpointermove = e => { const r = tri[e.target.dataset?.i]; if (r) $(".lu").textContent = `${r.nom} : ${r.v ? nf.format(r.v) + " vues" : "jamais ouvert"}${r.v && r.arret ? ", plus consulté depuis trois mois" : ""}`; };
    const m = mois[0].map((_, k) => d < 0 ? mois.reduce((s, x) => s + x[k], 0) : mois[d][k]), mm = Math.max(...m);
    $("#mois").innerHTML = m.map((v, k) => barre(k * 48, 200 - v / mm * 170, 38, v / mm * 170, "#0f6fb8") + `<text x="${k * 48 + 19}" y="222" text-anchor="middle">${"JFMAMJJASOND"[k]}</text><text x="${k * 48 + 19}" y="${192 - v / mm * 170}" text-anchor="middle" class="petit">${v}</text>`).join("");
    const pp = directions.map((n, k) => [n, mois[k].reduce((a, b) => a + b) / effectifs[k], k]).sort((a, b) => b[1] - a[1]), mp = pp[0][1];
    $("#dir").innerHTML = pp.map(([n, v, k], i) => `<text x="0" y="${i * 37 + 20}">${n}</text>` + barre(150, i * 37 + 3, v / mp * 360, 24, d < 0 || d === k ? "#2e0619" : "#c3dae7") + `<text x="${158 + v / mp * 360}" y="${i * 37 + 20}">${Math.round(v)}</text>`).join("");
  }
  const zone = $("#directions");
  ["Toutes", ...directions].forEach((n, i) => { const b = document.createElement("button"); b.type = "button"; b.textContent = n; b.setAttribute("aria-pressed", !i);
    b.onclick = () => { zone.querySelectorAll("button").forEach(x => x.setAttribute("aria-pressed", x === b)); $(".lu").textContent = ""; afficher(i - 1); }; zone.append(b); });
  afficher(-1);
})();
