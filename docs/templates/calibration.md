# Fiche de calibration continue — VeloPulse spirale v0

> Pas de diagnostic initial complet. La calibration se fait **pendant les itérations**.
> Règle : une itération peut être compressée si la maîtrise est démontrée par la DoD ;
> on ne saute ni la preuve ni la review.
> Remplir après chaque itération (5 min), pas avant.

## Journal de calibration

| Date | Itération | Acquis démontré | Nouveau | À revoir | Preuve |
|---|---|---|---|---|---|
| | | | | | |

## Référentiel 13 domaines

> Les sondes servent de repère si un doute apparaît. Elles ne sont pas un test d'entrée.

| # | Domaine | Sonde de référence | Dernière preuve | État |
|---|---|---|---|---|
| 1 | linux | Trouve le processus qui écoute sur le port 8000, affiche ses logs, explique user/group/permissions. | | |
| 2 | network | Explique le chemin DNS → TCP → HTTP pour `curl https://example.com` ; diagnostique un timeout. | | |
| 3 | git | Crée une branche, un commit, une PR ; résous un conflit simple ; explique merge vs rebase. | | |
| 4 | automation | Écris un script bash avec `set -euo pipefail`, arguments et logs ; ou un Makefile avec 3 cibles. | | |
| 5 | data | Parse un JSON imbriqué, valide un schéma, écris un `SELECT` avec `JOIN` et `GROUP BY`. | | |
| 6 | containers | Écris un Dockerfile non-root, build, run, inspecte les layers et les logs ; volume vs bind mount. | | |
| 7 | cicd | Écris un workflow GitHub Actions avec jobs, cache, variables, artefact et condition. | | |
| 8 | azure | Explique resource group, ACR, AKS ; crée un resource group avec `az` ; explique managed identity. | | |
| 9 | iac | `terraform init/plan/apply` ; explique state, variable, module et drift. | | |
| 10 | kubernetes | Déploie un Deployment + Service avec probes ; logs, rollout, debug d'un `CrashLoopBackOff`. | | |
| 11 | gitops | Explique drift, reconciliation et sync Argo CD ; différence CI vs CD. | | |
| 12 | sre | Définis SLI/SLO/error budget ; à partir de métriques, propose une alerte utile. | | |
| 13 | security | Explique secrets, least privilege, scan d'image, SBOM et supply chain. | | |

États : `solide` (fait seul + explique), `à consolider` (fait avec doc), `à découvrir`, `non observé`.

## Transverses

| Transverse | Sonde de référence | Dernière preuve | État |
|---|---|---|---|
| Communication technique | Explique un tradeoff en 2 min à un non-initié. | | |
| Revue de PR | Relis un petit diff et trouve un problème réel. | | |
| Documentation | Écris une section README « build/run/test » compréhensible par un tiers. | | |
| Coûts | Estime le coût mensuel d'un petit AKS + ACR et les garde-fous. | | |
| Usage de l'IA | Vérifie une réponse IA fausse ou incomplète sur un sujet que tu connais. | | |
| Employabilité | CV, LinkedIn, pitch projet et 5 questions d'entretien. | | |

## Synthèse de fin de passe

- Ce qui est solide :
- Ce qui a été appris :
- Ce qui reste fragile :
- Prochaine action :
