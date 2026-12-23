# API VeloPulse — référence HTTP

> Contrat de l'API v0.1.0. Source de vérité : [`app/main.py`](../app/main.py) et
> [`app/classes.py`](../app/classes.py). Ce document décrit le comportement **réellement
> implémenté**, y compris les cas limites connus.

## Vue d'ensemble

- **Base URL locale** : `http://127.0.0.1:8000`
- **Format** : JSON (`application/json`) pour toutes les réponses, y compris les erreurs.
- **Authentification** : aucune.
- **Versionnement** : pas de préfixe d'URL ; la version est exposée par `GET /version`.
- **Paramètres** : aucun endpoint n'accepte de paramètre de requête ni de corps.
- **Source amont** : flux GBFS Vélib' Métropole (Smovengo), sans clé :

| Rôle | URL amont | Champs utilisés |
|---|---|---|
| Infos stations (statique) | `.../opendata/Velib_Metropole/station_information.json` | `station_id`, `name`, `capacity` |
| Statut stations (temps réel) | `.../opendata/Velib_Metropole/station_status.json` | `station_id`, `num_bikes_available`, `last_reported`, `is_renting`, `is_returning` |

Préfixe complet : `https://velib-metropole-opendata.smovengo.cloud/`.

> Les réponses amont contiennent ~1 500 stations ; VeloPulse ne conserve que les 3 stations
> surveillées et ignore les champs inconnus (`extra="ignore"`).

### Stations surveillées

| `station_id` (GBFS) | Code Opendatasoft (docs) | Nom |
|---:|---|---|
| `82550543` | `16030` | Place de Barcelone - Mirabeau |
| `237624030` | `9032` | Mathurins - Auber |
| `54000610` | `16025` | Jean de la Fontaine - Boulainvilliers |

La correspondance nom ↔ `station_id` a été vérifiée en live le 2026-12-22. La liste est
codée en dur dans `WATCHED_STATIONS` (`app/main.py:35`) ; sa configuration par variable
d'environnement (`VELIB_STATIONS`) est prévue à l'itération 1.3.

---

## Endpoints

### `GET /version`

Renvoie la version SemVer de l'application, lue dans la variable d'environnement
`VERSION` (chargée depuis `app/.env` au démarrage).

**Réponse `200 OK`**

```json
{"version": "v0.1.0"}
```

Si `VERSION` n'est pas définie, la réponse est `{"version": null}` (voir Dépannage README).
Aucun appel amont n'est effectué.

---

### `GET /healthz`

Sonde de liveness : vérifie seulement que le processus HTTP répond.
**Ne teste ni l'upstream, ni la fraîcheur des données** (le readiness `/readyz` arrive en 2.1).

**Réponse `200 OK`**

```json
{"status": "ok"}
```

---

### `GET /availability`

Renvoie l'état temps réel des 3 stations surveillées.

#### Codes de statut

| Code | Signification | Condition |
|---:|---|---|
| `200` | OK | Réponse complète : les 3 stations sont présentes |
| `202` | Accepted (résultat partiel) | Au moins une station surveillée est absente d'un des deux flux ; le champ `missing` la liste |
| `503` | Service Unavailable | Upstream en panne, trop lent, ou réponse invalide (voir tableau des erreurs) |

#### Schéma de réponse `200`

```json
{
  "last_update": 1797958709,
  "stale": false,
  "missing": [],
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
    }
  ]
}
```

#### Champs racine

| Champ | Type | Description |
|---|---|---|
| `last_update` | `integer` | Horodatage Unix (secondes) `lastUpdatedOther` du flux `station_status` amont |
| `stale` | `boolean` | Fraîcheur du **cache mémoire** (âge > intervalle de rafraîchissement). Vaut `false` sur toute réponse servie après un rafraîchissement réussi ; voir « Fraîcheur & cache » |
| `stations` | `array<Station>` | Stations présentes dans les **deux** flux, dans l'ordre de `WATCHED_STATIONS` |
| `missing` | `array<integer>` | `station_id` surveillés absents d'au moins un des deux flux (ordre de `WATCHED_STATIONS`) ; vide en nominal |

#### Objet `Station`

| Champ | Type | Source amont | Description |
|---|---|---|---|
| `id` | `integer` | `station_id` | Identifiant GBFS de la station |
| `name` | `string` | `station_information.name` | Nom de la station (défaut si absent : `"Nom de station introuvable"`) |
| `capacity` | `integer` | `station_information.capacity` | Capacité totale de la station (défaut si absent : `-1`) |
| `bikes_available` | `integer` | `station_status.num_bikes_available` | Vélos disponibles |
| `last_reported` | `integer` | `station_status.last_reported` | Horodatage Unix (s) du dernier report de la station |
| `is_renting` | `boolean` | `station_status.is_renting` | `1` → `true`, `0` → `false` (défaut : `false`) |
| `is_returning` | `boolean` | `station_status.is_returning` | `1` → `true`, `0` → `false` (défaut : `false`) |
| `stale` | `boolean` | calculé | `true` si `now - last_reported > 3600 s` (1 h) |

Champs amont non listés (`num_docks_available`, coordonnées, etc.) : ignorés et absents de la
réponse. Les valeurs calculées (`stale`) et les conversions (`is_renting`/`is_returning` en
booléens) sont faites par VeloPulse.

#### Réponse `202 Accepted` (résultat partiel)

Même schéma que `200`, avec `missing` non vide. Une station absente d'un flux est omise de
`stations` (elle n'est jamais complétée par des valeurs inventées).

```json
{
  "last_update": 1797958709,
  "stale": false,
  "missing": [54000610],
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
    }
  ]
}
```

Cas particulier : si **aucune** station n'est présente (flux valides mais liste vide), la
réponse est `202` avec `"stations": []` et `"missing": [82550543, 237624030, 54000610]`.

#### Réponses `503 Service Unavailable`

Format : `{"detail": "<message>"}` (généré par `HTTPException` FastAPI).

| `detail` | Cause côté amont |
|---|---|
| `"Invalid schema (<Modèle>)"` | JSON valide mais schéma invalide : champ requis manquant, mauvais type, `data.stations` non liste… |
| `"Upstream timeout"` | Pas de réponse en **3 s** (`httpx.TimeoutException`) |
| `"Upstream HTTP <code>"` | Réponse HTTP 4xx/5xx de l'upstream (ex. `"Upstream HTTP 500"`, `"Upstream HTTP 404"`) |
| `"Upstream unreachable"` | Erreur réseau/DNS/connexion (`httpx.RequestError` hors timeout) |
| `"Upstream invalid JSON"` | Corps de réponse non JSON (ex. page HTML) |

```json
{"detail": "Upstream timeout"}
```

Format des erreurs de schéma : `"Invalid schema (<Modèle>)"`, où `<Modèle>` est le nom du
modèle Pydantic dont la validation a échoué : `UpdatedInfos` (flux `station_information`),
`UpdatedStatus` (flux `station_status`) ou `StationVelib` (validation de la fusion finale).
Exemples : `"Invalid schema (UpdatedInfos)"`, `"Invalid schema (UpdatedStatus)"`.

Aucun retry n'est effectué à ce stade (prévu en 2.1). Les erreurs non listées (bug interne)
donnent une `500` générique FastAPI.

---

## Fraîcheur, cache et pannes

- **Cache** : en mémoire, dans le processus (`StationsMemory`). Aucun cache distribué, aucune
  persistance ; un redémarrage vide le cache.
- **Timeout amont** : 3 s par appel HTTP (`fetch_data(timeout=3)`).
- **Appels par rafraîchissement** : 2, séquentiels (`station_information` puis `station_status`).
  Le cache n'est mis à jour que si **les deux** appels et la fusion réussissent.
- **Intervalle de rafraîchissement** : `max(900 s, ttl amont)`. Le flux live annonce `ttl = 3600`,
  donc **1 h** en pratique ; le plancher de 900 s (15 min) évite de marteler l'upstream.
- **Verrou** : `asyncio.Lock` pour éviter que des requêtes concurrentes déclenchent plusieurs
  rafraîchissements simultanés (par processus ; chaque worker a son propre cache et son verrou).
- **`stale` station** : `now - last_reported > 3600 s` (constante `STATION_STALE`). Une station
  périmée reste servie, signalée par `stale: true`, et le code HTTP reste `200`/`202`.
- **`stale` racine** : reflète l'âge du cache par rapport à l'intervalle de rafraîchissement.
  En pratique, un cache périmé déclenche un rafraîchissement : soit il réussit (`stale: false`),
  soit l'API renvoie `503`. Ce champ vaut donc `false` sur toute réponse `200`/`202` servie.
- **Politique de panne : fail-closed assumée**. Quand le cache est expiré et que l'upstream
  échoue, l'API renvoie `503` ; elle **ne sert pas** l'ancien cache avec `stale: true`.
  Choix à rediscuter (fail-open) si la disponibilité prime sur la fraîcheur.
- **Fraîcheur amont non contrôlée au niveau racine** : `stale` racine est calculé sur l'heure
  de récupération locale, pas sur `lastUpdatedOther`. Une donnée amont ancienne mais récupérée
  avec succès reste signalée `stale: false` au niveau racine ; seuls les `stale` par station
  (via `last_reported`) la détectent.
- **Cache des réponses partielles** : une réponse `202` (stations manquantes) est mise en cache
  et resservie telle quelle jusqu'à l'expiration de l'intervalle de rafraîchissement.

---

## Validation des données amont

Modèles Pydantic (`app/classes.py`) :

- `UpdatedInfos` / `UpdatedStatus` : `data.stations` (liste), `lastUpdatedOther` (requis),
  `ttl` (défaut `3600`).
- `StationInfos` : `station_id` (requis, alias), `name` (défaut placeholder), `capacity`
  (défaut `-1`, doit être `>= -1`).
- `StationStatus` : `station_id` (requis, alias), `num_bikes_available` (requis),
  `last_reported` (requis), `is_renting` / `is_returning` (défaut `0`).
- `StationVelib` : fusion `StationInfos` + `StationStatus` après validation ; c'est le schéma
  de sortie d'une `Station`.
- Toute `ValidationError` est convertie en `UpstreamSchemaError` avec le message
  `Invalid schema (<Modèle>)` → `503` (`<Modèle>` = `UpdatedInfos`, `UpdatedStatus` ou
  `StationVelib`).

**Effet de bord à connaître** : les champs optionnels ont des valeurs par défaut permissives
(`name` placeholder, `capacity = -1`, `is_renting`/`is_returning` = `false`). Un champ manquant
dans un enregistrement de station ne déclenche donc pas de `503`, contrairement à un champ
racine ou à un type invalide. `name` et `capacity` sont requis par le contrat GBFS ; à durcir
ou à documenter comme tolérance assumée.

---

## Tests et injection de dépendance

- Le client HTTP est injecté par la dépendance FastAPI `get_http_client()` (`app/main.py`) :
  elle ouvre un `httpx.AsyncClient` (timeout 3 s) par requête et le ferme en sortie. Elle est
  passée à `get_availability` via `Depends`, puis transmise à `fetch_data()` et aux fonctions
  `fetch_stations_*()`.
- Les tests de `GET /availability` (`app/tests/test_availability.py`) remplacent cette
  dépendance avec `app.dependency_overrides[get_http_client]` et un client construit sur
  `httpx.MockTransport` (`http_client_override()` dans `app/tests/fakes.py`). Aucun patch de
  `httpx.AsyncClient`, aucune requête réseau réelle.

---

## Exemples

```bash
# Nominal
curl -i http://127.0.0.1:8000/availability

# Vérifier uniquement le code HTTP
curl -s -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/availability

# Version et liveness
curl http://127.0.0.1:8000/version
curl http://127.0.0.1:8000/healthz
```

Documentation interactive FastAPI (indicative, sans `response_model` détaillé) :
`http://127.0.0.1:8000/docs` et `http://127.0.0.1:8000/openapi.json`.

---

## Configuration

| Variable | Rôle | Défaut | Exemple |
|---|---|---|---|
| `VERSION` | Version SemVer renvoyée par `/version` | aucune (`null`) | `v0.1.0` |

Les variables sont chargées depuis `app/.env` (non versionné) via `python-dotenv` ;
voir `app/.env.example`.

---

## Limites connues (v0.1.0)

- 3 stations codées en dur (pas encore de `VELIB_STATIONS`).
- Pas de `/metrics`, pas de `/readyz`, pas de logs applicatifs, pas de retry.
- Cache local au processus, perdu au redémarrage et non partagé entre workers.
- Deux appels amont séquentiels par rafraîchissement ; client HTTP injecté par requête,
  sans pool partagé entre requêtes.
- Pas de gestion CORS ni d'en-têtes `Cache-Control`.
- Pas de champs docks libres (`num_docks_available`) ni de coordonnées dans la réponse.
- Pas de versionnage d'URL ; compatibilité à gérer le jour où le contrat évolue.

## Voir aussi

- [`docs/SOURCES.md`](SOURCES.md) — source de données et risques.
- [`docs/ROADMAP.md`](ROADMAP.md) — itération 1.2 (contrat `/availability`) et suites.
- [`docs/GLOSSARY.md`](GLOSSARY.md) — termes (stale, upstream, 503, 202, fail-open/closed…).
- Tests : [`app/tests/test_availability.py`](../app/tests/test_availability.py).
