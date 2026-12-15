# Charter — VeloPulse v0

> Document de cadrage court (1 page). Décisions vérifiables ; le détail des itérations vit dans
> `docs/ROADMAP.md`.

## 1. Objectif

VeloPulse expose en JSON la disponibilité temps réel de 3 stations Vélib' à Paris, pour un
développeur qui veut brancher ces données dans son propre outil sans gérer la source.
Succès : après un `git clone`, il configure ses stations et obtient une réponse à jour en
quelques secondes, sans clé d'API.

## 2. Hors-scope (ce qu'on ne fait PAS)

- Pas de frontend : l'API est le produit.
- Pas de base de données dans un premier temps : aucune persistance.
- Pas de fraîcheur à la seconde : une granularité de 15 min suffit.
- Pas de multi-source : une seule source (Vélib' Paris) ; RTE, météo et carburants sont hors v0.

## 3. Méthode de travail

- Méthode choisie : **Kanban**
- Pourquoi : simplicité et efficacité pour un travail en solo ; itérations courtes (1–5 j),
  pas de cérémonies Scrum.
- Colonnes du board : Todo / In Progress / Done
- Limite WIP : 2

## 4. Contraintes

- Temps : 40 h/semaine (temps plein)
- Environnement : KodeKloud Playgrounds + Kind + Azure AKS (garde-fous de coût)
- Serveur local : Ryzen 5 4500, 16 Go, Ubuntu
- Budget : 100 $/mois max pour Azure (alerte budget en itération 2.4)
- Langue : FR (docs) / EN (code, noms de fichiers)

## 5. Données & dépendances externes

- Source : **Vélib' Paris** — API Opendatasoft v2.1 (Huwise, ex-Opendatasoft), temps réel, sans auth.
- Endpoint et champs : voir `docs/SOURCES.md`.
- 3 codes station retenus : `16030`, `9032`, `16025` — vérifiés en live le 2026-12-15
  (3/3 présentes ; `9032` : 0 borne disponible, bon cas de test).
- **Risque** : rate limit / latence / indisponibilité / donnée stale.
  Mitigation : timeout, retry limité, fixtures/mocks, champ `stale`, `/readyz`.
- Fréquence de rafraîchissement : à décider en itération 1.2 avec le seuil `stale`.

## 6. Critères de succès de la passe 0

- [x] Fiche de calibration ouverte (pas de test initial complet)
- [ ] Board Kanban opérationnel (itérations en issues)
- [x] Méthode choisie + justifiée
- [x] 3 codes station Vélib' vérifiés en live
- [ ] Ce charter complété et commité
- [x] Aucun code applicatif

## 7. Décisions déjà prises

- Stack : Python + FastAPI ; lint : ruff.
- Cloud : Kind + AKS (les deux).
- Dépôt : `M-Boiguille/velopulse`, branche `spiral/v0`.
