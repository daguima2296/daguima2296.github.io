# Détection de fraude aux arrêts maladie

**Démo :** https://daguima2296.github.io/projets/detection-fraude.html

Données entièrement fictives. Projet réalisé en 2026 avec l'aide de Claude, sans aucun code ni donnée de mission.

## Choix de méthode
- **Ne jamais utiliser le futur.** Les 22 variables sont calculées avec ce qui était connu le jour du dépôt. Une fraude n'entre dans l'historique d'un médecin que 60 jours plus tard, après le contrôle. Un test automatique efface le futur et vérifie que rien ne bouge.
- **Trouver les liens entre dossiers.** Certains fraudeurs semblent normaux un par un. Le programme relie les assurés par compte bancaire et par médecin, et accepte que des couples partagent un compte.
- **Comparer avant de compliquer.** Quatre approches, des règles d'un tableur au gradient boosting, apprennent sur 2023 et 2024, puis sont jugées sur 2025.
- **Raisonner en euros.** Les probabilités sont calibrées. Chaque contrôle coûte 45 €, et 80 % du montant d'une fraude trouvée est récupéré. Ces deux hypothèses se changent en une ligne.

## Fichiers
- `fraude/generer.py` : arrêts fictifs, avec trois mécanismes cachés
- `fraude/variables.py` : 22 variables sans fuite du futur
- `fraude/modeles.py` : quatre approches, calibration, gain en euros
- `fraude/expliquer.py` : raisons de chaque alerte

## Limites
- Les fraudes sont fictives : ces résultats valident la méthode, pas une performance réelle.
- La précision sur 300 contrôles se situe entre 50 et 64 %, avec 95 % de confiance. Un score ne décide jamais seul : un gestionnaire vérifie.

## Lancer
```
pip install -r requirements.txt
python lancer.py
pytest
```
