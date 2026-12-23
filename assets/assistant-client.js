(() => {
  const A = creerAssistant(creerLecteur(creerVecteurs(DONNEES.vecteurs), DONNEES.modele), DONNEES.boutique), fil = $("#fil"), champ = $("#message"), NOMS = { livraison: "Livraison", remboursement: "Remboursement", produit: "Produit", compte: "Compte", service: "Service client", colere: "Colère", satisfait: "Satisfaction", autre: "Hors sujet" };
  let e;
  const el = (t, c, x) => { const n = document.createElement(t); if (c) n.className = c; if (x != null) n.textContent = x; return n; };
  function bulle(qui, t) { const b = el("p", "bulle " + qui); b.append(el("span", "cache", qui === "client" ? "Vous : " : "Assistant : "), t); fil.append(b); fil.scrollTop = fil.scrollHeight; }
  function boutons(c) { const z = $("#choix"); z.replaceChildren(...c.map(x => { const b = el("button", "", x); b.type = "button"; b.onclick = () => { envoyer(x); champ.focus({ preventScroll: true }); }; return b; })); }
  function envoyer(t) {
    t = t.trim().slice(0, 400); if (!t) return;
    const s = A.repondre(e, t); e = s.etat; bulle("client", s.lu.masque ? "[numéro masqué]" : t); s.messages.forEach(m => bulle("robot", m));
    boutons(e.transfert ? ["Nouvelle conversation"] : s.choix); if (e.transfert) $("#choix button").onclick = debut;
    lire(s.lu, s.lu.masque ? "" : t);
  }
  function lire(lu, t) {
    $("#regle").textContent = lu.regle || "Écrivez un message pour voir comment il est lu.";
    const vu = lu.probas && lu.connus > 0;
    if (vu || !t) { // un simple numéro ou un « oui » ne change pas le sujet affiché
    $("#sujets").replaceChildren(...Object.keys(NOMS).map(k => { const v = vu ? lu.probas[k] : 0, l = el("li"), h = el("div", "nom"), p = el("div", "piste"), i = el("i"); h.append(el("span", "", NOMS[k]), el("span", "", vu ? pct(v) : "")); i.style.width = v * 100 + "%"; if (vu && k === lu.sujet && v >= .5) l.className = "sur"; p.append(i); l.append(h, p); return l; }));
    const m = $("#mots-lus"); m.replaceChildren();
    if (lu.utiles && lu.utiles.length) { const u = new Set(lu.utiles); t.split(/([\p{L}]+)/u).forEach(x => m.append(u.has(sansAccents(x)) ? el("mark", "", x) : x)); } else m.textContent = vu ? "Aucun mot ne pèse vraiment." : "Rien à lire pour l'instant.";
    }
    const f = [...e.faits, ...e.actions.map(a => "Fait : " + { remboursement: "remboursement de " + nf(a.montant || 0, (a.montant || 0) % 1 ? 2 : 0) + " €", annulation: "commande annulée et remboursée", alerte: "alerte de livraison", retour: "étiquette de retour", enquete: "enquête transporteur" }[a.type])];
    if (e.transfert) f.push("Transmis" + (e.transfert.priorite === "haute" ? " en priorité" : "") + " : " + e.transfert.motif.toLowerCase());
    $("#dossier").replaceChildren(...(f.length ? f : ["Rien pour l'instant."]).map(x => el("li", "", x)));
  }
  function debut() { e = A.nouveau(); fil.replaceChildren(); bulle("robot", "Bonjour, je suis l'assistant de la boutique. Que se passe-t-il ?"); boutons(["Où est mon colis ?", "Je veux être remboursé", "Mon article est cassé", "On m'a prélevé 49 euros"]); lire({}, ""); }
  $("#ecrire").onsubmit = ev => { ev.preventDefault(); envoyer(champ.value); champ.value = ""; };
  $("#recommencer").onclick = debut;
  const J = d => d.split("-").reverse().slice(0, 2).join("/");
  $("#commandes").replaceChildren(...Object.entries(DONNEES.boutique.commandes).map(([n, c]) => { const l = el("li"), b = el("button", "", n); b.type = "button"; b.setAttribute("aria-label", `Donner le numéro ${n}, ${c.article}`); b.onclick = () => envoyer(n);
    l.append(b, el("span", "", `${c.article}, ${nf(c.montant, c.montant % 1 ? 2 : 0)} €`), el("small", "", { en_route: `Attendue le ${J(c.prevue || "")}, toujours en route`, livree: `Notée livrée le ${J(c.livree || "")}`, retour_recu: `Retour reçu le ${J(c.retour || "")}, pas remboursé`, preparation: "En préparation" }[c.statut])); return l; }));
  debut();
})();
