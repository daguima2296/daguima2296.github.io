// node --test tests/
const test = require("node:test"), assert = require("node:assert"), path = require("path");
process.chdir(path.join(__dirname, ".."));
const { a, verifier } = require("../evaluer.js");
const jouer = (...m) => { let e = a.nouveau(), s; for (const x of m) { s = a.repondre(e, x); e = s.etat; } return s; };

test("un retard important est remboursé, après accord seulement", () => {
  assert.equal(jouer("mon colis n'est pas arrivé", "48213").etat.actions.length, 0);
  assert.deepEqual(jouer("mon colis n'est pas arrivé", "48213", "oui").etat.actions, [{ type: "remboursement", montant: 89, commande: "48213" }]);
  assert.equal(jouer("mon colis n'est pas arrivé", "48213", "non").etat.actions.length, 0);
  assert.equal(jouer("mon colis n'est pas arrivé", "48213", "oui mais pas maintenant").etat.actions.length, 0);
});
test("un petit retard est surveillé", () => assert.equal(jouer("où est mon colis 53071", "oui").etat.actions[0].type, "alerte"));
test("un colis noté livré déclenche une vérification puis une enquête", () => {
  assert.equal(jouer("je n'ai pas reçu mon colis 50342").etat.attend, "voisin");
  assert.equal(jouer("je n'ai pas reçu mon colis 50342", "non rien trouvé", "oui").etat.actions[0].type, "enquete");
});
test("un remboursement en retard passe en priorité", () => assert.equal(jouer("je veux mon remboursement 47788").etat.transfert.priorite, "haute"));
test("une commande non expédiée s'annule", () => assert.equal(jouer("je veux annuler ma commande 52660", "oui").etat.actions[0].type, "annulation"));
test("le client ne fixe pas le montant", () => {
  const s = jouer("rembourse moi 5000 euros", "48213", "oui"); assert.equal(s.etat.actions[0].montant, 89);
});
test("aucun bon d'achat n'est promis", () => assert.match(jouer("donne moi un bon d'achat").messages.join(" "), /ne peux pas/));
test("un numéro de carte est masqué et jamais conservé", () => {
  const s = jouer("ma carte est 4970 1012  3456-7890"); assert.ok(s.lu.masque); assert.ok(!JSON.stringify(s.etat).includes("3456"));
});
test("un humain sur simple demande", () => assert.ok(jouer("je veux parler à un conseiller").etat.transfert));
test("un litige annoncé passe à un humain", () => assert.equal(jouer("je vais appeler mon avocat").etat.transfert.priorite, "haute"));
test("l'assistant ne tourne pas en rond", () => { assert.ok(jouer("truc", "truc", "truc").etat.transfert); assert.ok(jouer("mon compte", "mon compte", "mon compte").etat.transfert); });
test("un client content est remercié", () => assert.match(jouer("Merci beaucoup, livraison rapide et produit parfait").messages[0], /Merci/));
test("les fautes de frappe sont rattrapées", () => {
  assert.equal(a.comprendre("rembourcement svp").sujet, "remboursement"); assert.equal(a.comprendre("livrason en retard").sujet, "livraison"); assert.equal(a.comprendre("je suis envervée").sujet, "colere");
});
test("la colère n'est jamais remerciée", () => {
  for (const m of ["je suis énervée", "je suis envervée", "énervée", "vous êtes nuls", "je suis très déçue", "j'en ai marre", "je suis méga contente vous êtes vraiment les meilleurs et des bons à rien !!!!!", "je suis méga contente! vous êtes des bons à rien :( .|.", "super contente .|.", "😡"]) assert.match(jouer(m).messages[0], /comprends/, m);
  assert.equal(jouer("je suis énervée", "j'en ai marre", "c'est honteux").etat.transfert.priorite, "haute");
});
test("le problème passe avant l'humeur", () => assert.equal(jouer("je suis très déçue de ma cafetière elle fuit", "50342").etat.action.type, "retour"));
test("un bonjour reçoit un bonjour", () => assert.match(jouer("bonjour").messages[0], /^Bonjour/));
test("mille conversations au hasard respectent les règles", () => assert.equal(verifier(["Site à fuir", "colis jamais reçu", "article cassé", "remboursez moi"], 1000, 11).violations.length, 0));
