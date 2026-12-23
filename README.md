# VeloPulse — Paris mobility availability API

> API de disponibilité temps réel des stations Vélib' à Paris, construite comme projet DevOps de bout en bout.

## But

Exposer en JSON la disponibilité temps réel de 3 stations Vélib' à Paris, puis ajouter
progressivement les pratiques DevOps autour de ce service : tests, conteneur, CI/CD,
Kubernetes, IaC, observabilité, sécurité et GitOps.

## Source de données

- Vélib' Métropole — Paris, temps réel, sans authentification.
- API Opendatasoft v2.1 (plateforme **Huwise**, ex-Opendatasoft).
- 3 stations de travail : `16030`, `9032`, `16025` (vérifiées en live le 2026-12-15).
- Détails et endpoints : [`docs/SOURCES.md`](docs/SOURCES.md).

## Démarrage local

```bash
git clone https://github.com/M-Boiguille/velopulse.git
cd velopulse
```

### Prérequis

- Python 3.12 (`python3.12` disponible dans le `PATH`)
- `make` et `curl`

### Build (installer)

```bash
make build
```

Crée le venv `.venv`, installe `app/requirements.txt` et copie `app/.env.example` vers
`app/.env` s'il n'existe pas encore.

### Run (lancer l'API)

```bash
make run
```

L'API écoute sur `http://127.0.0.1:8000` (Ctrl+C pour arrêter).

### Test (lint + tests)

```bash
make test
```

Installe les dépendances de test, lance `pytest` et `ruff check .`.

### Vérifier manuellement

```bash
curl http://127.0.0.1:8000/version
curl http://127.0.0.1:8000/healthz
```

Sortie attendue :

```json
{"version":"v0.1.0"}
{"status":"ok"}
```

### Variables d'environnement

| Variable | Rôle | Défaut | Exemple |
|---|---|---|---|
| `VERSION` | Version SemVer renvoyée par `/version` | aucun (définie dans `app/.env`) | `v0.1.0` |

### Dépannage

- `python3.12: command not found` → installer Python 3.12 et vérifier `python3.12 -V`.
- `Address already in use` sur le port 8000 → identifier le processus (`ss -ltnp | grep 8000`)
  et l'arrêter avant `make run`.
- `/version` renvoie `null` → `app/.env` absent ou sans `VERSION` ; relancer `make build` ou
  copier `app/.env.example` vers `app/.env`.

## API

Contrat HTTP complet (endpoints, schémas, codes `200`/`202`/`503`, fraîcheur et cache) :
[`docs/API.md`](docs/API.md).

## Roadmap

- [`docs/ROADMAP.md`](docs/ROADMAP.md) : roadmap spirale v0, 3 passes / 16 itérations.
- [`docs/COURSES.md`](docs/COURSES.md) : prérequis KodeKloud ciblés par itération.
- [`docs/templates/calibration.md`](docs/templates/calibration.md) : calibration continue, remplie au fil des itérations.

## État actuel

- Passe 0 terminée le 2026-12-15 : charter, board, issues 1.1 → 3.5.
- Itération 1.1 : API FastAPI (`/version`, `/healthz`), tests pytest, ruff, Makefile.
- Prochaine étape : itération 1.2 (#3) — `/availability` sur la vraie source Vélib'.

## Non-objectifs de la v0

Pas de frontend, pas de base de données, pas de multi-source, pas de microservices,
pas de cache distribué, pas d'AKS permanent. Un outil doit résoudre un problème observé.
