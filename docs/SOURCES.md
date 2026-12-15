# Sources de données

## Source v0 — Vélib' Paris

- **Producteur** : Ville de Paris / Vélib' Métropole.
- **Plateforme** : Opendatasoft v2.1, désormais **Huwise** (ex-Opendatasoft).
  Les URLs `opendata.paris.fr` restent valides.
- **Auth** : aucune.
- **Temps réel** : oui ; le champ `duedate` donne l'horodatage de la donnée.
- **Endpoint** :
  `https://opendata.paris.fr/api/explore/v2.1/catalog/datasets/velib-disponibilite-en-temps-reel/records`
- **Filtre 3 stations** :
  `?limit=10&where=stationcode%20in%20(%2216030%22,%229032%22,%2216025%22)`
- **Champs utiles** : `stationcode`, `name`, `capacity`, `numbikesavailable`,
  `numdocksavailable`, `mechanical`, `ebike`, `duedate`, `coordonnees_geo`,
  `nom_arrondissement_communes`.

### Stations de travail

| Code | Nom | Vérifié le |
|---|---|---|
| `16030` | Place de Barcelone - Mirabeau | 2026-12-11 |
| `9032` | Mathurins - Auber | 2026-12-11 |
| `16025` | Jean de la Fontaine - Boulainvilliers | 2026-12-11 |

À re-vérifier au démarrage de la passe 0.

## Pourquoi Opendatasoft/Huwise

- Filtrage côté serveur : on ne télécharge pas 1 500 stations pour en garder 3.
- Champs stables et documentés.
- Même famille d'API que RTE éCO2mix et les prix carburants, pour plus tard.
- Sans clé, donc pas de secret à gérer pour démarrer.

## Fallback

- GBFS Vélib' Métropole (Smovengo) : flux temps réel alternatif, à vérifier avant usage.
- Un fallback ne doit pas changer le contrat de `/availability` : même schéma de réponse.

## Risques

- Rate limit ou indisponibilité upstream.
- Donnée stale : `duedate` ancien.
- Changement de schéma ou de nom de champ.
- Mitigation : timeout, retry limité, mock/fixtures, champ `stale`, `/readyz`.

## Historique

Les vérifications Lyon (Vélo'v, Hubeau, parking) restent dans
`.notes/data-sources-realtime.md` comme historique de recherche. Elles ne font pas
partie du périmètre v0.
