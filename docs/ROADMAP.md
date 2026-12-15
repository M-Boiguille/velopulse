# VeloPulse — Roadmap spirale v0

> Statut : dépôt VeloPulse initialisé le 2026-12-15 ; historique neuf.
> **VeloPulse = projet spine**, **OpsPulse = capstone** après la v0.
> Ce document remplace l'ancienne roadmap linéaire.
> Date : 2026-12-15.

## 0. Décisions de cadrage

| Sujet | Décision | Statut |
|---|---|---|
| Projet spine | VeloPulse | Validé |
| Capstone | OpsPulse après la v0 | Proposé, non bloquant |
| Source v0 | Vélib' Paris via API Opendatasoft v2.1 (Huwise, ex-Opendatasoft) | Validé |
| Stations | `16030`, `9032`, `16025` | Proposé, à re-vérifier |
| Endpoints v0 | `/version`, `/healthz`, `/availability`, `/metrics`, `/readyz` | Proposé |
| Stack | Python 3.12, FastAPI, pytest, httpx, ruff, Docker, GitHub Actions, Kind, Terraform, AKS, Prometheus/Grafana, Argo CD | Proposé |
| Dépôt | `M-Boiguille/velopulse`, standalone, historique neuf | Validé |
| Création | Nouveau dépôt standalone ; ancien dépôt supprimé après vérification | Validé |
| Ancien dépôt | Supprimé ; aucun lien de fork | Validé |
| Lint | `ruff` | Validé (standard des nouveaux projets Python pros) |
| K8s | Kind **et** AKS | Validé |
| IaC | Terraform | Proposé |
| GitOps | Argo CD | Proposé |
| Rythme | 40 h/semaine, 2 domaines centraux/semaine, 1 h/jour employabilité | Proposé |
| Cible | Socle employable après passe 2 ; v0 en 8–10 semaines | Proposé, à recalibrer après les premières itérations |
| Nom du repo | `velopulse` | Validé |

### Non-objectifs de la v0

- Pas de multi-source (RTE, carburants, météo, RATP) dans VeloPulse.
- Pas de frontend, pas de microservices, pas de base de données.
- Pas de cache distribué (Valkey/MinIO), pas de Loki, pas de SonarQube/Semgrep/Terrascan/Venom.
- Pas de Helm avant la passe 3 ; Kustomize suffit d'abord.
- Pas d'AKS permanent : cluster arrêté ou détruit hors lab.
- Pas de certification avant la fin de la v0.
- Pas d'OpsPulse en parallèle de VeloPulse.

Règle : chaque outil doit résoudre un problème observé dans le projet. Sinon, il est reporté.

## 1. Calibration continue

Pas de diagnostic initial complet. La calibration se fait **pendant les itérations**.

- Chaque itération produit une preuve ; le mentor observe ce qui est maîtrisé, nouveau ou à revoir.
- Si l'apprenant démontre la maîtrise, on **compresse** l'itération : moins d'explication, plus de challenge.
- On ne saute pas la DoD ni la preuve : « je sais » doit être démontré par le livrable.
- Si une lacune apparaît, on ajoute un cours ciblé ou un exercice, sans bloquer le reste.
- Fiche de suivi : `docs/templates/calibration.md` (copie de travail dans `.notes/`).
- Après chaque itération : acquis / nouveau / à revoir / prochaine action.

## 2. Vue d'ensemble

| Passe | Durée cible | Question | Résultat attendu |
|---|---|---|---|
| 0 — Cadrage | 0,5–1 j | Quel périmètre ? | Charter + calibration ouverte + branche + issues |
| 1 — Walking skeleton | 2–3 sem | Puis-je livrer une tranche de bout en bout ? | API réelle, tests, Docker, CI, Kind |
| 2 — Durcissement | 3–4 sem | Puis-je l'exploiter de façon fiable et sécurisée ? | Config, métriques, sécurité, IaC, CD |
| 3 — Prod/incidents/tradeoffs | 2–3 sem | Puis-je diagnostiquer, opérer et défendre mes choix ? | SLO, incident, GitOps, ADRs, portfolio |
| Après v0 | — | Quelle suite ? | OpsPulse capstone ou spécialisation |

## 3. Passe 0 — Cadrage (0,5–1 j)

- **But** : cadrer, borner, préparer le dépôt et le board.
- **Livrable** : charter 1 page, calibration ouverte, 3 stations vérifiées, branche `spiral/v0`, issues des itérations.
- **DoD** :
  - [ ] Fiche de calibration ouverte (pas de test initial complet).
  - [ ] Charter : objectifs, non-objectifs, contraintes, source, stations.
  - [ ] 3 stations testées en live (code HTTP + données fraîches).
  - [ ] Branche `spiral/v0` créée ; aucun lien avec l'ancien dépôt.
  - [ ] Issues créées pour les itérations 1.1 à 3.5.
  - [ ] Aucun code applicatif.
- **Preuve** : fichiers + liens branche/issues.
- **KodeKloud** : aucun cours par défaut ; cours ciblé si une lacune apparaît.
- **Tradeoff à documenter** : VeloPulse vs OpsPulse ; Opendatasoft vs GBFS.

## 4. Passe 1 — Walking skeleton (2–3 semaines)

**Objectif** : un tiers peut cloner, lancer, tester, conteneuriser et déployer sur Kind en suivant le README.

**DoD de passe** :
- [ ] `/version` et `/availability` fonctionnent avec la vraie source.
- [ ] Tests verts sans réseau.
- [ ] Image Docker non-root qui sert l'API.
- [ ] CI verte sur PR.
- [ ] Déploiement Kind reproductible.
- [ ] Aucun secret dans le repo.
- [ ] Une note de tradeoff par itération.

### 1.1 — Socle API + Git (2–3 j)

- **But** : squelette FastAPI avec `/version`, `/healthz`, tests et lint.
- **Nouveaux** : FastAPI, pytest, httpx TestClient, ruff, Makefile.
- **KodeKloud ciblé** :
  - Python API Development with FastAPI — `FastAPI Basics`, `Testing`.
  - GIT for Beginners — `Git Branches`, `Initialize Remote Repositories` (si lacune identifiée).
  - DevOps Pre-Requisite — `Applications Basics` (si lacune identifiée).
- **Livrable** : app, `/version`, `/healthz`, 2+ tests, README build/run/test.
- **DoD** :
  - [ ] `/version` renvoie une version SemVer (`v0.1.0`).
  - [ ] `/healthz` renvoie 200.
  - [ ] `ruff check .` et `pytest` passent.
  - [ ] README testé par une commande copiée-collée.
  - [ ] PR reviewée.
- **Preuve** : sorties locales + curl.
- **Tradeoff** : ruff vs pylint ; structure du projet ; async vs sync.

### 1.2 — Donnée réelle + contrat (3–4 j)

- **But** : `/availability` interroge Vélib' Paris pour 3 stations.
- **Nouveaux** : client HTTP, Pydantic, injection de dépendance, `httpx.MockTransport`.
- **KodeKloud ciblé** :
  - DevOps Pre-Requisite — `Networking Basics`, `Web Server`.
  - Python API Development with FastAPI — `FastAPI Basics`, `Testing`.
- **Livrable** : endpoint, modèles, client source, fixtures, tests.
- **DoD** :
  - [ ] 3 stations demandées ; station absente signalée explicitement.
  - [ ] Champs documentés.
  - [ ] Timeout explicite (3 s) ; 5xx/timeout upstream → 503 JSON.
  - [ ] Donnée > 1 h signalée (`stale: true`) ou rejetée ; choix documenté.
  - [ ] Tests sans réseau réel.
  - [ ] Appel live vérifié manuellement.
  - [ ] PR reviewée.
- **Preuve** : curl réel, tests, fixture JSON.
- **Tradeoff** : Opendatasoft vs GBFS ; mock vs test live ; fail-open vs fail-closed.

### 1.3 — Conteneur (2–3 j)

- **But** : image Docker reproductible et non-root.
- **Nouveaux** : Docker, `.dockerignore`, healthcheck, env vars.
- **KodeKloud ciblé** : Docker Training Course for the Absolute Beginner — `Docker Commands`, `Docker Images`, `Docker Run Commands`, `Docker Registry`.
- **Livrable** : Dockerfile, `.dockerignore`, README build/run.
- **DoD** :
  - [ ] `docker build` et `docker run` fonctionnent.
  - [ ] Utilisateur non-root.
  - [ ] `VELIB_STATIONS` configurable par env.
  - [ ] Healthcheck défini.
  - [ ] Aucun secret dans l'image.
  - [ ] Taille d'image justifiée.
  - [ ] PR reviewée.
- **Preuve** : `docker inspect`, `docker history`, curl.
- **Tradeoff** : single-stage vs multi-stage ; slim vs alpine.

### 1.4 — CI (2–3 j)

- **But** : pipeline GitHub Actions sur chaque PR.
- **Nouveaux** : GitHub Actions.
- **KodeKloud ciblé** : GitHub Actions — `GitHub Actions - Core Concepts`, `Continuous Integration with GitHub Actions`, `Security Guide`.
- **Livrable** : workflow CI, check obligatoire dans la protection de branche.
- **DoD** :
  - [ ] Lint, tests, build Docker et smoke `/version` en CI.
  - [ ] Cache des dépendances.
  - [ ] Échec explicite si une étape échoue.
  - [ ] Aucun secret en clair.
  - [ ] CI verte sur la PR.
- **Preuve** : URL du run CI.
- **Tradeoff** : un job vs jobs séparés ; build sur PR vs merge.

### 1.5 — Kind (3–4 j)

- **But** : déployer l'image sur un cluster Kubernetes local.
- **Nouveaux** : Kind, kubectl, manifests Kubernetes.
- **KodeKloud ciblé** : Kubernetes for the Absolute Beginners — `Kubernetes Overview`, `Kubernetes Concepts`, `YAML Introduction`, `Pods`, `ReplicaSets`, `Deployments`, `Services`, `Networking in Kubernetes`.
- **Livrable** : manifests, script/Makefile de déploiement.
- **DoD** :
  - [ ] `kind create cluster` puis apply reproductible.
  - [ ] Pod Ready, Service joignable.
  - [ ] `/availability` accessible via port-forward ou Ingress.
  - [ ] Logs et `kubectl describe` utilisés.
  - [ ] Suppression/recréation du cluster documentée.
  - [ ] PR reviewée.
- **Preuve** : `kubectl get pods,svc`, curl, logs.
- **Tradeoff** : Kind vs Compose ; YAML brut vs Helm/Kustomize ; port-forward vs Ingress.

### Tradeoffs de la passe 1

- Source : Opendatasoft vs GBFS.
- Qualité : ruff vs pylint ; tests mockés vs live.
- Conteneur : single-stage vs multi-stage.
- Orchestration : Kind vs Docker Compose ; YAML brut vs Kustomize.

### Questions à savoir expliquer après la passe 1

- Pourquoi cette source et ces 3 stations ?
- Pourquoi l'image tourne-t-elle en non-root ?
- Pourquoi les tests ne touchent-ils pas le réseau ?
- Pourquoi Kind avant AKS ?
- Que se passe-t-il si l'API Vélib' tombe ?

## 5. Passe 2 — Durcissement (3–4 semaines)

**Objectif** : un pipeline déploie une image versionnée sur un cluster, avec config, métriques, readiness, scans et IaC ; un runbook permet le rollback.

**DoD de passe** :
- [ ] Déploiement en une commande depuis la CI.
- [ ] `/metrics`, `/readyz`, logs structurés.
- [ ] Config validée au démarrage.
- [ ] Image scannée + SBOM.
- [ ] IaC reproductible.
- [ ] Runbook deploy/rollback.
- [ ] SLO brouillon.
- [ ] Aucun secret dans Git.

### 2.1 — Config, erreurs, readiness (3 j)

- **But** : comportement prévisible en cas de mauvaise config ou panne upstream.
- **Nouveaux** : pydantic-settings, gestion d'erreurs, retry/timeout, `/readyz`.
- **KodeKloud ciblé** : Python API Development with FastAPI — `Advanced FastAPI` ; DevOps Pre-Requisite — `Applications Basics`.
- **Livrable** : settings, error handlers, `/readyz`, tests de panne.
- **DoD** :
  - [ ] Config invalide → échec au démarrage avec message clair.
  - [ ] 503 JSON propre pour upstream indisponible.
  - [ ] `/readyz` basé sur la fraîcheur des données (seuil documenté).
  - [ ] Tests des cas timeout/5xx/config invalide.
  - [ ] PR reviewée.
- **Preuve** : tests + curl.
- **Tradeoff** : liveness vs readiness ; fail-open vs fail-closed ; nombre de retries.

### 2.2 — Observabilité (4–5 j)

- **But** : voir ce qui se passe sans lire le code.
- **Nouveaux** : prometheus-client, Grafana, logs JSON.
- **KodeKloud ciblé** : Grafana & Prometheus for Metrics-Driven Observability — `Metric Observability Foundations`, `Prometheus and Grafana Introduction`, `Metric Instrumentation`, `Visualizing Metrics in Grafana`, `Alert Management`.
- **Livrable** : `/metrics`, métriques custom, dashboard, 1 alerte.
- **DoD** :
  - [ ] 4 signaux d'or : trafic, latence, erreurs, saturation.
  - [ ] Métriques : âge de la donnée, erreurs upstream, durée des appels.
  - [ ] Dashboard Grafana versionné.
  - [ ] Alerte testée.
  - [ ] Logs sans données personnelles.
  - [ ] PR reviewée.
- **Preuve** : sortie `/metrics`, dashboard, test d'alerte.
- **Tradeoff** : logs vs métriques vs traces ; pull vs push ; local vs hébergé.

### 2.3 — Sécurité baseline (3–4 j)

- **But** : réduire les risques évidents sans bloquer le projet.
- **Nouveaux** : Trivy, Dependabot, OpenSSF Scorecard, SBOM.
- **KodeKloud ciblé** : Certified Kubernetes Security Specialist — `Supply Chain Security`, `Minimize Microservice Vulnerabilities`, `Monitoring, Logging and Runtime Security` (concepts seulement) ; GitHub Actions — `Security Guide`.
- **Livrable** : workflow sécurité, image non-root/read-only, mises à jour de dépendances, SBOM.
- **DoD** :
  - [ ] Aucun critical/high non corrigé sans justification écrite.
  - [ ] SBOM généré et archivé.
  - [ ] Scorecard configuré, alertes traitées ou acceptées.
  - [ ] Aucun secret dans Git.
  - [ ] PR reviewée.
- **Preuve** : rapports de scan, CI, lien Scorecard.
- **Tradeoff** : gate bloquant vs avertissement ; délai de remédiation ; signing maintenant ou plus tard.

### 2.4 — Terraform + fondations Azure (5–7 j)

- **But** : provisionner l'infrastructure de base de façon reproductible.
- **Nouveaux** : Terraform, Azure CLI, ACR, AKS.
- **KodeKloud ciblé** : Terraform Basics Training Course — `Introduction to Infrastructure as Code`, `Getting Started with Terraform`, `Terraform Basics`, `Terraform State`, `Terraform Modules` ; Azure Kubernetes Service — `Just Enough Azure for AKS`, `Building and containerizing sample application`, `Working with AKS`, `Networking in AKS`.
- **Livrable** : Terraform pour resource group + ACR + AKS ; stratégie de state ; alerte budget.
- **DoD** :
  - [ ] `terraform fmt`, `validate`, `plan`, `apply`, `destroy` fonctionnent.
  - [ ] RG + ACR + AKS créés par Terraform.
  - [ ] State documenté (local ou remote, choix justifié).
  - [ ] Alerte budget configurée.
  - [ ] Aucun secret dans le code.
  - [ ] Coût estimé et garde-fou écrit (`az aks stop`, `terraform destroy`).
  - [ ] PR reviewée.
- **Preuve** : plan/apply, ressources Azure, estimation de coût.
- **Tradeoff** : Terraform vs Bicep ; state local vs remote ; ACR vs GHCR ; AKS vs Kind si le coût bloque (fallback documenté).

### 2.5 — CD vers le cluster (3–4 j)

- **But** : livrer automatiquement une image versionnée.
- **Nouveaux** : GitHub Actions CD, auth Azure (OIDC si possible), déploiement AKS.
- **KodeKloud ciblé** : GitHub Actions — `Continuous Deployment with GitHub Actions`, `Security Guide` ; Azure Kubernetes Service — `CI/CD Workflow for AKS`.
- **Livrable** : workflow CD, image taguée SHA, déploiement AKS (fallback Kind), smoke test, rollback.
- **DoD** :
  - [ ] Image taguée par commit SHA.
  - [ ] Déploiement automatisé avec approbation manuelle.
  - [ ] Smoke `/version` et `/availability` après déploiement.
  - [ ] Rollback démontré.
  - [ ] PR reviewée.
- **Preuve** : run CI/CD, `kubectl get deployment -o yaml`, rollback.
- **Tradeoff** : push vs pull CD ; AKS vs Kind ; OIDC vs secret stocké.

### 2.6 — Tests d'intégration + garde-fous de coût (3 j)

- **But** : tester le système assemblér, pas seulement les fonctions.
- **Nouveaux** : aucun ; pytest d'intégration, smoke kubectl.
- **KodeKloud ciblé** : Python API Development with FastAPI — `Testing` ; GitHub Actions — `Reusable Workflows and Reporting`.
- **Livrable** : suite d'intégration, runbook de coût.
- **DoD** :
  - [ ] Tests contre conteneur ou cluster.
  - [ ] Panne upstream testée.
  - [ ] AKS stop/destroy documenté.
  - [ ] Alerte budget vérifiée.
  - [ ] Runbook de coût.
  - [ ] PR reviewée.
- **Preuve** : CI, capture budget, runbook.
- **Tradeoff** : pyramide de tests ; E2E lent/fragile ; coût vs réalisme.

### Tradeoffs de la passe 2

- Kind vs AKS ; Terraform vs Bicep ; GHCR vs ACR.
- Kustomize vs Helm ; Prometheus local vs managé ; logs vs Loki.
- OIDC vs secret ; gate sécurité vs avertissement.

### Questions à savoir expliquer après la passe 2

- Pourquoi ce choix de state Terraform ?
- Comment sais-tu que le service est prêt ?
- Que se passe-t-il si le déploiement échoue ?
- Pourquoi ces métriques et pas d'autres ?
- Combien coûte l'infrastructure et comment l'arrêter ?

## 6. Passe 3 — Production, incidents, tradeoffs (2–3 semaines)

**Objectif** : opérer, diagnostiquer, défendre. C'est la passe qui transforme un projet correct en projet crédible en entretien.

### 3.1 — SLO et alerting (3 j)

- **But** : définir ce que « ça marche » veut dire.
- **Nouveaux** : SRE, règles d'alerte Prometheus.
- **KodeKloud ciblé** : Fundamentals of SRE — `Service Level Objectives and Measurements`, `Observability and Monitoring`, `Incident Management`.
- **Livrable** : doc SLO, error budget, 2 alertes, dashboard.
- **DoD** :
  - [ ] SLI/SLO disponibilité, latence, fraîcheur.
  - [ ] Error budget et politique associée.
  - [ ] Alertes testées.
  - [ ] Dashboard lié aux SLO.
  - [ ] PR reviewée.
- **Preuve** : doc + test d'alerte.
- **Tradeoff** : SLO strict vs laxiste ; fatigue d'alerte.

### 3.2 — Incident game (3–4 j)

- **But** : diagnostiquer sans connaître la cause.
- **Nouveaux** : aucun ; kubectl, logs, métriques, injection de panne.
- **KodeKloud ciblé** : Fundamentals of SRE — `Incident Management` ; Kubernetes Troubleshooting for Application Developers (sections choisies selon le scénario).
- **Livrable** : 3 scénarios, postmortem, runbook.
- **DoD** :
  - [ ] Panne upstream simulée.
  - [ ] Latence injectée.
  - [ ] Mauvaise config déployée.
  - [ ] Diagnostic avec preuves (logs/métriques/events).
  - [ ] Postmortem sans blâme.
  - [ ] Runbook mis à jour.
  - [ ] PR reviewée.
- **Preuve** : timeline, logs, postmortem.
- **Tradeoff** : rollback vs fix-forward ; blast radius.

### 3.3 — GitOps + multi-env (4–5 j)

- **But** : rendre le déploiement déclaratif et réversible.
- **Nouveaux** : Argo CD, Kustomize.
- **KodeKloud ciblé** : GitOps with ArgoCD — `GitOps Introduction`, `ArgoCD Basics`, `ArgoCD Intermediate` ; Kustomize — `Kustomize Overview`, `Kustomize Basics`, `Secret/Config Generator`.
- **Livrable** : Argo CD, overlays dev/staging/prod, promotion par PR.
- **DoD** :
  - [ ] Argo CD synchronise 3 environnements (3 namespaces ou 3 clusters, choix documenté).
  - [ ] Drift détecté et réconcilié.
  - [ ] Secrets hors Git.
  - [ ] Promotion via PR.
  - [ ] PR reviewée.
- **Preuve** : UI/screenshot Argo, `kubectl diff`.
- **Tradeoff** : Argo CD vs Flux ; Kustomize vs Helm ; pull vs push.

### 3.4 — Architecture et tradeoffs (3–4 j)

- **But** : défendre des choix, pas seulement les exécuter.
- **Nouveaux** : aucun ; ADRs, modèle de coût.
- **KodeKloud ciblé** : DevOps Interview Questions and Answers: Scenario-Based Prep — `System Design`, `Advanced Concepts` ; DevOps Interview Preparation — `DevOps Miscellaneous`.
- **Livrable** : 3 ADRs, diagramme, estimation de coût, plan de migration/rollback.
- **DoD** :
  - [ ] 3 décisions comparées (2 options minimum chacune).
  - [ ] Contraintes et conséquences écrites.
  - [ ] Coût estimé.
  - [ ] Diagramme d'architecture.
  - [ ] PR reviewée.
- **Preuve** : fichiers ADR + diagramme.
- **Tradeoff** : monolithe vs services ; managé vs self-hosted ; coût vs fiabilité.

### 3.5 — Portfolio et entretien (3–4 j)

- **But** : rendre le travail lisible et défendable.
- **Nouveaux** : aucun.
- **KodeKloud ciblé** : DevOps Interview Preparation — `Linux`, `Git`, `Docker`, `Kubernetes`, `Jenkins and CI/CD`, `Monitoring and Alerting` ; DevOps Interview Questions and Answers: Scenario-Based Prep — `CI/CD & DevOps`, `Security`, `System Design`.
- **Livrable** : README portfolio, script de démo, bullets CV, 10 Q&A, mock interview.
- **DoD** :
  - [ ] Démo < 5 min.
  - [ ] Diagramme + preuves liées.
  - [ ] 10 questions/réponses.
  - [ ] Mock interview avec feedback.
  - [ ] PR reviewée.
- **Preuve** : enregistrement/notes.
- **Tradeoff** : quoi montrer vs omettre ; honnêteté sur le périmètre.

### Tradeoffs de la passe 3

- Argo CD vs Flux ; Kustomize vs Helm.
- SLO strict vs laxiste ; rollback vs fix-forward.
- Monolithe vs services ; managé vs self-hosted.

## 7. Couverture des 13 domaines

N1 = exposé, capable de faire avec doc. N2 = autonome sur le chemin nominal. N3+ = diagnostic/incidents, après la v0.

| Domaine | Première exposition | Niveau visé v0 | Preuve principale |
|---|---|---|---|
| linux | 1.3, 1.5, 3.2 | N1 | Conteneur non-root, logs, processus, signaux |
| network | 1.2, 1.5, 2.2 | N1/N2 | HTTP, DNS, service, port-forward/Ingress |
| git | 0, 1.1, toutes les PR | N2 | Branches, PR, conflit, commits conventionnels |
| automation | 1.4, 2.5, 3.3 | N2 | Makefile, CI/CD, promotion GitOps |
| data | 1.2, 2.1 | N1 | JSON, validation, fraîcheur ; SQL/DB en profondeur = OpsPulse |
| containers | 1.3, 2.3 | N2 | Dockerfile, image non-root, scan |
| cicd | 1.4, 2.5 | N2 | Pipeline CI/CD, smoke, rollback |
| azure | 2.4, 2.5 | N1 | RG, ACR, AKS, budget |
| iac | 2.4 | N2 | Terraform state/modules, destroy |
| kubernetes | 1.5, 2.2, 3.3 | N2 | Deployment, probes, Kustomize, Argo |
| gitops | 3.3 | N1 | Argo CD, drift, promotion |
| sre | 2.2, 3.1, 3.2 | N2 | Métriques, SLO, incident, postmortem |
| security | 2.3, 3.3, 3.4 | N1/N2 | Scan, SBOM, secrets, least privilege |

Transverses évaluées via le projet : communication, revue de PR, docs, coûts, usage de l'IA, employabilité.

## 8. Règles KodeKloud

- Utiliser les **sections listées**, pas le cours entier.
- Pas de saut par défaut : si la maîtrise est démontrée, on compresse la section et on fait l'itération.
- La pratique et la preuve restent obligatoires, même si le cours est sauté.
- Règle : 1 h de cours → 1 h de pratique dans VeloPulse.
- Les notes servent de référence ; les labs servent à pratiquer.
- Si une section n'existe pas ou a changé : docs officielles, pas d'invention.
- Mettre à jour `docs/templates/calibration.md` après chaque itération.

## 9. Preuves et rituels

- **Une itération = une PR** vers `main` (ou une branche d'intégration), avec :
  - objectif ;
  - décisions ;
  - preuves ;
  - tradeoff ;
  - questions pour le mentor.
- **CI verte obligatoire** avant review.
- **Preuves** dans `docs/evidence/passe-N/iteration-M/` : sorties curl, runs CI, captures, `kubectl get`.
- **ADR** dans `docs/adr/NNN-titre.md`.
- **Vendredi** : démo 10 min, rétro, mise à jour de la calibration.
- **Review mentor** : `[BLOCKER]`, `[IMPORTANT]`, `[NIT]`, `[QUESTION]`, `[PRAISE]`.

## 10. Risques et garde-fous

| Risque | Garde-fou |
|---|---|
| API Vélib' instable/rate limit | Timeout, retry limité, mock, cache mémoire si justifié |
| Données stale | Champ `stale`, `/readyz`, alerte |
| Coût Azure | Budget alert, `az aks stop`, `terraform destroy`, fallback Kind |
| Surcharge d'outils | 1–2 nouveaux max par itération, liste de report |
| Scope creep | Non-objectifs écrits, une seule source |
| Itération qui déborde | Timebox 5 j, split, ou réduction de scope |
| Motivation | Incréments visibles, 1 h/jour employabilité, démo hebdo |

## 11. Après la v0

Deux suites possibles, pas en parallèle :

1. **OpsPulse capstone** : reprendre le pipeline et les pratiques sur l'app perso Linux/Python/SQLite. Ajoute données, auth, ingestion, multi-utilisateur ; viser N3–N5.
2. **Spécialisation** : CKA, Terraform Associate, SRE, ou sécurité selon les offres visées à Lyon.

Ne pas commencer OpsPulse avant la passe 2 : sinon on retombe dans deux projets à moitié finis.

## 12. Décisions validées et restantes

Validé le 2026-12-15 :

- [x] Nouveau dépôt standalone `M-Boiguille/velopulse`, historique neuf.
- [x] Source Opendatasoft v2.1 (Huwise, ex-Opendatasoft).
- [x] Lint `ruff`.
- [x] Kind **et** AKS.
- [x] Nom `velopulse`.
- [x] Ancien dépôt supprimé après vérification.

Restant à confirmer :

- [ ] VeloPulse spine + OpsPulse capstone (proposé, non bloquant).
- [ ] Stations `16030`, `9032`, `16025` (à re-vérifier).
- [ ] Terraform (proposé).
- [ ] Argo CD (proposé).
- [ ] Cible 8–10 semaines (à recalibrer après les premières itérations).
