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
