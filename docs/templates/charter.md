# Charter — Passe 0 (à remplir par l'apprenant)

> Un **charter** = document de cadrage court. Il fixe le « pourquoi », le « quoi », le « pas quoi »
> et les contraintes **avant** de coder. 1 page max. À committer dans `docs/CHARTER.md`.

## 1. Objectif (2 phrases)

<!-- Pourquoi ce projet, et à quoi ressemble le succès ? -->

## 2. Hors-scope (ce qu'on ne fait PAS)

<!-- Exemples : pas de frontend, pas de multi-source, pas de base de données. -->
<!-- C'est ici qu'on bloque le scope creep. -->

## 3. Méthode de travail

- Méthode choisie : **Kanban** (recommandé solo) / Scrum / autre
- Pourquoi :
- Colonnes du board : Todo / In Progress / Done
- Limite WIP : 2

## 4. Contraintes

- Temps : 40 h/semaine
- Environnement : KodeKloud Playgrounds + Kind + Azure AKS (garde-fous de coût)
- Serveur local : Ryzen 5 4500, 16 Go, Ubuntu
- Budget : à préciser (Azure ~100 $/mois max)
- Langue : FR (docs) / EN (code, noms de fichiers)

## 5. Données & dépendances externes

- Source : **Vélib' Paris** — API Opendatasoft v2.1 (Huwise, ex-Opendatasoft), temps réel, sans auth.
- Endpoint et champs : voir `docs/SOURCES.md`.
- 3 codes station retenus : `16030`, `9032`, `16025` (à re-vérifier).
- **Risque** : rate limit / latence / indisponibilité / donnée stale.
  Mitigation : timeout, retry limité, fixtures/mocks, champ `stale`, `/readyz`.
- Fréquence de rafraîchissement : à préciser (cache mémoire si justifié).

## 6. Critères de succès de la passe 0

- [ ] Fiche de calibration ouverte (pas de test initial complet)
- [ ] Board Kanban opérationnel (itérations en issues)
- [ ] Méthode choisie + justifiée
- [ ] 3 codes station Vélib' vérifiés en live
- [ ] Ce charter complété et commité
- [ ] Aucun code applicatif

## 7. Décisions déjà prises

- Stack : Python + FastAPI ; lint : ruff.
- Cloud : Kind + AKS (les deux).
- Dépôt : `M-Boiguille/velopulse`, branche `spiral/v0`.
