# Handoff: AIDE501 Assignment 3 (Kubernetes)

Context for a new session. Read this first, then `README.md` and `WORKING-GUIDE.pdf` in this folder.

## What is asked

- **Assignment PDF:** [`../Assignment 3.pdf`](../Assignment%203.pdf), "Deploying an Application with Kubernetes". It has 11 sections:
  1. Git, GitHub, branches and pull requests
  2. Docker and Docker Hub
  3. Kubernetes setup (Docker Desktop, kubectl, Minikube)
  4. Deploy in namespace `m2-project`
  5. Scaling (3 → 5 → 2)
  6. Self-healing
  7. ConfigMaps and Secrets
  8. Rolling updates and rollbacks
  9. K3s
  10. Helm chart (structure `myapp/`)
  11. GitHub Actions
- **Deliverable:** a recorded video, as in Assignment 2. The working guide is written for recording it.

## What was decided (with the user)

| Decision | Detail |
|---|---|
| App | Campus Events from Assignment 1 (`../assignment_1_solution`), copied and extended. |
| No VirtualBox | Section 9 runs K3s on an **Ubuntu 24.04 EC2 t3.medium in eu-north-1**, not in a VM. |
| Minikube | Sections 3–8 run on the user's **Mac** (Apple Silicon, Docker Desktop, Docker driver). |
| CI deploy | GitHub Actions **SSHes into EC2** and runs `helm upgrade --install` there. Port 22 is open to anywhere with key-only auth and a pinned host key; port 6443 is open only to the user's IP. |
| Docker Hub | **Two public repos**: `<user>/campus-events-frontend` and `<user>/campus-events-backend`. The tag is the version: `1.0.0`, `1.1.0` and, from CI, `sha-xxxxxxx`. |
| GitHub repo | New public repo `campus-events-k8s`. It is built from this folder in stages, one branch and one PR per section. |
| Helm | Helm **4** (v4.3.2). Its flag is `--rollback-on-failure`; Helm 3 called it `--atomic`. |

### Changes to the Assignment 1 app

- `GET /api/info` returns the version, the pod hostname, `APP_ENV` and `APP_MESSAGE`. The About page shows them, and the footer shows the frontend version.
- `GET /api/livez` is the liveness probe; it doesn't check the database.
- `db.js` uses the libpq `PG*` env vars when `DATABASE_URL` isn't set. It also handles pool `error` events: without that handler, deleting the db pod crashed every backend pod. Found during testing.
- The Dockerfiles take `ARG APP_VERSION` and build their first stages on `$BUILDPLATFORM`. The backend runs as `USER 1000` (numeric, for `runAsNonRoot`).
- `nginx.conf` → `nginx.conf.template` with `${BACKEND_URL}`, which the nginx entrypoint fills in with envsubst.
- `backend/.env.example` and `docker-compose.dev.yml` were dropped.

## What was verified (locally, 2026-12-01)

- Docker Compose: all 3 containers healthy; `/api/info` works, as does the envsubst proxy.
- Throwaway Minikube profile `a3-verify` (since deleted), testing the raw manifests:
  - Ingress through ingress-nginx, both the host rule and the catch-all; the IngressClass is the default.
  - Load balancing across pods; PVC Bound; data survives a db pod deletion.
  - Scaling 3 → 5 → 2 and self-healing.
  - Rolling update with 300 of 300 requests answered during the update. The first try had a 502; fixed with a `preStop` sleep.
  - Bad image `9.9.9` stuck with the old pods still serving; `rollout undo` and `--to-revision` both work.
- The same profile, testing the Helm chart:
  - Install, then upgrade; the Secret is kept across upgrades.
  - A failed upgrade was rolled back automatically by `--rollback-on-failure`; `helm rollback` works.
- `helm lint --strict` passes, kubeconform reports 20 of 20 objects valid, and actionlint passes on the workflow.
- Action versions were checked against GitHub releases on 2026-12-01: checkout v7, setup-qemu v4, setup-buildx v4, login v4, build-push v7, setup-helm v5, kubeconform v0.8.0.

## Not verified yet

- K3s on EC2, kubectl from the Mac over port 6443 with `--tls-san`, and Traefik routing. These happen for the first time during recording.
- The real GitHub Actions run (Docker Hub push, the SSH deploy, the smoke test).
- `minikube tunnel` on the user's Mac. It needs their sudo password, so I tested through a port-forward to the ingress controller instead.

## Files

| Path | What |
|---|---|
| `backend/`, `frontend/`, `docker-compose.yml`, `.env.example`, `scripts/publish.sh` | App and Docker (sections 1–2). |
| `k8s/` | Raw manifests (sections 4–9). |
| `myapp/` | Helm chart (section 10). |
| `.github/workflows/ci-cd.yml` | Pipeline (section 11). |
| `README.md` | The repository README. |
| `WORKING-GUIDE.pdf`, `recording-script.html` | The guide (46 steps). The HTML is published as a private claude.ai artifact; <https://claude.ai/artifact/TPmWubUuH3mg9yWTzhNjxX> (private to the user's claude.ai account; also `ARTIFACT_URL` in `tools/guide_content.py`). |
| `tools/` | `guide_content.py` holds the guide's text. `build_guide_pdf.py` and `build_recording_script.py` render it. |

To rebuild the guide (reportlab needs Python 3.10 or later), run from this folder:

```bash
uv run --python 3.12 --with reportlab python tools/build_guide_pdf.py "$PWD"
uv run --python 3.12 python tools/build_recording_script.py "$PWD"
```

If something fails while recording, fix the file here and the matching step in `tools/guide_content.py`, then rebuild both outputs and republish the artifact.
