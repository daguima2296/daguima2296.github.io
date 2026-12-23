"""Découpage du texte. La même règle existe en JavaScript (moteur.js) : un test vérifie qu'elles donnent le même résultat."""
import re
import unicodedata


def mots(texte: str) -> list[str]:
    t = unicodedata.normalize("NFD", texte.lower())
    t = "".join(c for c in t if not "\u0300" <= c <= "\u036f")
    # Sept lettres suffisent à réunir « remboursé », « rembourser » et « remboursement ».
    return [m[:7] for m in re.findall(r"[a-z]{2,}", t)]


def traits(texte: str) -> list[str]:
    m = mots(texte)
    return m + [a + " " + b for a, b in zip(m, m[1:])]
