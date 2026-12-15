# VeloPulse — Paris mobility availability API

> API de disponibilité temps réel des stations Vélib' à Paris, construite comme projet DevOps de bout en bout.

## But

Exposer en JSON la disponibilité temps réel de 3 stations Vélib' à Paris, puis ajouter
progressivement les pratiques DevOps autour de ce service : tests, conteneur, CI/CD,
Kubernetes, IaC, observabilité, sécurité et GitOps.

## Source de données

- Vélib' Métropole — Paris, temps réel, sans authentification.
- API Opendatasoft v2.1 (plateforme **Huwise**, ex-Opendatasoft).
- 3 stations de travail : `16030`, `9032`, `16025` (à re-vérifier au démarrage).
- Détails et endpoints : [`docs/SOURCES.md`](docs/SOURCES.md).

## Roadmap

- [`docs/ROADMAP.md`](docs/ROADMAP.md) : roadmap spirale v0, 3 passes / 16 itérations.
- [`docs/COURSES.md`](docs/COURSES.md) : prérequis KodeKloud ciblés par itération.
- [`docs/templates/calibration.md`](docs/templates/calibration.md) : calibration continue, remplie au fil des itérations.

## État actuel

- Dépôt initialisé le 2026-12-15, historique neuf.
- Aucun code applicatif.
- Prochaine étape : passe 0 (charter, calibration ouverte, branche, issues), puis itération 1.1.

## Non-objectifs de la v0

Pas de frontend, pas de base de données, pas de multi-source, pas de microservices,
pas de cache distribué, pas d'AKS permanent. Un outil doit résoudre un problème observé.
