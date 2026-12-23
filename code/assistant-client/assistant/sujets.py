"""Étiquetage automatique : des indices par sujet, et on s'abstient dès qu'il y a un doute.

Aucun des avis n'indique son sujet. Plutôt que d'en étiqueter 13 000 à la main, on repère
ceux dont le sujet est évident, et le modèle apprend le reste de leur vocabulaire.
"""
import re

SUJETS = ["livraison", "remboursement", "produit", "compte", "service"]
INDICES = {
    "livraison": [r"livr(aison|eur|é|er|ée|és)\b", r"colis", r"(jamais|toujours pas|pas|rien) (été )?re[çc]u", r"retard", r"transporteur|chronopost|colissimo|\bdpd\b|mondial relay|la poste", r"point relais", r"\bsuivi\b", r"délais?\b"],
    "remboursement": [r"rembours", r"rétract", r"\bretour(n|s|\b)(?! d['e])", r"renvoy"],
    "produit": [r"défectueu", r"cass[ée]", r"en panne|tombe? en panne", r"ne (fonctionne|marche)", r"non conforme|pas conforme", r"contrefa|copie|imitation", r"mauvaise? (article|produit|qualité|taille|couleur)", r"qualité", r"abîm|endommag", r"ne correspond", r"boîte vide|colis vide", r"article"],
    "compte": [r"(mon|de|un|le) compte (est|a été|client)?", r"compte.{0,20}(bloqu|suspend|ferm|clotur|désactiv)", r"prélev|prélèv|débité", r"abonnement|\bprime\b|premium", r"mot de passe|identifi|connect", r"carte (bancaire|bleue)|paiement|payer en", r"pirat|usurp"],
    "service": [r"service clients?|\bsav\b|service après", r"(aucune|pas de|sans) réponse", r"ne répond|répondent", r"injoignable|joindre", r"au téléphone|conseill(er|ère)s?\b", r"incompéten", r"réclamation"],
}
INDICES = {s: [re.compile(x, re.I) for x in l] for s, l in INDICES.items()}


def points(texte: str) -> dict[str, int]:
    return {s: sum(bool(x.search(texte)) for x in l) for s, l in INDICES.items()}


def etiqueter(texte: str, marge: int = 1) -> str | None:
    """Le sujet s'il domine nettement les autres, sinon rien."""
    p = sorted(points(texte).items(), key=lambda x: -x[1])
    return p[0][0] if p[0][1] >= p[1][1] + marge and p[0][1] > 0 else None
