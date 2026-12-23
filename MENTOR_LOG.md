# Journal de mentorat — VeloPulse

## 2026-12-15 — Création du dépôt VeloPulse

- Nouveau dépôt standalone : `M-Boiguille/velopulse`, historique neuf.
- Décisions reprises : Vélib' Paris via API Opendatasoft v2.1 (Huwise), `ruff`,
  Kind + AKS, calibration continue.
- Ancien dépôt supprimé après vérification du nouveau.
- Prochaine étape : passe 0 (charter, calibration ouverte, issues), puis itération 1.1.

## 2026-12-15 — Passe 0 terminée

- Charter mergé (PR #1, review bot `velopulse-mentor` : APPROVED).
- 3 stations re-vérifiées en live : `16030`, `9032` (0 borne), `16025`.
- Board unique conservé : `VeloPulse - DevOps` ; `Sprint 1 - MVP Core` et
  `VeloPulse development` fermés (Projects V2 n'a pas d'archive via API).
- 16 issues créées (#2 → #17, itérations 1.1 → 3.5) et ajoutées au board.
- Décisions itération 1.2 : récupération partielle → 202 + stations manquantes ;
  upstream indisponible → 503 ; `stale` > 1 h ; rafraîchissement ≥ 15 min.
- Prochaine étape : itération 1.1 (#2), branche `spiral/1.1-api-socle`.

## 2026-12-16 — Itération 1.1 terminée

- PR #19 mergée (squash `252890a`), review bot `velopulse-mentor` APPROVED.
- `/version` (lit `VERSION` via `app/.env`) et `/healthz` ; 2 tests, `ruff`, `Makefile`
  build/run/test, README « Démarrage local ».
- Python 3.12 imposé (`.python-version`, venv standard + pip ; `uv` local seulement).
- Prochaine étape : itération 1.2 (#3), branche `spiral/1.2-availability`.

## 2026-12-23 — Itération 1.2 terminée

- PR #20 mergée (squash `62f7d45`, re-review sur `166db0a`), review bot `velopulse-mentor`
  APPROVED ; issue #3 fermée, board Done.
- `/availability` sur flux GBFS Smovengo (`station_information` + `station_status`),
  3 stations réelles : 200 nominal, 202 partiel + `missing`, 503 fail-closed (timeout 3 s,
  5xx/4xx, réseau, JSON invalide, schéma invalide `Invalid schema (<Modèle>)`).
- Pydantic amont/sortie, cache mémoire `max(900 s, ttl)` sur `fetched_at`, `asyncio.Lock`,
  `stale` station = 1 h sur `last_reported`, `last_update`/`ttl` lus sur `station_status`.
- DI FastAPI `Depends(get_http_client)` + `dependency_overrides` + `httpx.MockTransport` ;
  29 tests sans réseau réel, `ruff` clean ; `docs/API.md`, `docs/SOURCES.md` (choix GBFS vs
  Opendatasoft/Huwise), README, GLOSSARY.
- Live : 200 observé plusieurs fois ; upstream parfois > 3 s → `503 Upstream timeout`
  attendu (timeout DoD 3 s) ; retry / fail-open à trancher en 2.1.
- Blocages récurrents : validation Pydantic stricte vs tolérance, sérialisation des modèles
  dans `JSONResponse`, TTL top-level vs par station. Progrès : tests d'abord, itérations
  courtes, bonnes questions de contrat.
- Prochaine étape : itération 1.3 (#4) — conteneur Docker reproductible non-root.
