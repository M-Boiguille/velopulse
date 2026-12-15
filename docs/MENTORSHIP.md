# Fonctionnement du mentorat

## Modèle

Le mentor est **l'agent IA**, opérant une **GitHub App mentor** installée sur le repo.
L'identité est **bot/IA explicite et divulguée** — pas un humain. Voir `docs/GITHUB_APP.md`.

- La clé privée de l'App est stockée **hors repo**, dans `~/.config/velopulse/mentor-app.pem`.
- Le token d'installation est généré par `scripts/github-app-token.sh`.
- L'apprenant travaille sur son compte personnel ; le mentor review et approuve.
- Fallback : reviews en chat + commentaires `[Mentor-AI]` si l'App est indisponible.

## Cycle d'une itération

1. **Cadrage** — objectif, plan en 3–5 étapes, questions.
2. **Implémentation** — code sur `spiral/<passe>.<iteration>-<slug>`, Conventional Commits.
3. **Auto-vérif** — commandes de la DoD + preuves.
4. **PR** — vers `main` avec le template rempli.
5. **Review** — `[BLOCKER]/[IMPORTANT]/[NIT]/[QUESTION]/[PRAISE]`.
6. **Correction** — blockers/importants traités, questions répondues.
7. **Clôture** — APPROVED, label, merge, mise à jour de `docs/ROADMAP.md` et `MENTOR_LOG.md`.

## Branches & PR

```
main
 ├── spiral/v0            (base)
 ├── spiral/1.1-socle-api
 ├── spiral/1.2-availability
 ├── spiral/1.3-docker
 ...
```

- Jamais de push direct sur `main`.
- 1 PR par itération, titre : `feat(spiral-p1.1): <résumé>`.
- PR petite et lisible ; commits propres plutôt que PR multiples.

## Labels

| Label | Sens |
|---|---|
| `spiral:p0` … `spiral:p3` | passe concernée |
| `mentor:blocked` | blockers restants, ne pas merger |
| `mentor:nits` | seulement des nits, merge possible après avis |
| `mentor:approved` | review mentor validée |

Labels de passe : `spiral:p0` à `spiral:p3`.

## Template de demande d'aide

```
Passe / itération :
Objectif de la session :
Fait :
Preuves (commandes/logs/CI) :
Bloque sur :
Déjà essayé :
Décisions + justification :
```

## Protocole de review

- `[BLOCKER]` : bug, sécu, exigence non remplie, CI rouge → merge interdit.
- `[IMPORTANT]` : à corriger avant l'itération suivante.
- `[NIT]` : style/forme.
- `[QUESTION]` : vérifier la compréhension.
- `[PRAISE]` : ce qui est bien.

## Protections GitHub (sur `main`)

- Require a pull request before merging.
- Require **1 approving review** (le compte mentor).
- Dismiss stale approvals on new commits.
- Require status checks to pass (activé quand la CI existe, itération 1.4).
- Interdire force-push et bypass.

## Décisions de projet

- **Méthode** : Kanban (flux continu, WIP ≤ 2). Pas de Scrum en solo.
- **Données** : Vélib' Paris via **API Opendatasoft v2.1 (Huwise, ex-Opendatasoft)**.
  Trois stations de travail, sans auth. Voir `docs/SOURCES.md`.
- **Cloud** : **Azure AKS** comme cible, **Kind** pour le local et la CI.
- **Lint** : **ruff** (standard des nouveaux projets Python pros).
- **Nom** : VeloPulse.

## Rythme (temps plein 40 h/semaine)

- Passe 1 : 2–3 semaines ; passe 2 : 3–4 semaines ; passe 3 : 2–3 semaines.
- 2 domaines centraux/semaine ; 1 h/jour employabilité.
- Chaque session : 1 objectif, 1 preuve, 1 prochain pas.
- On ne saute pas une itération sans preuve ; on peut compresser un cours ou une itération si la maîtrise est démontrée. La preuve reste obligatoire.
