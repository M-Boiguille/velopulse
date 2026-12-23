# VeloPulse — Paris mobility availability API

> API de disponibilité temps réel des stations Vélib' à Paris, construite comme projet DevOps de bout en bout.

## But

Exposer en JSON la disponibilité temps réel de stations Vélib' à Paris (3 par défaut),
puis ajouter progressivement les pratiques DevOps autour de ce service : tests, conteneur,
CI/CD, Kubernetes, IaC, observabilité, sécurité et GitOps.

## Source de données

- Vélib' Métropole — Paris, temps réel, sans authentification.
- Flux **GBFS** opéré par Smovengo, sans clé :
  `station_information.json` (statique) et `station_status.json` (temps réel).
- 3 stations par défaut, avec leurs `station_id` GBFS : `82550543` (Place de Barcelone - Mirabeau),
  `237624030` (Mathurins - Auber), `54000610` (Jean de la Fontaine - Boulainvilliers).
- Détails, mapping et tradeoffs : [`docs/SOURCES.md`](docs/SOURCES.md).

## Démarrage local

```bash
git clone https://github.com/M-Boiguille/velopulse.git
cd velopulse
```

### Prérequis

- Python 3.12 (`python3.12` disponible dans le `PATH`)
- `make` et `curl`
- Docker (pour la section conteneur)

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

L'API écoute sur `http://127.0.0.1:8000` (Ctrl+C pour arrêter). La configuration est lue
depuis `app/.env` par `pydantic-settings` ; les variables d'environnement ont priorité sur `.env`.

### Test (lint + tests)

```bash
make test
```

Installe les dépendances de test, lance `pytest` et `ruff check .`.

### Vérifier manuellement (format JSON)

```bash
curl http://127.0.0.1:8000/version
curl http://127.0.0.1:8000/healthz
curl http://127.0.0.1:8000/availability
```

Toutes les réponses sont en JSON (`Content-Type: application/json`), y compris les erreurs :
une erreur amont renvoie `503` avec `{"detail": "<message>"}`. Exemples :

```json
{"version":"v0.1.0"}
{"status":"ok"}
```

```json
{
  "last_update": 1797958709,
  "stale": false,
  "stations": [
    {
      "id": 82550543,
      "name": "Place de Barcelone - Mirabeau",
      "capacity": 55,
      "bikes_available": 23,
      "last_reported": 1797958684,
      "is_renting": true,
      "is_returning": true,
      "stale": false
    },
    {
      "id": 237624030,
      "name": "Mathurins - Auber",
      "capacity": 36,
      "bikes_available": 12,
      "last_reported": 1797958680,
      "is_renting": true,
      "is_returning": true,
      "stale": false
    },
    {
      "id": 54000610,
      "name": "Jean de la Fontaine - Boulainvilliers",
      "capacity": 36,
      "bikes_available": 9,
      "last_reported": 1797958678,
      "is_renting": true,
      "is_returning": true,
      "stale": false
    }
  ],
  "missing": []
}
```

`/availability` répond `200` si toutes les stations configurées sont présentes, `202` avec la
liste `missing` si au moins une station manque dans un flux, et `503` en cas de panne ou de
réponse amont invalide. Contrat complet (schémas, fraîcheur, cache 24 h des infos) :
[`docs/API.md`](docs/API.md).

## Docker

### Build

```bash
docker build -t velopulse:latest .
```

`.dockerignore` exclut `app/.env*`, `.venv`, `.git`, les caches et les tests : l'image ne
contient aucun fichier `.env` ni secret. L'image s'exécute avec l'utilisateur non-root
`appuser` (créé par le `Dockerfile`, propriétaire de `/app`).

### Run

Les variables critiques sont obligatoires à l'exécution ; elles ne sont pas intégrées à l'image.
L'exemple suivant configure les 3 stations par défaut et le timeout à 3 s :

```bash
docker run --rm --name velopulse \
  -p 8000:8000 \
  -e VERSION=v0.1.0 \
  -e VELIB_STATIONS='[82550543, 237624030, 54000610]' \
  -e TIMEOUT=3 \
  velopulse:latest
```

Alternative avec le Makefile : `make docker-run` lance le conteneur avec
`--env-file app/.env` (donc après `make build`) ; `make docker-build` reconstruit l'image et
`make docker-re-run` enchaîne les deux. `TIMEOUT` est optionnel (fallback à 3 s), mais
`VERSION` et `VELIB_STATIONS` doivent être fournies et non vides.

### Healthcheck

L'image définit un `HEALTHCHECK` Docker :

| Paramètre | Valeur |
|---|---|
| Commande | `GET http://127.0.0.1:8000/healthz` via `urllib.request` (timeout 2 s) |
| `start-period` | `5s` |
| `interval` | `1m` |
| `timeout` | `30s` |
| `retries` | `3` |

Vérification :

```bash
docker inspect --format '{{.State.Health.Status}}' velopulse
# healthy
```

`/healthz` est une sonde de **liveness** : elle vérifie que le processus HTTP répond, sans
tester l'upstream Vélib' ni la fraîcheur des données. Un conteneur peut donc être `healthy`
alors que `/availability` renvoie `503` si l'upstream est en panne (le readiness `/readyz`
arrivera en 2.1).

### Taille de l'image et choix single-stage slim

```bash
docker image inspect velopulse:latest --format '{{.Size}}'
# 146229126 octets, soit ~146 MB
```

L'image pèse **~146 MB** (146 229 126 octets mesurés) avec `python:3.12-slim` en
**single-stage**. Ce choix est suffisant ici : l'application est du Python pur, toutes les
dépendances sont des wheels précompilées épinglées dans `app/requirements.txt`, et
`pip install --no-cache-dir` évite de conserver le cache pip. Un build **multi-stage** ou une base
**alpine** ajouterait de la complexité (copie de venv/site-packages, permissions, compatibilité
musl pour certaines wheels) pour un gain marginal à cette taille. `slim` (Debian) reste plus
prévisible qu'alpine pour les wheels et fournit Python 3.12 clé en main.

### Variables d'environnement

| Variable | Rôle | Défaut / comportement si absente | Exemple |
|---|---|---|---|
| `VERSION` | Version SemVer renvoyée par `/version` | **Critique** : vide/absente → `RuntimeError` au démarrage | `v0.1.0` |
| `VELIB_STATIONS` | Liste JSON des `station_id` GBFS à surveiller | **Critique** : vide/absente → `RuntimeError` au démarrage | `[82550543, 237624030, 54000610]` |
| `TIMEOUT` | Timeout HTTP des appels upstream, en secondes | Non critique : absent → fallback à `3` avec log warning | `3` |

Comportement si une variable critique manque : le `lifespan` FastAPI lève une `RuntimeError`
avant d'accepter du trafic ; l'application (ou le conteneur) s'arrête au démarrage et ne sert
aucune réponse (`/version` ne renvoie pas `null`, `/availability` ne renvoie pas de liste vide).
`TIMEOUT` absent est le seul cas toléré : un warning est loggé et le client HTTP utilise 3 s.
Une valeur mal formée (JSON invalide pour `VELIB_STATIONS`, entier invalide pour `TIMEOUT`) fait
également échouer le démarrage via `pydantic-settings`.

En local, `make build` copie `app/.env.example` vers `app/.env` ; en Docker, `.env` est exclu de
l'image et les variables sont passées à l'exécution avec `-e` (ou `--env-file`).

### Dépannage

- `python3.12: command not found` → installer Python 3.12 et vérifier `python3.12 -V`.
- `Address already in use` sur le port 8000 → identifier le processus (`ss -ltnp | grep 8000`)
  et l'arrêter avant `make run` / `docker run`.
- `RuntimeError: env var missing -> VELIB_STATIONS=[<int>]` ou `VERSION='<str>'` au démarrage →
  définir la variable manquante (ou compléter `app/.env` en local / passer `-e` en Docker).
- Warning `Fallback on '3 seconds' default value` → `TIMEOUT` absent ; comportement normal,
  définir `TIMEOUT=...` pour choisir une autre valeur.
- Conteneur `unhealthy` → vérifier que le port 8000 écoute dans le conteneur et consulter
  `docker logs velopulse` ; `/healthz` ne dépend pas de l'upstream.
- `/availability` renvoie `503` → l'API est vivante mais l'upstream Vélib' est en panne, trop
  lent ou renvoie un schéma invalide ; voir `{"detail": ...}` et [`docs/API.md`](docs/API.md).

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
- Itération 1.2 : `/availability` sur le flux GBFS Smovengo, cache mémoire et tests sans réseau.
- Itération 1.3 : image Docker `python:3.12-slim` non-root, healthcheck, configuration par
  variables d'environnement et documentation de la PR.
- Prochaine étape : itération 1.4 — CI GitHub Actions.

## Non-objectifs de la v0

Pas de frontend, pas de base de données, pas de multi-source, pas de microservices,
pas de cache distribué, pas d'AKS permanent. Un outil doit résoudre un problème observé.
