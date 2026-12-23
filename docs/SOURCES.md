# Sources de données

## Source v0 — Vélib' Métropole, flux GBFS Smovengo (choix 1.2)

- **Producteur** : Ville de Paris / Vélib' Métropole ; flux opéré par Smovengo.
- **Plateforme** : GBFS ouvert, sans authentification.
- **Endpoints** (préfixe `https://velib-metropole-opendata.smovengo.cloud/opendata/Velib_Metropole/`) :
  - `station_information.json` — statique : `station_id`, `name`, `capacity`
    (1 526 stations, ~285 Ko le 2026-12-22).
  - `station_status.json` — temps réel : `station_id`, `num_bikes_available`,
    `last_reported`, `is_renting`, `is_returning` (~466 Ko le 2026-12-22).
- **Métadonnées de fraîcheur** : `lastUpdatedOther` (epoch s) et `ttl` (`3600` en live) à la
  racine ; `last_reported` (epoch s) par station.
- **Filtrage** : côté client uniquement (`WATCHED_STATIONS` dans `app/main.py`) ; les deux flux
  complets sont téléchargés à chaque rafraîchissement (~735 Ko au total).
- **Cache** : mémoire, intervalle `max(900 s, ttl)` → 1 h en live ; `stale` par station si
  `last_reported` a plus de 1 h.

### Mapping des stations (vérifié en live le 2026-12-22)

| `station_id` GBFS | Code Opendatasoft | Nom |
|---:|---|---|
| `82550543` | `16030` | Place de Barcelone - Mirabeau |
| `237624030` | `9032` | Mathurins - Auber |
| `54000610` | `16025` | Jean de la Fontaine - Boulainvilliers |

Le flux GBFS n'expose pas `stationcode` Opendatasoft ; la correspondance est vérifiée par le
nom et les codes historiques des docs.

## Décision 1.2 : GBFS Smovengo plutôt qu'Opendatasoft/Huwise

| Critère | GBFS Smovengo (retenu) | Opendatasoft/Huwise (écarté) |
|---|---|---|
| Filtre serveur | Non : 2 flux complets, ~735 Ko/refresh (285 Ko info + 466 Ko status) | Oui : `where=stationcode in ('16030','9032','16025')` |
| Fraîcheur | `lastUpdatedOther` racine + `last_reported` par station ; `ttl=3600` | `duedate` par enregistrement |
| Champs | `num_bikes_available`, `is_renting`, `is_returning`, `name`, `capacity` | `numbikesavailable`, `numdocksavailable`, `mechanical`, `ebike`, `duedate`, `coordonnees_geo`, `nom_arrondissement_communes` |
| Identifiants | `station_id` numériques (mapping ci-dessus) | `stationcode` (`16030`, `9032`, `16025`) |
| Clé | Aucune | Aucune |

Pourquoi GBFS : temps réel par station avec `last_reported` / `is_renting` / `is_returning` et
`ttl` explicite, standard ouvert, sans clé. Coût accepté : deux flux complets (~735 Ko) par
rafraîchissement au lieu d'une requête filtrée ; le cache (`ttl` 3600 → 1 h) limite le volume.
L'API Opendatasoft/Huwise reste l'alternative de repli.

### Alternative écartée — Opendatasoft v2.1 / Huwise

- **Producteur** : Ville de Paris / Vélib' Métropole.
- **Plateforme** : Opendatasoft v2.1, désormais **Huwise** (ex-Opendatasoft) ; les URLs
  `opendata.paris.fr` restent valides.
- **Endpoint** :
  `https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/velib-disponibilite-en-temps-reel/records`
- **Filtre 3 stations** :
  `?limit=10&where=stationcode%20in%20(%2216030%22,%229032%22,%2216025%22)`
- **Champs utiles** : `stationcode`, `name`, `capacity`, `numbikesavailable`,
  `numdocksavailable`, `mechanical`, `ebike`, `duedate`, `coordonnees_geo`,
  `nom_arrondissement_communes`.
- **Fraîcheur** : `duedate` par enregistrement.

## Fallback

- Opendatasoft/Huwise peut servir de repli ; aucun fallback automatique n'est implémenté en 1.2.
- Un fallback ne doit pas changer le contrat de `/availability` : même schéma de réponse.

## Risques

- **`last_reported` en retard** : une station peut conserver un `last_reported` ancien (> 1 h)
  même si le flux répond → `stale: true` par station ; le `stale` racine ne reflète que l'âge
  du cache local, pas `lastUpdatedOther`.
- **`ttl` amont** : live `ttl=3600` → rafraîchissement au plus tôt toutes les
  `max(900 s, ttl)` (1 h en pratique) ; un `ttl` plus court est plancheré à 900 s, un `ttl`
  plus long allonge le cache.
- **Volume sans filtre serveur** : ~735 Ko par rafraîchissement complet ; sans cache, coût
  réseau et latence importants.
- **Rate limit ou indisponibilité upstream** : timeout 3 s, pas de retry en 1.2 (prévu en 2.1).
- **Changement de schéma ou de nom de champ** : validation Pydantic →
  `503 "Invalid schema (<Modèle>)"`.
- **Mitigation** : timeout, cache, retry limité (2.1), fixtures/mocks, champ `stale`, `/readyz`
  (2.1).

## Historique

Les vérifications Lyon (Vélo'v, Hubeau, parking) restent dans
`.notes/data-sources-realtime.md` comme historique de recherche. Elles ne font pas
partie du périmètre v0.
