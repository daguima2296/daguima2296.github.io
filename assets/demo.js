(() => {
  const lire = creerIronie(creerLecteur(creerVecteurs(SATISFACTION.vecteurs), SATISFACTION.lecteur), SATISFACTION.indices), champ = document.getElementById("avis"), $ = s => document.querySelector(s);
  function afficher() {
    const r = lire(champ.value), { t, lecture } = r, n = Math.round(r.satisfait * 100), vide = !lecture.connus && !r.ironie && !r.smileys;
    $(".verdict").textContent = vide ? "Écrivez quelques mots de plus" : r.ironie ? `Ironique : pas satisfait, à ${100 - n} %` : r.satisfait > .6 ? `Satisfait, à ${n} %` : r.satisfait < .4 ? `Pas satisfait, à ${100 - n} %` : "Le modèle hésite";
    $(".jauge i").style.left = (vide ? 50 : 1 + n * .98) + "%";
    const cite = l => l.map(([a, b]) => `« ${t.slice(a, b).trim()} »`).join(" et ");
    $(".pourquoi").textContent = r.insultes ? `${cite(r.insultes)} : une expression péjorative${r.ironie ? ", qui retourne les compliments" : ""}.` : r.humeur === "fache" ? `${cite(r.smileys)} : un signe de colère, qui l'emporte sur les mots.` : r.tournures ? `${cite(r.tournures)} : un compliment, malgré les apparences.` : !r.ironie ? "" : r.reste === null ? "Cette tournure est presque toujours une moquerie." : `Sans ${r.compliments.map(([a, b]) => `« ${t.slice(a, b).trim()} »`).join(" et ")}, il reste « ${r.texteReste.length > 90 ? r.texteReste.slice(0, 88) + "…" : r.texteReste} » : une plainte. Le compliment se moque.`;
    const zone = $(".mots"); zone.textContent = ""; let fin = 0, k = 0;
    const ajouter = (a, b) => { // le texte entre deux mots, smileys colorés
      for (const [x, y] of r.smileys || []) if (x >= a && y <= b) { zone.append(t.slice(a, x)); const s = document.createElement("span"); s.textContent = t.slice(x, y); s.style.background = r.humeur === "joyeux" ? "rgba(63,176,255,.6)" : `rgba(255,75,62,${r.humeur === "fache" ? .85 : .45})`; zone.append(s); a = y; }
      zone.append(t.slice(a, b));
    };
    // Les mots lus sont en lettres simples ; on les retrouve dans le texte d'origine.
    for (const m of t.matchAll(/[a-zà-öø-ÿœ]{2,}/gi)) {
      if (k >= lecture.ecrits.length) break;
      const c = lecture.part[k++][0], moque = r.ironie && r.compliments.some(([a, b]) => m.index < b && m.index + m[0].length > a), dans = l => l && l.some(([a, b]) => m.index < b && m.index + m[0].length > a), s = document.createElement("span");
      ajouter(fin, m.index); s.textContent = m[0]; const f = Math.min(.85, Math.abs(c) / 2.6);
      if (dans(r.insultes)) s.style.background = "rgba(255,75,62,.85)"; else if (dans(r.tournures)) s.style.background = "rgba(63,176,255,.7)"; else if (moque) s.className = "moque"; else if (f > .06) s.style.background = c > 0 ? `rgba(63,176,255,${f})` : `rgba(255,75,62,${f})`;
      zone.append(s); fin = m.index + m[0].length;
    }
    ajouter(fin, t.length);
  }
  champ.addEventListener("input", afficher);
  document.querySelectorAll(".exemples button").forEach(b => b.addEventListener("click", () => { champ.value = b.textContent; afficher(); }));
  afficher();
})();
