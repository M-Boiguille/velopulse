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

> Les réponses amont contiennent ~1 500 stations ; VeloPulse ne conserve que les stations
> listées dans `VELIB_STATIONS` (3 par défaut) et ignore les champs inconnus (`extra="ignore"`).

### Stations surveillées

| `station_id` (GBFS) | Code Opendatasoft (docs) | Nom |
|---:|---|---|
| `82550543` | `16030` | Place de Barcelone - Mirabeau |
| `237624030` | `9032` | Mathurins - Auber |
| `54000610` | `16025` | Jean de la Fontaine - Boulainvilliers |

La correspondance nom ↔ `station_id` a été vérifiée en live le 2026-12-22. La liste est lue
au démarrage depuis la variable d'environnement `VELIB_STATIONS` (ou `app/.env`), au format
JSON de `station_id` entiers ; elle doit être non vide (voir [Configuration](#configuration)).
Elle est configurable sans modifier le code ; un redémarrage est nécessaire pour la changer.

---

## Endpoints

### `GET /version`

Renvoie la version SemVer de l'application, lue dans la variable d'environnement
`VERSION` (ou `app/.env`) au démarrage.

**Réponse `200 OK`**

```json
{"version": "v0.1.0"}
```

`VERSION` est obligatoire : si elle est absente ou vide, l'application refuse de démarrer
(`RuntimeError` dans le `lifespan`, voir [Configuration](#configuration)) et ne sert aucune
requête. Aucun appel amont n'est effectué.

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

Renvoie l'état temps réel des stations surveillées (3 par défaut, selon `VELIB_STATIONS`).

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
| `stations` | `array<Station>` | Stations présentes dans les **deux** flux, dans l'ordre de `VELIB_STATIONS` |
| `missing` | `array<integer>` | `station_id` surveillés absents d'au moins un des deux flux (ordre de `VELIB_STATIONS`) ; vide en nominal |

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
| `"Upstream timeout"` | Pas de réponse dans le timeout configuré (`TIMEOUT`, 3 s par défaut ; `httpx.TimeoutException`) |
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
- **Timeout amont** : `TIMEOUT` secondes (3 s par défaut ; fallback avec warning si absent).
  Le client `httpx.AsyncClient` est créé une fois au démarrage avec ce timeout et partagé
  entre les requêtes.
- **Appels par rafraîchissement** : 1 ou 2, séquentiels. `station_information` n'est appelé
  que si le cache infos est expiré (24 h) ou vide ; `station_status` est toujours appelé
  pendant un rafraîchissement. Le cache n'est mis à jour que si les appels requis et la
  fusion réussissent.
- **Intervalle de rafraîchissement (statut)** : `max(900 s, ttl amont)`. Le flux live annonce
  `ttl = 3600`, donc **1 h** en pratique ; le plancher de 900 s (15 min) évite de marteler
  l'upstream.
- **Cache infos 24 h** : `name` et `capacity` proviennent de `station_information` et sont
  conservés dans `StationsMemory` ; ils sont réutilisés tant que `infos_last_update` (le
  `lastUpdatedOther` du flux infos) a moins de **24 h** (`H24 = 86400 s`). L'API ne refetch
  donc les infos qu'au premier rafraîchissement (cache vide) puis à l'expiration 24 h, lors
  d'un rafraîchissement du statut. L'expiration du cache infos n'est testée que lorsqu'un
  rafraîchissement est déclenché par le cache statut ; tant que le statut est frais, la
  réponse en cache continue d'être servie. Un changement amont de nom ou de capacité peut
  rester invisible jusqu'à 24 h ; un redémarrage vide le cache et force un nouveau fetch.
  La fraîcheur infos est évaluée sur `lastUpdatedOther` amont, pas sur l'heure de récupération
  locale.
- **Échecs et préservation des caches** : si le fetch `station_information` échoue, les caches
  infos et statut restent inchangés. Si le fetch infos réussit mais que le fetch
  `station_status` ou la fusion `StationVelib` échoue ensuite, le nouveau cache infos est
  conservé (les infos sont valides) tandis que le cache statut, `last_update` et `fetched_at`
  restent inchangés.
- **Verrou** : `asyncio.Lock` pour éviter que des requêtes concurrentes déclenchent plusieurs
  rafraîchissements simultanés (par processus ; chaque worker a son propre cache et son verrou).
- **`stale` station** : `now - last_reported > 3600 s` (constante `STATION_STALE`). Une station
  périmée reste servie, signalée par `stale: true`, et le code HTTP reste `200`/`202`.
- **`stale` racine** : reflète l'âge du cache par rapport à l'intervalle de rafraîchissement.
  En pratique, un cache périmé déclenche un rafraîchissement : soit il réussit (`stale: false`),
  soit l'API renvoie `503`. Ce champ vaut donc `false` sur toute réponse `200`/`202` servie.
- **Politique de panne : fail-closed assumée**. Quand le cache statut est expiré et que
  l'upstream échoue, l'API renvoie `503` ; elle **ne sert pas** l'ancien cache avec
  `stale: true`. Le cache en mémoire n'est pas effacé pour autant : il reste inchangé jusqu'au
  prochain rafraîchissement réussi. Choix à rediscuter (fail-open) si la disponibilité prime
  sur la fraîcheur.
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

- Le client HTTP est créé dans `lifespan()` (`app/main.py`) avec
  `httpx.AsyncClient(timeout=settings.timeout)` puis partagé par toutes les requêtes via
  `app.state.http_client`. Les dépendances FastAPI `get_settings()`, `get_http_client()`,
  `get_memory()` et `get_refresh_lock()` exposent les objets de `app.state` ; `get_availability()`
  les reçoit via `Depends`.
- Les tests (`tests/test_availability.py`, `tests/test_config.py`, `tests/test_memory.py`,
  `tests/test_main.py`) remplacent `get_http_client` avec
  `main.app.dependency_overrides[main.get_http_client]` et un client construit sur
  `httpx.MockTransport` (`http_client_override()` dans `tests/fakes.py`). Aucun patch de
  `httpx.AsyncClient`, aucune requête réseau réelle.
- Le `TestClient` est utilisé en gestionnaire de contexte pour exécuter le `lifespan`. Les tests
  de configuration écrivent leurs propres fichiers `.env` temporaires dans `tmp_path` (variantes
  sans `VELIB_STATIONS`, sans `TIMEOUT`, sans `VERSION`) et couvrent aussi le démarrage sans
  fichier `.env` ; aucun fichier `.env.*` n'est requis dans le dépôt (`.env.example` n'est pas
  chargé comme configuration par l'application).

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

| Variable | Rôle | Comportement si absente / vide | Exemple |
|---|---|---|---|
| `VERSION` | Version SemVer renvoyée par `/version` | **Critique** : `RuntimeError` au démarrage | `v0.1.0` |
| `VELIB_STATIONS` | Liste JSON de `station_id` GBFS à surveiller | **Critique** : `RuntimeError` au démarrage si absente ou `[]` | `[82550543, 237624030, 54000610]` |
| `TIMEOUT` | Timeout HTTP upstream en secondes | Non critique : fallback `3` s + log warning | `3` |

Les variables sont chargées par `pydantic-settings` depuis `app/.env` (non versionné) et depuis
l'environnement du processus ; les variables d'environnement ont priorité sur `.env`. En
Docker, `.env` est exclu de l'image (`.dockerignore`) et les valeurs sont passées à l'exécution
avec `-e` ou `--env-file`. Voir `app/.env.example` pour le modèle local.

Si `VERSION` ou `VELIB_STATIONS` manque, le `lifespan` lève une `RuntimeError` avant d'accepter
du trafic : l'application ne démarre pas. `TIMEOUT` utilise la sentinelle `-1` pour « absent »
puis bascule sur `3` s avec un log d'avertissement. Une valeur mal formée (JSON de
`VELIB_STATIONS` invalide, entier invalide pour `TIMEOUT`) fait échouer le démarrage via la
validation `pydantic-settings`.

---

## Limites connues (v0.1.0)

- La liste `VELIB_STATIONS` est lue au démarrage : pas de rechargement à chaud sans redémarrage.
- Cache des infos (nom/capacité) conservé jusqu'à 24 h : une modification amont peut rester
  invisible jusqu'à expiration ; cache perdu au redémarrage.
- Pas de `/metrics`, pas de `/readyz`, pas de logs applicatifs, pas de retry.
- Cache local au processus, perdu au redémarrage et non partagé entre workers.
- 1 à 2 appels amont séquentiels par rafraîchissement ; client HTTP partagé par processus,
  sans pool entre workers.
- Pas de gestion CORS ni d'en-têtes `Cache-Control`.
- Pas de champs docks libres (`num_docks_available`) ni de coordonnées dans la réponse.
- Pas de versionnage d'URL ; compatibilité à gérer le jour où le contrat évolue.

## Voir aussi

- [`docs/SOURCES.md`](SOURCES.md) — source de données et risques.
- [`docs/ROADMAP.md`](ROADMAP.md) — itération 1.2 (contrat `/availability`) et suites.
- [`docs/GLOSSARY.md`](GLOSSARY.md) — termes (stale, upstream, 503, 202, fail-open/closed…).
- Tests : [`tests/test_availability.py`](../tests/test_availability.py),
  [`tests/test_config.py`](../tests/test_config.py).
