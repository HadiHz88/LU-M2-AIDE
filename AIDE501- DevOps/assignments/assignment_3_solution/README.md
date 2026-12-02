# Campus Events on Kubernetes (AIDE501 Assignment 3)

A three-tier web app, React + nginx → Express → PostgreSQL, taken from Git to Kubernetes:
Docker Compose locally, Minikube, K3s on AWS EC2, a Helm chart, and a GitHub Actions
pipeline that deploys every merge to `main`.

```
Browser ─► Ingress ─► frontend (nginx, 3 pods) ─/api─► backend (Express, 3 pods) ─► db (PostgreSQL + PVC)
           :80          Service :8080                  Service :3000                Service :5432
```

Only the frontend is exposed. nginx serves the React build and proxies `/api` to the
backend Service, so the browser talks to one origin: no CORS, and no API URL baked
into the JavaScript.

## Repository layout

| Path | What it is |
|---|---|
| `backend/` | Express 5 REST API: JWT auth, Postgres via `pg`, `/api/health` (readiness), `/api/livez` (liveness), `/api/info` (version, pod name, config). |
| `frontend/` | React (Vite) single-page app. nginx config is a template: `${BACKEND_URL}` is filled in when the container starts. |
| `*/Dockerfile` | Multi-stage, non-root, multi-arch (amd64 + arm64). `APP_VERSION` is baked into each image. |
| `docker-compose.yml` | Local run of the three services, with a named volume for the database. |
| `scripts/publish.sh` | Build both images for amd64 and arm64 and push them to Docker Hub with a version tag. |
| `k8s/` | Plain manifests for the `m2-project` namespace (Minikube and K3s). |
| `myapp/` | Helm chart for the same application. |
| `.github/workflows/ci-cd.yml` | Lint → build and push → deploy to K3s over SSH with Helm → smoke test. |
| `api.http` | Example API requests (VS Code REST Client / JetBrains HTTP client). |

## Run it with Docker Compose

```bash
cp .env.example .env     # then set POSTGRES_PASSWORD, JWT_SECRET, DOCKERHUB_USER
docker compose up --build -d
open http://localhost:8080
```

Data lives in the `db-data` volume and survives `docker compose down`. Use `down -v` to wipe it.

Publish the images, version `1.0.0`, for both architectures:

```bash
docker login -u <dockerhub-user>
scripts/publish.sh <dockerhub-user> 1.0.0
```

## Run it on Minikube with plain manifests

```bash
minikube start --driver=docker --cpus=4 --memory=4096
minikube addons enable ingress
sed -i '' "s/REPLACE-WITH-DOCKERHUB-USER/<dockerhub-user>/g" k8s/*.yaml   # once

kubectl apply -f k8s/00-namespace.yaml
kubectl create secret generic campus-events-secrets -n m2-project \
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)" \
  --from-literal=JWT_SECRET="$(openssl rand -hex 32)"
kubectl apply -f k8s/

minikube tunnel                                    # separate terminal, keeps running
open http://campus-events.127.0.0.1.nip.io
```

| File | Objects |
|---|---|
| `00-namespace.yaml` | Namespace `m2-project` |
| `01-configmap.yaml` | ConfigMap `campus-events-config`: `APP_ENV`, `APP_MESSAGE`, `PG*` (database connection), `BACKEND_URL` |
| `02-secret.yaml.example` | Secret example (placeholders). It doesn't end in `.yaml`, so `kubectl apply -f k8s/` skips it. |
| `03-db.yaml` | PersistentVolumeClaim `db-data`, Deployment `db` (Recreate), Service `db` |
| `04-backend.yaml` | Deployment `backend` (3 replicas, `wait-for-db` init container, probes), Service `backend` |
| `05-frontend.yaml` | Deployment `frontend` (3 replicas), Service `frontend` (NodePort 30080) |
| `06-ingress.yaml` | Ingress: host `campus-events.127.0.0.1.nip.io`, plus a catch-all rule for a bare IP |

The Ingress has no `ingressClassName`. Minikube's ingress-nginx and K3s's Traefik both
mark their IngressClass as the default, so the same file works on both clusters.

Day-2 operations, all in namespace `m2-project`:

```bash
kubectl scale deployment/backend --replicas=5            # scaling
kubectl delete pod <frontend-pod>                        # self-healing: a replacement appears
kubectl set image deployment/backend backend=docker.io/<user>/campus-events-backend:1.1.0
kubectl rollout status deployment/backend                # zero-downtime rolling update
kubectl rollout history deployment/backend
kubectl rollout undo deployment/backend                  # rollback
```

## Run it on K3s with Helm

```bash
helm install campus-events ./myapp -n m2-project --create-namespace \
  --set ingress.host=<EC2_PUBLIC_IP>.nip.io --wait
helm upgrade campus-events ./myapp -n m2-project --reuse-values --set-string backend.image.tag=1.1.0
helm history campus-events -n m2-project
helm rollback campus-events 1 -n m2-project
```

`values.yaml` holds the image repository and tag for each component, replica counts,
Service types and ports, extra environment variables, database storage, the Ingress
host and class, and the application configuration (rendered into the ConfigMap).
Leave the secrets empty. The chart generates them on the first install and reads the
existing Secret back (`lookup`) on every upgrade, so the database password never
changes under Postgres. Changing the configuration restarts the pods automatically,
through a checksum annotation.

## CI/CD with GitHub Actions

`.github/workflows/ci-cd.yml`:

| Trigger | Jobs |
|---|---|
| Pull request to `main` | `helm lint`, kubeconform schema check of the chart and `k8s/`, multi-arch build of both images (no push) |
| Push to `main` | The same jobs, plus a push to Docker Hub tagged `sha-<commit>`, then **deploy**: copy the chart to EC2 over SSH, run `helm upgrade --install --rollback-on-failure --wait`, then curl the public URL and check that the new version answers |

Repository settings → Secrets and variables → Actions:

| Name | Kind | Value |
|---|---|---|
| `DOCKERHUB_USERNAME` | variable | Docker Hub user |
| `EC2_HOST` | variable | public IPv4 of the K3s instance |
| `DOCKERHUB_TOKEN` | secret | Docker Hub access token (Read & Write) |
| `EC2_SSH_KEY` | secret | private key for user `ubuntu` |
| `EC2_KNOWN_HOSTS` | secret | `ssh-keyscan -t ed25519 <EC2_HOST>` |

The Kubernetes API (port 6443) is never opened to GitHub. Helm runs on the server against
the local K3s API, and the SSH host key is pinned.

## Design notes

- **Configuration outside the image.** The ConfigMap supplies the database host, port, name
  and user, the backend URL for nginx, and display settings. The Secret supplies the database
  password and the JWT key. The same image runs under Compose, on Minikube and on K3s.
- **Probes.** Readiness (`/api/health`) checks the database, so a database outage takes pods
  out of the Service. Liveness (`/api/livez`) doesn't, so the outage doesn't trigger a
  restart loop.
- **Zero-downtime updates.** `maxSurge: 1, maxUnavailable: 0`, plus a 5-second `preStop`
  sleep, so pods leave the Service endpoints before they stop. Tested: 300 out of 300
  requests succeeded during an update of both Deployments.
- **Database restarts.** The backend listens for the `pg` pool's `error` event. When the
  database pod is replaced, the API reconnects instead of crashing.
- **Multi-arch images.** The build stages run natively (`--platform=$BUILDPLATFORM`). Only
  the small final stage is built per architecture.
