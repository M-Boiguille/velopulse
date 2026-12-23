# Glossaire

> Vivant : on ajoute un terme dès qu'il apparaît et qu'il n'est pas évident.
> Définition en une phrase simple, puis le « pourquoi ça compte ».

## Méthode & gestion

- **IT / SI** — Information Technology / Système d'Information : l'ensemble des outils et
  services informatiques d'une organisation. *Toi tu n'y as jamais travaillé : c'est le monde pro à intégrer.*
- **SDLC** — Software Development Life Cycle : les étapes de vie d'un logiciel, de l'idée à la prod
  et à la maintenance. *Le roadmap suit tout le SDLC, pas juste le code.*
- **DevOps** — Culture + pratiques qui rapprochent le développement (Dev) et l'exploitation (Ops)
  pour livrer plus vite et plus sûrement. *Ce n'est pas un outil, c'est une façon de travailler.*
- **Agile** — Approche itérative : livrer par petits incréments, s'adapter au feedback. *Évite les gros plans rigides.*
- **Scrum** — Framework Agile en **sprints** (cycles fixes ~2 semaines) avec rôles (PO, Scrum Master, équipe)
  et cérémonies (daily, review, rétro). *Pensé pour une équipe ; lourd en solo.*
- **Kanban** — Méthode Agile en **flux continu** : un board avec colonnes (Todo/Doing/Done) et une
  limite de travaux en cours (WIP). *Idéal solo : pas de sprint à gérer.*
- **WIP** — Work In Progress : nombre de tâches en cours. On le **limite** pour finir avant de commencer. *Réduit le chaos.*
- **Sprint** — Cycle de travail à durée fixe (Scrum). *En Kanban, il n'y en a pas.*
- **Backlog** — Liste priorisée du travail à faire.
- **Passe (spirale)** — Grande boucle d'apprentissage qui revisite le projet à un niveau de profondeur supérieur. *Ici : 3 passes (prototype, durcissement, prod/incidents).*
- **Itération** — Plus petite unité livrable d'une passe, avec une DoD et une preuve. *Une itération = une branche = une PR.*
- **Epic** — Gros objectif regroupant plusieurs tâches/issues. *Ici : une passe peut être un epic.*
- **Issue** — Ticket décrivant une tâche/un bug. *Sur GitHub, c'est ton unité de travail.*
- **Charter** — Document court de cadrage d'un projet : objectif, hors-scope, contraintes, succès.
  *Il évite de partir dans tous les sens.*
- **Scope creep** — Dérive du périmètre : le projet grossit sans fin. *On dit NON aux ajouts hors-scope.*
- **MVP** — Minimum Viable Product : la plus petite version qui apporte de la valeur. *On livre d'abord petit, puis on améliore.*
- **Make it work, make it right, make it fast** — D'abord ça marche, puis c'est propre, puis c'est rapide. *Ordre à respecter.*

## Git & GitHub

- **Repo** — Dépôt : l'ensemble du code + son historique.
- **Fork** — Copie d'un repo sur ton compte, pour travailler indépendamment. *VeloPulse est un dépôt standalone, pas un fork.*
- **Branch** — Ligne de travail parallèle. *Une itération = une branche `spiral/pN.iM`.*
- **Commit** — Enregistrement d'un ensemble de changements avec un message.
- **PR (Pull Request)** — Demande de fusion d'une branche vers `main`, avec discussion/review. *On ne pousse pas sur `main`.*
- **Merge** — Fusion d'une branche dans une autre.
- **Conventional Commits** — Convention de messages de commit (`feat:`, `fix:`, `chore:`…). *Rend l'historique lisible.*
- **PAT** — Personal Access Token : mot de passe à usage programmatique pour l'API GitHub. *À garder secret.*
- **GitHub App** — Identité « bot » installée sur le repo, avec permissions précises. *Sert de compte mentor fiable.*

## Livraison

- **CI (Continuous Integration)** — À chaque push : build + tests + lint automatiques. *Détecte tôt les régressions.*
- **CD** — Continuous Delivery (livraison prête à déployer) ou Continuous Deployment (déploiement auto). *Attention : ce n'est pas la même chose.*
- **Pipeline** — Suite d'étapes automatisées (lint → test → build → deploy).
- **Quality gate** — Seuil bloquant (ex. tests verts, zéro erreur de lint). *Empêche de merger du code cassé.*
- **Lint** — Analyse statique du style/erreurs (ex. ruff pour Python).
- **Test unitaire** — Teste une petite unité (fonction) isolément.
- **Test d'intégration** — Teste plusieurs composants ensemble (ex. API + cache).
- **Test E2E (end-to-end)** — Teste le système complet comme un utilisateur. *Ex. Venom.*
- **Fixture / Mock** — Données simulées pour tester sans dépendre du réseau. *Utile car l'API externe peut être lente, limitée (rate limit) ou indisponible.*
- **SemVer** — Versionnage `MAJOR.MINOR.PATCH` (ex. `v0.0.1`). *Communication claire des changements.*

## Données & API

- **Open data** — Données publiques publiées pour être librement réutilisées (ex. Vélo'v). *Source du projet.*
- **API** — Interface programmatique qui permet à un programme d'interroger un service.
- **API REST** — API HTTP organisée en URLs et méthodes (`GET`, `POST`…).
- **Endpoint** — Une URL précise d'une API (ex. `/version`, `/availability`).
- **JSON** — Format texte clé/valeur pour échanger des données entre programmes.
- **Rate limit (quota)** — Nombre maximal d'appels autorisés sur une période. *À respecter : cache + backoff.*
- **Fraîcheur (data freshness)** — Ancienneté de la donnée (ici `last_reported` / `last_updated`). *Trop vieille = service non fiable.*
- **GBFS** — General Bikeshare Feed Specification : standard ouvert pour publier la disponibilité des vélos en libre-service. *Format de Vélo'v.*
- **WFS** — Web Feature Service : API standard pour interroger des données géographiques (ex. GeoServer). *Sert à récupérer `commune` / `code_insee`.*

## Conteneurs & infra

- **Image** — Modèle figé d'un conteneur. **Conteneur** — instance en cours d'exécution de l'image.
- **Dockerfile** — Recette pour construire une image.
- **Healthcheck** — Instruction Docker qui exécute périodiquement une sonde dans le conteneur
  (ici `GET /healthz`) pour indiquer son état `healthy`/`unhealthy`. *Docker peut ainsi signaler
  un processus bloqué ; cela ne remplace pas les probes Kubernetes.*
- **Non-root** — Fait d'exécuter le processus dans le conteneur avec un utilisateur non
  privilégié (ici `appuser`) au lieu de `root`. *Réduit l'impact en cas de compromission
  (principe du moindre privilège).*
- **Multi-stage** — Build Docker en plusieurs étapes `FROM` : on compile/installe dans une
  étape puis on copie seulement les artefacts dans une image finale plus légère. *Utile avec
  des dépendances à compiler ; ici une seule étape suffit.*
- **Single-stage (image slim)** — Build Docker en une seule étape `FROM python:3.12-slim`.
  *Suffisant pour une application Python pure sans compilation ; l'image fait ~146 MB, un
  multi-stage ou alpine apporterait peu pour plus de complexité.*
- **Registry** — Stockage d'images (ex. GHCR). *On y publie les images versionnées.*
- **Orchestration** — Piloter des conteneurs à l'échelle (ex. Kubernetes).
- **Kubernetes (K8s)** — Orchestrateur de conteneurs. **Pod** — plus petite unité (1+ conteneurs). **Deployment** — gère les pods. **Service** — accès réseau stable.
- **Ingress** — Point d'entrée HTTP vers des services K8s.
- **Helm** — Gestionnaire de « charts » (paquets K8s paramétrables). **Kustomize** — personnalisation de manifestes sans template.
- **IaC** — Infrastructure as Code : décrire l'infra dans des fichiers versionnés (ex. Terraform). *Reproductible et versionné.*
- **Terraform state** — Fichier qui mémorise l'infra réelle vs décrite. *À ne jamais éditer à la main.*
- **Probe (readiness/liveness)** — Vérification que l'app est prête à recevoir du trafic / est vivante. *K8s route selon `readinessProbe`.*
- **12-factor** — 12 bonnes pratiques d'apps cloud (config par env vars, stateless, logs…). *Guide de conception.*

## Observabilité & données

- **Observabilité** — Capacité à comprendre l'état interne d'un système via ses sorties (métriques, logs, traces).
- **Métrique / Log / Trace** — Nombre mesuré / événement texte / parcours d'une requête. *Les 3 piliers.*
- **Prometheus** — Collecte et interroge des métriques (PromQL). **Grafana** — dashboards. **Loki** — agrégation de logs.
- **Cache** — Stockage rapide temporaire pour éviter de recalculer (ex. Valkey/Redis).
- **Object storage / S3** — Stockage de fichiers par clé (ex. MinIO compatible S3).
- **SLA / SLO / SLI** — Promesse contractuelle / objectif interne / indicateur mesuré. *Plus tard, pour la prod.*
- **GitOps** — La source de vérité de l'infra est Git ; un agent (ex. Argo CD) synchronise le cluster. *Déploiement déclaratif.*

## Erreurs & résilience

- **Exception** — Signal Python qu'une opération a échoué ; remonte la pile jusqu'à un bloc
  `try/except`. *Non attrapée = erreur 500 pour le client.*
- **Propagation** — Fait de laisser remonter une exception jusqu'à la couche qui sait la gérer
  (souvent l'endpoint), plutôt que de la masquer. *Attraper trop bas = erreur avalée.*
- **Timeout** — Délai maximal au-delà duquel on abandonne un appel réseau. *Sans timeout, une
  requête bloquée bloque le service.*
- **Upstream** — Service externe que notre API interroge (ici le feed Vélib'). *Sa panne doit
  donner une 503 propre, pas une 500.*
- **503 Service Unavailable** — Code HTTP « service momentanément indisponible ». *Réponse propre
  quand l'upstream est KO.*
- **202 Accepted** — Code HTTP « demande acceptée ; résultat partiel ». *Utilisé quand une partie
  des stations manque.*
- **Stale** — Donnée périmée (âge > seuil, ici 1 h). *On peut la servir, mais signalée.*
- **Fail-open / fail-closed** — Servir une donnée ancienne (open) vs refuser la requête (closed).
  *Choix à documenter.*
- **`httpx.MockTransport`** — Transport simulé pour tester le client HTTP sans réseau. *Permet
  d'injecter 500, timeout, JSON cassé…*

## Sécurité

- **Secret** — Mot de passe, clé, token : jamais dans Git. *.env local, gitignored.*
- **Supply chain security** — Sécuriser dépendances, images, artefacts (ex. Dependabot, Scorecard, scans).
- **Scorecard** — Outil OpenSSF qui note les bonnes pratiques de sécurité d'un repo.
- **Kyverno** — Policy as Code pour Kubernetes (valide/refuse des manifestes).
