# Kubernetes GitOps Platform (`k8s-gitops-platform`)

[![CI - Helm Lint, Docker Build & Trivy Scan](https://github.com/nohelislam/k8s-gitops-platform/actions/workflows/ci.yml/badge.svg)](https://github.com/nohelislam/k8s-gitops-platform/actions/workflows/ci.yml)

A production-style Kubernetes GitOps platform built on a local **k3s** cluster, demonstrating containerized FastAPI microservices, stateful PostgreSQL persistence, Helm packaging, automated GitOps delivery with **ArgoCD**, and CI/DevSecOps validation with **GitHub Actions + Trivy**.

## Architecture

```text
GitHub (main branch)
 ├── GitHub Actions CI ──► Helm Lint & Template Check ──► Docker Build ──► Trivy Security Scan
 └── ArgoCD (Auto-Sync, Prune, Self-Heal)
       └── k3s Cluster (namespace: incident-app)
             └── Traefik Ingress (:80)
                   └── ClusterIP Service (incident-api-service)
                         └── FastAPI Pods (3 Replicas, non-root, /healthz & /readyz)
                               ├── ConfigMap (app-config) & Secret (postgres-secret)
                               └── ClusterIP Service (postgres-service:5432)
                                     └── PostgreSQL 16 Pod ──► local-path PVC (1Gi)
```

## Tech Stack
* **Orchestration & Ingress:** Kubernetes (`k3s` v1.37), Traefik Ingress Controller
* **GitOps & Packaging:** ArgoCD (v3.6), Helm v3
* **CI & Security:** GitHub Actions, Trivy Container Vulnerability Scanner
* **Application & Storage:** Python FastAPI (multi-stage, non-root Docker image), PostgreSQL 16 (`local-path` PVC)

## Key Engineering Highlights
* **Container Hardening:** Multi-stage Dockerfile running as a non-root user with strict CPU/memory requests & limits and HTTP liveness/readiness probes.
* **Verified Data Persistence:** Tested PostgreSQL survival across forced pod deletions (`kubectl delete pod`) and full VM reboots via PersistentVolumeClaims.
* **Secret Hygiene:** Plaintext Kubernetes Secrets are excluded via `.gitignore`; only `k8s/postgres-secret.example.yaml` is committed to Git.
* **Zero-`kubectl` Scaling & Drift Remediation:** Scaled `incident-api` from 2 to 3 replicas purely via a Git commit to `charts/incident-app/values.yaml`. Verified `selfHeal: true` by manually scaling down with `kubectl` and watching ArgoCD automatically restore the desired state.
* **Automated CI/DevSecOps:** Every push and PR triggers Helm chart linting, template rendering checks, Docker image builds, and Trivy `HIGH`/`CRITICAL` CVE scans.

## Screenshots

### ArgoCD GitOps Topology Tree (Synced & Healthy — 3 Replicas)
![ArgoCD Topology](docs/images/argocd-tree.png)

### GitHub Actions CI & Trivy Scan Pipeline
![GitHub Actions CI](docs/images/github-actions-ci.png)

## Repository Structure
```text
├── .github/workflows/ci.yml   # GitHub Actions CI (Helm lint, Docker build, Trivy scan)
├── app/                       # FastAPI source code & multi-stage non-root Dockerfile
├── argocd/incident-app.yaml   # Declarative ArgoCD Application manifest
├── charts/incident-app/       # Parameterized Helm Chart (Chart.yaml, values.yaml, templates/)
└── k8s/                       # Raw Kubernetes manifests & secret example template
```

## Quick Start (Local k3s)
1. Apply the namespace and create `postgres-secret` from `k8s/postgres-secret.example.yaml`.
2. Install ArgoCD in the `argocd` namespace.
3. Apply the GitOps Application:
   ```bash
   kubectl apply -f argocd/incident-app.yaml
   ```
4. Verify endpoints via Traefik Ingress:
   ```bash
   curl http://localhost/readyz
   curl http://localhost/incidents
   ```
