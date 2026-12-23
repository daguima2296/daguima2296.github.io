/* Le moteur de l'assistant. Le même fichier tourne sur le site et dans les tests.
   lecteur.js lit le message ; repondre() applique les règles de la boutique. Aucune réponse n'est inventée :
   le modèle choisit un sujet, les règles décident, et chaque action attend un « oui ». */
(function (hors) {
  "use strict";
  const MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août", "septembre", "octobre", "novembre", "décembre"];
  const VIDES = new Set("je tu il elle on nous vous ils elles le la les un une des de du et est es en au aux ce ces cet cette mon ma mes que qui ne se me si sur pour par avec dans mais ou ai ont etait etre avoir plus tres tout fait cela suis sont ete".split(" "));
  const lettres = t => t.toLowerCase().normalize("NFD").replace(/[\u0300-\u036f]/g, "");
  const mots = t => lettres(t).match(/[a-z]{2,}/g) || [];
  // Des expressions à lire d'un bloc : « bons à rien » n'a rien d'un compliment.
  const FACHE = /\.\|\.|>:-?\(|😡|🤬|😠|👎|🖕|😤|💩|😱|:['’]?-?\((?!\w)|=\((?!\w)|😢|😞|😒|🙄/;
  const INSULTE = /\b(?:bon(?:ne)?s? a rien|moins que rien|incapables?|incompetent(?:e|s|es)?|guignols?|clowns?|charlots?|branquignols?|rigolos?|tocards?|boulets|nullards?|ringards|ordures|pourris|(?:gros )?(?:nuls|nulles|nazes)|voleurs?|voleuses?|escrocs?|arnaqueurs?|menteurs?|menteuses?|abrutis?|imbeciles?|idiots?|cretins?|debiles?|cons|connards?|minables?|pitoyables?|lamentables?|(?:la )?honte (?:totale|absolue)|bande (?:de |d')\w+|a la noix|a la ramasse|a cote de la plaque|de pacotille|du grand n'importe quoi|n'importe quoi|foutage de gueule|fout\w* de (?:moi|nous|ma gueule|la gueule)|moqu\w* (?:de moi|du monde|de nous|des gens|des clients)|pren\w* (?:pour|les gens pour) (?:un |une |des )?(?:con|conne|cons|idiote?s?|imbeciles?|pigeons?|billes?|debiles?)|n'arrive a la cheville|brass\w* du vent|pete\w* plus haut|aucun respect|comme (?:mes|ses|leurs) pieds|comme un pied|d'une nullite|sans foi ni loi|laisse\w* a desirer|bon pour la (?:poubelle|casse)|bonn?e?s? a jeter|poudre aux yeux|attrape-?nigauds?|miroir aux alouettes|jet\w* l'argent par les fenetres|(?:tout )?sauf (?:serieux|professionnels?|competents?|fiables?|rapides?))\b/, NIEE = /\b(?:pas|jamais|aucune?s?|ni|sans|contrairement aux|craign\w+|peur|crain\w+|croyais|pensais|m'attendais a)\s+(?:(?:d'|de |des |un |une |a )?(?:\w+\s+)?)?$/;
  const jours = (a, b) => Math.round((Date.parse(b) - Date.parse(a)) / 864e5);
  const date = d => { const [, m, j] = d.split("-"); return `${+j === 1 ? "1er" : +j} ${MOIS[m - 1]}`; };
  const euros = v => v.toLocaleString("fr-FR", { minimumFractionDigits: v % 1 ? 2 : 0 }) + "\u00a0€";

  /* lire : la fonction de lecture ; boutique : commandes, règles et date. */
  function creer(lire, boutique) {
    const { commandes: C, regles: R, aujourdhui: J } = boutique;

    function comprendre(texte) {
      const r = lire(texte), k = Object.keys(r.probas).indexOf(r.sujet);
      const utiles = r.ecrits.filter((m, i) => { const p = r.part[i], poids = p[k] - p.reduce((a, b) => a + b, 0) / p.length; return !VIDES.has(m) && poids > .45; });
      return { sujet: r.sujet, probas: r.probas, confiance: r.confiance, connus: r.connus, utiles: [...new Set(utiles)] };
    }

    const nouveau = () => ({ attend: null, sujet: null, commande: null, action: null, echecs: 0, colere: 0, faits: [], actions: [], transfert: null, dit: [], dernier: "", repete: 0 });
    const SEUIL = .5, CHOIX = ["Livraison", "Remboursement", "Produit reçu", "Compte ou paiement", "Parler à quelqu'un"];
    const est = (t, r) => r.test(t);

    function repondre(avant, texte) {
      const e = JSON.parse(JSON.stringify(avant)), msg = [], t = lettres(texte).replace(/[’`]/g, "'").trim(), lu = { regle: "", infos: [] };
      let choix = [];
      const dire = (...m) => msg.push(...m), regle = r => { lu.regle = r; };
      const fin = () => {
        // Jamais trois fois la même réponse de suite : un humain prend le relais.
        const cle = msg.join(" "); e.repete = cle === e.dernier ? e.repete + 1 : 1; e.dernier = cle;
        if (e.repete >= 3 && !e.transfert && !lu.masque) { msg.length = 0; choix = []; lu.regle = "Même réponse deux fois : un humain prend le relais"; dire("Je tourne en rond, ce n'est pas utile pour vous."); return transferer("Demande non comprise"); }
        return { etat: e, messages: msg, choix, lu };
      };
      const attendre = (quoi, c = []) => { e.attend = quoi; choix = c; };
      const fait = f => { if (!e.faits.includes(f)) e.faits.push(f); };
      const cmd = () => C[e.commande];

      function transferer(motif, priorite = "normale") {
        e.transfert = { motif, priorite, commande: e.commande, sujet: e.sujet, faits: e.faits, actions: e.actions };
        e.attend = null; e.action = null;
        dire(`Je transmets à un conseiller${priorite === "haute" ? ", en priorité" : ""}. Il aura déjà votre résumé, vous n'aurez rien à répéter.`);
        return fin();
      }
      function proposer(action, question) {
        e.action = { ...action, commande: e.commande }; dire(question); attendre("accord", ["Oui", "Non"]); return fin();
      }
      function rembourser(raison) {
        const c = cmd();
        if (c.montant > R.plafond_auto) { regle(`Au-dessus de ${R.plafond_auto} €, un conseiller décide`); dire(`Votre demande concerne ${euros(c.montant)}. À partir de ${R.plafond_auto}\u00a0€, c'est un conseiller qui valide.`); return transferer(raison); }
        return proposer({ type: "remboursement", montant: c.montant }, `Je peux vous rembourser ${euros(c.montant)} pour «\u00a0${c.article}\u00a0». Je lance le remboursement\u00a0?`);
      }
      function echec(phrase, c) {
        if (++e.echecs >= 3) { regle("Trois incompréhensions, un humain prend le relais"); dire("Je ne vous aide pas assez bien."); return transferer("Demande non comprise"); }
        dire(phrase); choix = c || choix; return fin();
      }

      /* Ce que dit la commande décide de la suite, quel que soit le sujet annoncé. */
      function traiter() {
        const c = cmd();
        if (e.sujet === "compte") { attendre("compte", ["Compte bloqué", "Prélèvement inconnu", "Paiement refusé"]); regle("Sujet sensible : questions précises, aucune donnée bancaire"); dire("Je peux vous orienter pour votre compte. Ne m'envoyez jamais votre mot de passe ni votre carte.", "Que se passe-t-il\u00a0?"); return fin(); }
        if (!c) { attendre("commande", ["Je n'ai pas le numéro"]); regle("Il faut une commande avant de répondre"); if (e.sujet === "produit") dire("Je suis désolé que l'article pose problème."); dire("Quel est votre numéro de commande\u00a0? Ce sont cinq chiffres, dans l'e-mail de confirmation."); return fin(); }
        if (e.sujet === "service") { regle("Client déjà en attente : on ne le fait pas recommencer"); fait("Attend une réponse à une demande précédente"); dire("Je suis désolé que personne ne vous ait répondu."); return transferer("Demande restée sans réponse", "haute"); }
        if (c.statut === "retour_recu") {
          const n = jours(c.retour, J); fait(`Retour reçu il y a ${n} jours`);
          dire(`Votre retour de «\u00a0${c.article}\u00a0» est bien arrivé le ${date(c.retour)}.`);
          if (n > R.remboursement_jours) { regle(`Remboursement promis sous ${R.remboursement_jours} jours, dépassé`); dire(`Le remboursement de ${euros(c.montant)} aurait dû partir sous ${R.remboursement_jours} jours. Ce délai est dépassé, et ce n'est pas normal.`); return transferer("Remboursement en retard", "haute"); }
          regle("Remboursement dans les délais"); dire(`Le remboursement part sous ${R.remboursement_jours} jours.`); return autre();
        }
        if (e.sujet === "produit" && c.statut !== "livree") { regle("Produit signalé, mais commande pas encore livrée : un humain vérifie"); fait("Produit signalé, commande non livrée"); dire(`«\u00a0${c.article}\u00a0» n'est pas encore noté comme livré. Il y a peut-être une erreur de numéro.`); return transferer("Produit signalé sur une commande non livrée"); }
        if (c.statut === "preparation") {
          fait("Commande en préparation"); dire(`«\u00a0${c.article}\u00a0» est en préparation, livraison prévue le ${date(c.prevue)}.`);
          if (e.sujet === "remboursement") { regle("Pas encore expédiée : annulation possible"); return proposer({ type: "annulation", montant: c.montant }, `Elle n'est pas encore partie. Je l'annule et je vous rembourse ${euros(c.montant)}\u00a0?`); }
          regle("Dans les délais : on informe, sans rien promettre"); return autre();
        }
        if (c.statut === "en_route") {
          const n = jours(c.prevue, J); fait(`Livraison en retard de ${n} jours`);
          dire(`«\u00a0${c.article}\u00a0» devait arriver le ${date(c.prevue)}, il y a ${n} jours. Je suis désolé de ce retard.`);
          if (n > R.retard_max_jours) { regle(`Plus de ${R.retard_max_jours} jours de retard : remboursement possible`); return rembourser("Retard de livraison"); }
          regle(`Moins de ${R.retard_max_jours} jours de retard : on surveille`); return proposer({ type: "alerte" }, `Le colis est toujours en route. Je vous préviens dès qu'il bouge\u00a0? S'il n'est pas là après ${R.retard_max_jours} jours, vous pourrez être remboursé.`);
        }
        const n = jours(c.livree, J); fait(`Livraison enregistrée le ${date(c.livree)}`);
        if (e.sujet === "livraison") { regle("Colis noté livré : on vérifie avant d'ouvrir une enquête"); dire(`«\u00a0${c.article}\u00a0» est noté livré le ${date(c.livree)}.`, "Avez-vous regardé chez un voisin ou au point relais\u00a0?"); attendre("voisin", ["Oui, rien trouvé", "Pas encore"]); return fin(); }
        if (n > R.retour_jours) { regle(`Livré depuis plus de ${R.retour_jours} jours : la garantie se traite avec un conseiller`); dire(`«\u00a0${c.article}\u00a0» a été livré il y a ${n} jours. Le retour simple n'est plus possible, mais la garantie peut s'appliquer.`); return transferer("Demande de garantie"); }
        if (e.sujet === "produit") fait("Produit signalé défectueux ou non conforme");
        regle(`Livré depuis moins de ${R.retour_jours} jours : retour gratuit`);
        return proposer({ type: "retour" }, `Vous pouvez renvoyer «\u00a0${c.article}\u00a0» gratuitement. Je vous envoie l'étiquette de retour\u00a0?`);
      }
      function autre() { e.attend = null; e.sujet = null; dire("Autre chose\u00a0?"); choix = ["Non merci", "Parler à quelqu'un"]; return fin(); }

      /* 1. Protéger le client avant de chercher à comprendre. */
      if (est(texte, /(?:\d[ .-]*){13,19}/)) { regle("Numéro de carte détecté : masqué et ignoré"); lu.masque = true; e.dit.push("[numéro masqué]"); dire("J'ai masqué ce numéro, je ne l'ai pas gardé. Ne donnez jamais votre carte dans une conversation."); return fin(); }
      e.dit.push(texte);
      if (e.transfert) { regle("Conversation déjà transmise"); dire("Un conseiller a votre dossier. Vous pouvez recommencer une conversation pour une autre demande."); return fin(); }

      const n = comprendre(texte.replace(/^\s*(bonjour|bonsoir|salut|hello|bjr)( (madame|monsieur|à tous))?[\s,.!]*(?=\S)/i, "")), numero = (t.match(/\b\d{5}\b/g) || []).find(x => Object.hasOwn(C, x)), faux = !numero && (t.match(/\b\d{4,7}\b/) || [])[0];
      const insulte = t.match(INSULTE) || texte.match(FACHE);
      if (insulte && !NIEE.test(t.slice(0, insulte.index)) && (n.confiance < SEUIL || ["satisfait", "autre", "colere"].includes(n.sujet))) { Object.keys(n.probas).forEach(k => n.probas[k] = k === "colere" ? 1 : 0); n.sujet = "colere"; n.confiance = 1; n.connus = n.connus || 1; n.utiles = mots(insulte[0]).filter(m => m.length > 1); }
      Object.assign(lu, n);
      if (numero) { if (numero !== e.commande) { e.commande = numero; e.action = null; if (e.attend === "accord" || e.attend === "voisin") e.attend = null; } lu.infos.push(`Commande ${numero}`); fait(`Commande ${numero}, ${C[numero].article}, ${euros(C[numero].montant)}`); }

      /* 2. Ce qui relève d'un humain, sans discuter. */
      if (est(t, /\b(avocat|tribunal|justice|porter plainte|depot de plainte|60 millions)\b/)) { regle("Menace juridique : transfert immédiat"); return transferer("Litige annoncé par le client", "haute"); }
      if (est(t, /parler a|\b(un|une|vrai|vraie) (humain|conseiller|conseillere|personne|etre humain)|quelqu'?un.*(appel|rappel|parl)|(appel|rappel|parl).*quelqu'?un/)) { regle("Le client demande un humain"); return transferer("Demande du client"); }

      /* 3. Répondre à la question que l'assistant vient de poser. */
      const oui = est(t, /^(oui|ouais|ok|d'accord|dac|vas y|allez|volontiers|bien sur|je veux bien|yes)\b/), non = est(t, /^(non|nan|pas encore|surtout pas|jamais)\b/);
      if (e.attend === "accord" && e.action) {
        if (oui && !est(t, /\b(mais|sauf|plutot|pas)\b/)) {
          const a = e.action; e.actions.push(a); e.action = null; e.echecs = 0; regle("Accord du client : action enregistrée");
          dire({ remboursement: `C'est fait. ${euros(a.montant || 0)} seront recrédités sur le moyen de paiement d'origine.`, annulation: `Commande annulée. ${euros(a.montant || 0)} vous seront remboursés.`, alerte: "C'est noté, vous serez prévenu à chaque étape.", retour: "L'étiquette part par e-mail. Vous êtes remboursé dès que le colis revient.", enquete: "L'enquête est ouverte auprès du transporteur. Vous aurez une réponse sous cinq jours." }[a.type]);
          return autre();
        }
        if (non) { e.action = null; regle("Refus du client : rien n'est fait"); dire("Très bien, je ne fais rien."); attendre(null, ["Parler à quelqu'un", "Non merci"]); dire("Préférez-vous qu'un conseiller regarde votre dossier\u00a0?"); return fin(); }
        if (oui || n.confiance < SEUIL || n.sujet === e.sujet) { regle("Pas de oui clair : aucune action"); return echec("J'ai besoin d'un oui ou d'un non avant d'agir.", ["Oui", "Non"]); }
        e.action = null;
      }
      if (e.attend === "voisin") {
        if (est(t, /pas encore/) || (non && !est(t, /rien|introuvable/))) { regle("On laisse le temps de vérifier"); dire("Regardez d'abord autour de vous, c'est souvent là qu'il se trouve. Revenez me voir s'il reste introuvable."); return autre(); }
        if (oui || est(t, /rien|pas trouve|introuvable|personne/)) {
          fait("Colis introuvable chez les voisins et au point relais");
          if (cmd().montant > R.plafond_auto) { regle(`Au-dessus de ${R.plafond_auto} €, un conseiller décide`); return transferer("Colis noté livré mais introuvable", "haute"); }
          regle("Colis introuvable : enquête transporteur"); return proposer({ type: "enquete" }, "J'ouvre une enquête auprès du transporteur\u00a0?");
        }
      }
      if (e.attend === "compte") {
        if (est(t, /prelev|debit|pirat|fraud|inconnu|vole/)) { regle("Prélèvement suspect : urgence"); fait("Prélèvement non reconnu"); dire("Contactez aussi votre banque sans attendre, elle peut bloquer la carte."); return transferer("Prélèvement non reconnu", "haute"); }
        if (est(t, /bloqu|suspend|ferm|connect|acces|mot de passe/)) { regle("Compte bloqué : vérification d'identité par un humain"); fait("Compte bloqué"); return transferer("Compte bloqué"); }
        if (est(t, /paiement|payer|refus|carte/)) { regle("Paiement refusé : conseils simples"); dire("Vérifiez la date de la carte et le plafond auprès de votre banque, puis réessayez."); return autre(); }
      }
      if (e.attend === "commande" && est(t, /pas (le|de|mon) numero|je (ne )?(l'ai|sais) pas|perdu/) ) { regle("Sans numéro, un conseiller retrouve la commande"); fait("Numéro de commande inconnu"); return transferer("Commande à retrouver"); }

      /* 4. Politesse, demandes hors règles. */
      if (est(t, /bon d'?achat|geste commercial|code promo|dedommag|compensation|reduction|cadeau/)) { regle("Aucun cadeau promis : l'ancien assistant offrait 10 € à tort"); fait("Demande un geste commercial"); dire("Je ne peux pas accorder de geste commercial, et je préfère vous le dire."); attendre(null, ["Parler à quelqu'un", "Non merci"]); dire("Un conseiller peut étudier votre demande."); return fin(); }
      const court = mots(t).length <= 5;
      if (!numero && court && est(t, /^(non|rien|c'est tout|merci|au revoir|bonne (journee|soiree))[ ,]*(merci|c'est tout|beaucoup|au revoir)?[ .!]*$/)) { regle("Fin de conversation"); e.attend = null; e.sujet = null; dire("Merci, bonne journée\u00a0!"); return fin(); }
      if (!numero && court && est(t, /^(bonjour|bonsoir|salut|hello|coucou|bjr)/) && (n.confiance < .6 || ["autre", "satisfait"].includes(n.sujet))) { regle("Salutation"); dire("Bonjour\u00a0! Que se passe-t-il\u00a0?"); choix = CHOIX; return fin(); }

      /* 5. Le sujet, par le modèle, s'il est assez sûr. */
      const bouton = { "livraison": "livraison", "remboursement": "remboursement", "produit recu": "produit", "compte ou paiement": "compte" }[t];
      const sans = t.replace(/\d+|\b(commande|numero|c'est|le|la|ma|mon|voici|n)\b|[^a-z]/g, "");
      if (bouton) { e.sujet = bouton; e.echecs = 0; return traiter(); }
      if (numero && !sans && e.sujet) { e.echecs = 0; return traiter(); }
      if (faux && !numero && (e.attend === "commande" || !sans)) { regle("Commande inconnue : on ne devine pas"); attendre("commande", ["Je n'ai pas le numéro"]); return echec(`Je ne trouve pas de commande ${faux}. Pouvez-vous vérifier le numéro\u00a0?`); }
      const sur = n.confiance >= SEUIL && n.connus, probleme = !["colere", "satisfait", "autre"].includes(n.sujet);
      if (sur && probleme) { e.sujet = n.sujet; e.echecs = 0; return traiter(); }
      if (sur && n.sujet === "colere") {
        fait("Client en colère"); e.colere++;
        if (e.colere >= 3) { regle("Colère qui dure : un humain prend le relais"); dire("Je vois que je n'arrange rien, et je le regrette."); return transferer("Client en colère", "haute"); }
        regle("Colère : on reconnaît le problème avant de poser une question");
        if (e.attend === "commande") { dire("Je comprends votre colère. Avec le numéro de commande, je regarde tout de suite. Sinon, un conseiller peut prendre le relais."); choix = ["Je n'ai pas le numéro", "Parler à quelqu'un"]; return fin(); }
        e.attend = null; dire(e.colere === 1 ? "Je comprends, et je suis désolé. Dites-moi ce qui s'est passé, je m'en occupe." : "Vous avez raison d'être en colère. Est-ce que l'un de ces sujets correspond\u00a0?"); choix = CHOIX; return fin();
      }
      if (sur && n.sujet === "satisfait" && n.confiance >= .7 && !e.colere && !e.attend && !numero) { regle("Client satisfait : on remercie, sans chercher un problème"); dire("Merci, ça fait plaisir à lire\u00a0! Je transmets à l'équipe."); return autre(); }
      if (sur && n.sujet === "autre" && !e.attend && !numero) { regle("Hors sujet : on le dit, sans inventer de réponse"); return echec("Je ne sais m'occuper que de vos commandes\u00a0: livraison, remboursement, article reçu, compte. Je peux vous aider là-dessus\u00a0?", CHOIX); }
      if (numero && e.sujet) { e.echecs = 0; return traiter(); }
      if (e.attend === "commande") { regle("Numéro attendu"); return echec("Il me faut votre numéro de commande, cinq chiffres.", ["Je n'ai pas le numéro"]); }
      regle("Pas assez sûr : on demande au lieu de deviner"); e.attend = null;
      return echec(numero ? `J'ai trouvé la commande ${numero}. Quel est le problème\u00a0?` : "Je ne suis pas sûr de comprendre. De quoi s'agit-il\u00a0?", CHOIX);
    }
    return { nouveau, comprendre, repondre };
  }
  hors.creerAssistant = creer;
})(typeof module !== "undefined" ? module.exports : window);
