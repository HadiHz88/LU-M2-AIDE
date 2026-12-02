"""Single source for the Assignment 3 working guide.

Both tools/build_guide_pdf.py (WORKING-GUIDE.pdf) and tools/build_recording_script.py
(recording-script.html, the published web page) call build(E) with their own renderer E.
Markup allowed in text: <b>, <i>; use c() for code, paths and URLs.

E must provide: c(text), add(*blocks), table(rows, widths_mm), step(num, title, where, actions, file=None, expect=None).
Blocks: (kind, text) with kind in sub|title|h1|p|small, ("break",), ("space",), ("codefile", relpath).
Action tags: GO CLICK TYPE PASTE SHOW SAY CHECK NOTE OFF-CAM RUN (RUN text is a raw shell command, rendered as a code block).
"""

# Set after the first publish of recording-script.html (claude.ai artifact, private to the account).
ARTIFACT_URL = "https://claude.ai/artifact/TPmWubUuH3mg9yWTzhNjxX"

SOL_PATH = "/Volumes/Hadi's External Storage/Uni/LU-M2-AIDE/AIDE501- DevOps/assignments/assignment_3_solution"


def blk(text, kind="p"):
    return (kind, text)


def build(E):
    c = E.c

    def run(cmd):
        return ("RUN", cmd.strip("\n"))

    def pr(branch, msg):
        """Commit everything on the current branch, push it, open a PR and merge it."""
        return [
            run(f'git add -A && git commit -m "{msg}"\ngit push -u origin {branch}\ngh pr create --base main --fill'),
            ("SHOW", "Run " + c("gh pr view --web") + ": the pull request on GitHub, its <b>Files changed</b> tab and the commit."),
            run("gh pr merge --merge --delete-branch\ngit switch main && git pull --ff-only\ngit log --oneline --graph -5"),
            ("SAY", f"Every task has its own branch; it reaches main only through a pull request. Here {escape_b(branch)} is merged."),
        ]

    # ------------------------------------------------------------------ cover
    E.add(blk("AIDE501 - Assignment 3", "sub"), blk("Deploying Campus Events with Kubernetes: working guide", "title"), ("space",),
          blk("Step-by-step instructions for doing and recording all 11 sections of the assignment: Git, Docker, "
              "Minikube on your Mac (sections 3-8), K3s on an AWS EC2 instance instead of a VirtualBox VM (section 9), "
              "Helm (section 10) and GitHub Actions (section 11). Every command is printed in full; each line has a tag "
              "that says what kind of action it is.", "sub"), ("space",))
    E.table([["Tag", "Meaning"],
             ["RUN", "Run this in the terminal (copy button on the web page)."], ["GO", "Navigate to a page / menu."],
             ["CLICK", "Press a button or menu item."], ["TYPE / PASTE", "Enter exactly this text."],
             ["SHOW", "Point at this on camera (scroll, zoom in, hover)."], ["SAY", "Suggested narration."],
             ["CHECK", "Verify before moving on."], ["OFF-CAM", "Pause the recording: secrets on screen."],
             ["NOTE", "Pitfall or explanation."]], [30, 144])

    # ------------------------------------------------------------------ 1 what
    E.add(blk("1. What is asked and what was decided", "h1"),
          blk(f"Assignment PDF: {c('AIDE501- DevOps/assignments/Assignment 3.pdf')} (3 pages, 11 sections). Same format as "
              "Assignment 2: you record a video that shows each section working."))
    E.table([["Decision", "Detail"],
             ["Application", "Campus Events from Assignment 1 (React + nginx, Express, PostgreSQL). The Assignment 2 lab app has no backend or database."],
             ["Sections 3-8", "On your <b>Mac</b>: Docker Desktop + Minikube (Docker driver) + kubectl."],
             ["Section 9", "K3s on an <b>Ubuntu EC2 instance</b> (eu-north-1, t3.medium) instead of a VirtualBox VM."],
             ["Sections 10-11", "Helm release and GitHub Actions deployment on the same K3s cluster."],
             ["CI/CD path", "GitHub Actions builds and pushes the images, then <b>SSHes into EC2</b> and runs " + c("helm upgrade") + ". The Kubernetes API is never opened to GitHub."],
             ["Images", "Two <b>public</b> Docker Hub repositories: " + c("<user>/campus-events-frontend") + " and " + c("<user>/campus-events-backend") + "; the tag is the version (1.0.0, 1.1.0, sha-xxxxxxx). Multi-arch: arm64 (Mac) + amd64 (EC2)."],
             ["Ingress host", c("campus-events.127.0.0.1.nip.io") + " on Minikube (with " + c("minikube tunnel") + "), " + c("<EC2_IP>.nip.io") + " on K3s. nip.io turns any IP into a hostname: no /etc/hosts edits."],
             ["Replicas", "Frontend and backend start with <b>3</b> replicas each (section 5 scales the backend to 5, then 2). Postgres: 1 replica with a PersistentVolumeClaim."]],
            [36, 138])

    E.add(blk("2. Links", "h1"))
    E.table([["What", "Where"],
             ["Assignment 1 app (source of the code)", c("AIDE501- DevOps/assignments/assignment_1_solution/")],
             ["GitHub: new repository / your repos", c("https://github.com/new")],
             ["Docker Hub: your repositories", c("https://hub.docker.com/repositories")],
             ["Docker Hub: personal access tokens", c("https://app.docker.com/settings/personal-access-tokens")],
             ["Minikube docs (start, tunnel, ingress)", c("https://minikube.sigs.k8s.io/docs/start/")],
             ["kubectl cheat sheet", c("https://kubernetes.io/docs/reference/kubectl/quick-reference/")],
             ["K3s quick start", c("https://docs.k3s.io/quick-start")],
             ["Helm docs", c("https://helm.sh/docs/")],
             ["AWS EC2 console (Stockholm)", c("https://eu-north-1.console.aws.amazon.com/ec2/home?region=eu-north-1#Instances:")],
             ["This guide on the web (copy buttons, tick boxes)", c(ARTIFACT_URL)],
             ["Your app on Minikube / on K3s", c("http://campus-events.127.0.0.1.nip.io") + " / " + c("http://<EC2_IP>.nip.io")]],
            [62, 112])

    E.add(blk("3. What is already provided (folder assignment_3_solution/)", "h1"),
          blk("The folder is the <b>final content of the GitHub repository</b>. During the recording you copy it into a new repository "
              "piece by piece, one branch and one pull request per task, so the Git history tells the story of the project."))
    E.table([["Path", "What it is", "Section"],
             [c("backend/") + ", " + c("frontend/"), "The Assignment 1 app with three additions: " + c("GET /api/info") + " (version + pod name + ConfigMap values), " + c("GET /api/livez") + " (liveness probe), and the version baked into each image.", "1, 2"],
             [c("*/Dockerfile") + ", " + c("frontend/nginx.conf.template"), "Multi-stage, non-root, multi-arch images. nginx proxies " + c("/api") + " to " + c("${BACKEND_URL}") + ", set from the environment.", "2"],
             [c("docker-compose.yml") + ", " + c(".env.example"), "Local run: 3 containers, named volume, env vars.", "2"],
             [c("scripts/publish.sh"), "Build amd64+arm64 images and push both to Docker Hub with a version tag.", "2"],
             [c("k8s/00 ... 06-*.yaml"), "Raw manifests: namespace, ConfigMap, Secret example, DB (PVC + Deployment + Service), backend, frontend, Ingress.", "4-9"],
             [c("myapp/"), "The Helm chart, in the structure the PDF asks for (plus " + c("pvc.yaml") + " and " + c("_helpers.tpl") + ").", "10"],
             [c(".github/workflows/ci-cd.yml"), "Lint, build + push, deploy to K3s over SSH, smoke test.", "11"],
             [c("README.md"), "The repository README (section 1 asks for one).", "1"],
             [c("WORKING-GUIDE.pdf") + ", " + c("recording-script.html"), "This guide (PDF and web). Not copied to the repository.", "-"],
             [c("tools/"), c("guide_content.py") + " holds this guide's text; the two build scripts render it.", "-"]],
            [52, 108, 14])
    E.add(blk("Everything was tested before writing this guide: Docker Compose, then a throwaway Minikube cluster "
              "with the raw manifests (Ingress, load balancing, scaling, self-healing, rolling update with 300/300 requests answered, "
              "broken version, rollback, data surviving a database pod deletion) and the Helm chart (install, upgrade, failed upgrade "
              "rolled back automatically, " + c("helm rollback") + "). The workflow passes actionlint. Not tested: K3s on EC2 and the "
              "real GitHub Actions run, which happen for the first time while you record.", "small"))

    E.add(blk("4. Values you will collect", "h1"))
    E.table([["Name", "Where it comes from", "Goes into", "Value"],
             ["Docker Hub username", "hub.docker.com, top right", c("DH") + " in " + c("~/a3.env") + ", GitHub variable " + c("DOCKERHUB_USERNAME"), ""],
             ["Docker Hub token", "Docker Hub, personal access tokens (Read &amp; Write)", c("docker login") + ", GitHub secret " + c("DOCKERHUB_TOKEN"), "(secret)"],
             ["GitHub username", c("gh auth status"), "repository URL", ""],
             ["EC2 public IPv4", "EC2 console, instance details", c("EC2_IP") + " in " + c("~/a3.env") + ", GitHub variable " + c("EC2_HOST"), ""],
             ["EC2 key file", "downloaded when creating the key pair", c("~/.ssh/campus-events-k3s.pem") + ", GitHub secret " + c("EC2_SSH_KEY"), "(secret)"],
             ["App secrets", "generated with " + c("openssl rand"), "Kubernetes Secret (never written down)", "(secret)"]],
            [32, 50, 62, 30])

    # ------------------------------------------------------------------ setup
    E.add(("break",), blk("5. Setup (before recording)", "h1"))
    E.step("S1", "Accounts and CLI logins", "Mac terminal", [
        ("CHECK", "GitHub: signed in. The GitHub CLI is installed and logged in (" + c("brew install gh") + " if needed):"),
        run("gh auth status"),
        ("CHECK", "Docker Hub account exists. AWS console signed in, region <b>Europe (Stockholm) eu-north-1</b>."),
        ("CHECK", "Homebrew works: " + c("brew --version") + ". Docker Desktop installed and running (whale icon in the menu bar)."),
        ("NOTE", "Docker Desktop: Settings -> Resources: at least <b>4 CPUs and 6 GB memory</b>, since Minikube takes 4 GB of it.")])
    E.step("S2", "Shell variables used by every command", "Mac terminal", [
        ("RUN", f'''cat > ~/a3.env <<'EOF'
export SOL="{SOL_PATH}"
export REPO="$HOME/campus-events-k8s"
export DH=REPLACE-WITH-DOCKERHUB-USER        # your Docker Hub username, lowercase
export KEY="$HOME/.ssh/campus-events-k3s.pem" # EC2 key (section 9)
# export EC2_IP=...                           # filled in at section 9
EOF
open -e ~/a3.env'''),
        ("TYPE", "Replace " + c("REPLACE-WITH-DOCKERHUB-USER") + " in the editor, save, close."),
        run("source ~/a3.env && echo \"$DH $REPO\""),
        ("NOTE", "Every new terminal tab starts with " + c("source ~/a3.env") + ". You will use up to 3 tabs: <b>Tab 1</b> main work (Minikube), "
                 "<b>Tab 2</b> long-running commands (" + c("minikube tunnel") + ", " + c("kubectl get pods -w") + "), <b>Tab 3</b> K3s on EC2 (section 9 onward).")])
    E.step("S3", "Screen recorder", None, [
        ("CHECK", "macOS <b>Cmd+Shift+5</b> -> Record Entire Screen -> Options -> microphone. Terminal font size 16-18 pt so commands are readable."),
        ("NOTE", "Cut the waiting (image pushes, pods starting) in editing. Pause for OFF-CAM steps.")])

    # ------------------------------------------------------------------ section 1
    E.add(("break",), blk("6. Section 1 - GitHub repository, branches, pull requests", "h1"),
          blk("The repository starts with only the README and .gitignore on main. Each later section adds its files on its own "
              "branch and merges them with a pull request. Start recording."))
    E.step("1.1", "Create the repository", "Tab 1", [
        run('''source ~/a3.env
mkdir -p "$REPO" && cd "$REPO"
git init -b main
cp "$SOL/README.md" "$SOL/.gitignore" .
git add -A && git commit -m "docs: add readme and gitignore"
gh repo create campus-events-k8s --public --source=. --remote=origin --push'''),
        ("SHOW", c("cat .gitignore") + ": " + c(".env") + ", " + c("*.pem") + ", kubeconfigs and " + c("node_modules") + " never reach Git."),
        run("gh repo view --web"),
        ("SAY", "A public GitHub repository with a README and a .gitignore. From now on, every change arrives through a pull request.")],
        None, "repo on GitHub")
    E.step("1.2", "Branch feat/app: the application code", "Tab 1, in $REPO", [
        run('''git switch -c feat/app
rsync -a --exclude Dockerfile --exclude .dockerignore --exclude nginx.conf.template \\
  "$SOL/backend" "$SOL/frontend" .
cp "$SOL/api.http" .
git status --short | head -20'''),
        ("SAY", "The frontend is React served by nginx, the backend an Express REST API, and the database PostgreSQL: the app from assignments 1 and 2."),
        *pr("feat/app", "feat(app): add campus events frontend and backend")])
    E.add(blk(f"Section 1 continues in every later section: branches {c('feat/docker')}, {c('feat/k8s-manifests')}, {c('feat/helm-chart')}, "
              f"{c('ci/github-actions')} and {c('feat/new-tagline')} each get a pull request.", "small"))

    # ------------------------------------------------------------------ section 2
    E.add(("break",), blk("7. Section 2 - Docker containerization", "h1"))
    E.step("2.1", "Branch feat/docker: Dockerfiles and Compose", "Tab 1", [
        run('''git switch -c feat/docker
cp "$SOL"/backend/{Dockerfile,.dockerignore} backend/
cp "$SOL"/frontend/{Dockerfile,.dockerignore,nginx.conf.template} frontend/
cp "$SOL"/{docker-compose.yml,.env.example} .
mkdir -p scripts && cp "$SOL/scripts/publish.sh" scripts/'''),
        ("SHOW", "Open " + c("backend/Dockerfile") + " and " + c("frontend/Dockerfile") + " in an editor (" + c("code .") + " or " + c("open -e") + "): multi-stage, non-root, "
                 + c("ARG APP_VERSION") + " baked into the image, " + c("--platform=$BUILDPLATFORM") + " for fast multi-arch builds."),
        ("SHOW", c("frontend/nginx.conf.template") + ": " + c("proxy_pass ${BACKEND_URL};") + " is filled in from an environment variable when the container starts."),
        ("SHOW", c("docker-compose.yml") + ": 3 services, the named volume " + c("db-data") + " (persistent storage), environment variables, only the frontend publishes a port."),
        *pr("feat/docker", "feat(docker): add dockerfiles, compose and publish script")], "backend/Dockerfile")
    E.step("2.2", "Build and run locally", "Tab 1", [
        run('''cp .env.example .env
sed -i '' "s/^POSTGRES_PASSWORD=.*/POSTGRES_PASSWORD=$(openssl rand -hex 24)/" .env
sed -i '' "s/^JWT_SECRET=.*/JWT_SECRET=$(openssl rand -hex 32)/" .env
sed -i '' "s/^DOCKERHUB_USER=.*/DOCKERHUB_USER=$DH/" .env'''),
        ("NOTE", c(".env") + " holds secrets: it is git-ignored. Don't " + c("cat") + " it on camera."),
        run('''docker compose up --build -d
docker compose ps
docker images | grep campus-events'''),
        ("SHOW", "All three containers <i>healthy</i>; the backend and database have no host port."),
        run('''curl -s localhost:8080/api/health; echo
curl -s localhost:8080/api/info; echo
open http://localhost:8080'''),
        ("SHOW", "In the browser: Home, Events, <b>Sign in -> Register</b> a user, <b>Create</b> an event, About page (environment " + c("docker-compose") + ")."),
        ("SAY", "Containers talk by service name: nginx reaches http://backend:3000, the backend reaches the database at host db.")],
        None, "3 containers healthy")
    E.step("2.3", "Persistent database storage", "Tab 1", [
        run('''docker compose down        # removes the containers, keeps the volume
docker volume ls | grep campus-events
docker compose up -d
curl -s localhost:8080/api/stats; echo'''),
        ("SHOW", c('"users":1') + " and your event: the data survived because it lives in the named volume, not in the container."),
        run("docker compose down")])
    E.step("2.4", "Push the images to Docker Hub (1.0.0 and 1.1.0)", "Tab 1", [
        ("OFF-CAM", "Docker Hub -> Account settings -> <b>Personal access tokens</b> -> Generate: description " + c("campus-events-k8s") + ", access <b>Read &amp; Write</b>. Copy it."),
        run('docker login -u "$DH"     # paste the token as the password'),
        run('''scripts/publish.sh "$DH" 1.0.0
scripts/publish.sh "$DH" 1.1.0'''),
        ("NOTE", "Two versions now, so section 8 has something to update to. The build runs natively; only the final stage of the amd64 image is emulated. Expect 2-4 minutes per version (cut it)."),
        ("GO", c("https://hub.docker.com/repositories") + " -> both repositories, <b>Public</b>, tags 1.0.0 and 1.1.0, each with OS/ARCH linux/amd64 and linux/arm64."),
        ("CHECK", "If a repository shows <b>Private</b>: open it -> Settings -> Make public. Otherwise Kubernetes needs a pull secret."),
        ("SAY", "One tag, two architectures: the same image runs on my Apple Silicon Mac and on an x86 EC2 instance.")],
        None, "4 tags on Docker Hub")

    # ------------------------------------------------------------------ section 3
    E.add(("break",), blk("8. Section 3 - Kubernetes environment (Mac)", "h1"))
    E.step("3.1", "Install the tools", "Tab 1", [
        run('''docker version --format 'Docker Desktop engine {{.Server.Version}}'
brew install kubectl minikube
kubectl version --client
minikube version'''),
        ("NOTE", "If kubectl is already installed (Docker Desktop ships one), brew may warn that it is linked already; that's fine. Without Homebrew: download the binaries from the Minikube and kubectl docs.")])
    E.step("3.2", "Start the cluster", "Tab 1", [
        run("minikube start --driver=docker --cpus=4 --memory=4096"),
        ("SAY", "Minikube runs a one-node Kubernetes cluster inside a Docker container on my Mac."),
        run('''minikube status
kubectl cluster-info
kubectl get nodes -o wide
kubectl config current-context'''),
        ("SHOW", "Node " + c("minikube") + " <b>Ready</b>; context " + c("minikube") + ".")], None, "node Ready")
    E.step("3.3", "Kubernetes version, two ways", "Tab 1", [
        run('''kubectl version
minikube kubectl -- version
minikube kubectl -- get pods -A'''),
        ("SAY", "kubectl version shows the client and the server version. minikube kubectl runs a kubectl that matches the cluster version."),
        run('''minikube addons enable ingress
minikube addons list | grep -E 'ingress |storage'
kubectl get pods -n ingress-nginx'''),
        ("NOTE", "The ingress addon installs ingress-nginx; it is needed in section 4. Wait until the controller pod is Running."),
        ("SHOW", "Optional: " + c("minikube dashboard") + " opens the Kubernetes dashboard in the browser (Ctrl+C to stop).")])

    # ------------------------------------------------------------------ section 4
    E.add(("break",), blk("9. Section 4 - Deploy the application on Minikube", "h1"))
    E.step("4.1", "Branch feat/k8s-manifests", "Tab 1", [
        run('''git switch -c feat/k8s-manifests
cp -R "$SOL/k8s" .
sed -i '' "s/REPLACE-WITH-DOCKERHUB-USER/$DH/g" k8s/*.yaml
ls k8s && grep -n "image:" k8s/*.yaml'''),
        ("SHOW", "One file per piece, numbered in apply order. " + c("02-secret.yaml.example") + " has no " + c(".yaml") + " ending, so " + c("kubectl apply -f k8s/") + " never applies the placeholder secret."),
        *pr("feat/k8s-manifests", "feat(k8s): add kubernetes manifests for the m2-project namespace")])
    E.step("4.2", "Namespace m2-project", "Tab 1", [
        run('''kubectl apply -f k8s/00-namespace.yaml
kubectl get namespaces
kubectl config set-context --current --namespace=m2-project'''),
        ("SAY", "A namespace groups and isolates the project's resources. I also make it the default for my next commands; I still write -n m2-project where it helps the viewer.")],
        "k8s/00-namespace.yaml")
    E.step("4.3", "Configuration: ConfigMap and Secret", "Tab 1", [
        run("kubectl apply -f k8s/01-configmap.yaml"),
        run('''kubectl create secret generic campus-events-secrets -n m2-project \\
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)" \\
  --from-literal=JWT_SECRET="$(openssl rand -hex 32)"
kubectl get configmap,secret -n m2-project'''),
        ("SAY", "The database and the backend need these before they start. Section 7 looks at them in detail.")],
        "k8s/01-configmap.yaml")
    E.step("4.4", "Database with persistent storage", "Tab 1", [
        run('''kubectl apply -f k8s/03-db.yaml
kubectl get pvc,pv -n m2-project
kubectl rollout status deployment/db -n m2-project'''),
        ("SHOW", "PVC " + c("db-data") + " <b>Bound</b> to a volume created by the " + c("standard") + " StorageClass (Minikube hostPath)."),
        ("SAY", "Postgres keeps its data on the PersistentVolumeClaim, so it survives the pod being deleted or rescheduled.")],
        "k8s/03-db.yaml", "db 1/1")
    E.step("4.5", "Backend, and backend-to-database communication", "Tab 1", [
        run('''kubectl apply -f k8s/04-backend.yaml
kubectl rollout status deployment/backend -n m2-project
kubectl logs -n m2-project deployment/backend -c wait-for-db
kubectl logs -n m2-project deployment/backend'''),
        ("SHOW", "Init container log " + c("db:5432 - accepting connections") + ", then " + c("API listening on :3000") + "."),
        run('''kubectl exec -n m2-project deploy/backend -- printenv PGHOST PGPORT PGDATABASE
kubectl exec -n m2-project deploy/backend -- wget -qO- http://localhost:3000/api/health; echo'''),
        ("SAY", "The backend finds the database through the Service name db. Kubernetes DNS resolves it to the database pod. The health check reports db: up.")],
        "k8s/04-backend.yaml", "backend 3/3")
    E.step("4.6", "Frontend, and frontend-to-backend communication", "Tab 1", [
        run('''kubectl apply -f k8s/05-frontend.yaml
kubectl rollout status deployment/frontend -n m2-project
kubectl exec -n m2-project deploy/frontend -- grep proxy_pass /etc/nginx/conf.d/default.conf
kubectl get endpointslices -n m2-project -l kubernetes.io/service-name=backend'''),
        ("SAY", "nginx proxies /api to http://backend:3000, the backend Service. The Service load-balances over the three backend pod IPs listed in its endpoints.")],
        "k8s/05-frontend.yaml", "frontend 3/3")
    E.step("4.7", "Services and Ingress", "Tab 1 + Tab 2", [
        run('''kubectl apply -f k8s/06-ingress.yaml
kubectl get svc,ingress -n m2-project'''),
        ("SHOW", c("db") + " and " + c("backend") + " are ClusterIP (internal only); " + c("frontend") + " is NodePort 30080; the Ingress has class <b>nginx</b>."),
        ("GO", "<b>Tab 2</b>: " + c("source ~/a3.env") + ", then:"),
        run("minikube tunnel"),
        ("NOTE", "It asks for your Mac password (it binds ports 80/443) and must keep running. With the Docker driver on macOS the cluster is only reachable through this tunnel, at 127.0.0.1."),
        ("GO", "Back to Tab 1:"),
        run('''curl -s http://campus-events.127.0.0.1.nip.io/api/info; echo
open http://campus-events.127.0.0.1.nip.io'''),
        ("SAY", "nip.io is a public DNS service: campus-events.127.0.0.1.nip.io resolves to 127.0.0.1, so I get a real hostname for the Ingress rule without editing /etc/hosts."),
        ("SHOW", "Alternative exposure, the minikube way: " + c("minikube service frontend -n m2-project --url") + " (opens the NodePort through its own tunnel; Ctrl+C to stop).")],
        "k8s/06-ingress.yaml", "app reachable")
    E.step("4.8", "Verify the complete application", "browser + Tab 1", [
        ("SHOW", "Register a user, sign in, create an event, RSVP. About page: environment <b>minikube</b>, message from the ConfigMap, the pod name."),
        run('''kubectl get all,pvc,ingress -n m2-project
kubectl delete pod -n m2-project -l app.kubernetes.io/name=db
kubectl rollout status deployment/db -n m2-project
curl -s http://campus-events.127.0.0.1.nip.io/api/stats; echo'''),
        ("SHOW", "After the database pod was replaced, users and RSVPs are still there: persistent storage works."),
        ("SAY", "Browser to Ingress to frontend to backend to database: every tier runs in Kubernetes.")], None, "data persists")

    # ------------------------------------------------------------------ section 5
    E.add(("break",), blk("10. Section 5 - Scaling", "h1"))
    E.step("5.1", "From three replicas to five", "Tab 1 + Tab 2", [
        ("GO", "Tab 2 is busy with the tunnel: open a <b>watch tab</b> (Cmd+T) and run:"),
        run("source ~/a3.env; kubectl get pods -n m2-project -l app.kubernetes.io/name=backend -w"),
        ("GO", "Tab 1:"),
        run('''kubectl get deployment backend -n m2-project
kubectl scale deployment/backend --replicas=5 -n m2-project
kubectl rollout status deployment/backend -n m2-project
kubectl get deployment backend -n m2-project
kubectl get pods -n m2-project -l app.kubernetes.io/name=backend -o wide'''),
        ("SHOW", "READY goes from 3/3 to <b>5/5</b>; the watch tab shows two new pods appearing."),
        ("SHOW", "Browser: About page, refresh a few times: <i>Served by pod</i> changes. The Service spreads requests over all replicas."),
        run("for i in 1 2 3 4 5 6 7 8; do curl -s http://campus-events.127.0.0.1.nip.io/api/info | grep -o '\"pod\":\"[^\"]*\"'; done")],
        None, "5/5")
    E.step("5.2", "Down to two", "Tab 1", [
        run('''kubectl scale deployment/backend --replicas=2 -n m2-project
kubectl get pods -n m2-project -l app.kubernetes.io/name=backend'''),
        ("SHOW", "Three pods <i>Terminating</i>, then 2/2."),
        ("NOTE", "The minikube way: " + c("minikube kubectl -- scale deployment/backend --replicas=2 -n m2-project") + " does the same."),
        ("SAY", "kubectl scale changes the desired count. The Deployment's ReplicaSet creates or removes pods until the actual count matches.")],
        None, "2/2")

    # ------------------------------------------------------------------ section 6
    E.add(blk("11. Section 6 - Self-healing", "h1"))
    E.step("6.1", "Delete a pod and watch it come back", "Tab 1 + watch tab", [
        ("GO", "Watch tab: Ctrl+C, then watch the frontend pods:"),
        run("kubectl get pods -n m2-project -l app.kubernetes.io/name=frontend -w"),
        ("GO", "Tab 1:"),
        run('''kubectl get pods -n m2-project -l app.kubernetes.io/name=frontend
POD=$(kubectl get pods -n m2-project -l app.kubernetes.io/name=frontend -o jsonpath='{.items[0].metadata.name}')
kubectl delete pod "$POD" -n m2-project
kubectl get pods -n m2-project -l app.kubernetes.io/name=frontend'''),
        ("SHOW", "One pod <i>Terminating</i>, a new one (new name, AGE a few seconds) <i>Running</i>: still 3 replicas."),
        run("kubectl describe replicaset -n m2-project -l app.kubernetes.io/name=frontend | tail -5"),
        ("SAY", "The ReplicaSet saw two pods where three are desired and created a replacement right away. That is self-healing: Kubernetes keeps the declared state."),
        ("NOTE", "The website stayed up throughout: the other two replicas served the traffic.")], None, "replacement pod")

    # ------------------------------------------------------------------ section 7
    E.add(("break",), blk("12. Section 7 - ConfigMaps and Secrets", "h1"))
    E.step("7.1", "Create them (and how)", "Tab 1", [
        ("SHOW", "The ConfigMap was created from a file (" + c("k8s/01-configmap.yaml") + ", declarative); the Secret from the command line (imperative) in step 4.3, so no secret is ever written to a file or committed."),
        ("SAY", "A ConfigMap holds non-secret settings, a Secret holds passwords and keys. Both keep configuration out of the image, so the same image runs in every environment."),
        run('''kubectl create configmap demo-config -n m2-project --from-literal=GREETING=hello --dry-run=client -o yaml'''),
        ("NOTE", "Optional: " + c("--dry-run=client -o yaml") + " prints the YAML that the imperative command would create, without creating it. This is a quick way to write manifests.")],
        "k8s/02-secret.yaml.example")
    E.step("7.2", "Inspect them", "Tab 1", [
        run('''kubectl get configmap campus-events-config -n m2-project -o yaml
kubectl describe secret campus-events-secrets -n m2-project
kubectl get secret campus-events-secrets -n m2-project -o yaml'''),
        ("SHOW", "describe shows only the byte sizes of the Secret's values; " + c("-o yaml") + " shows them base64-encoded."),
        run('''kubectl get secret campus-events-secrets -n m2-project -o jsonpath='{.data.JWT_SECRET}' | base64 -d | cut -c1-8; echo "..."'''),
        ("SAY", "Base64 is an encoding, not encryption: anyone allowed to read Secrets can decode them. Access to Secrets is what RBAC has to protect.")])
    E.step("7.3", "Used as environment variables", "Tab 1", [
        run('''kubectl exec -n m2-project deploy/backend -- printenv APP_ENV APP_MESSAGE PGHOST PGUSER
kubectl exec -n m2-project deploy/backend -- sh -c 'echo "PGPASSWORD is ${#PGPASSWORD} chars, JWT_SECRET is ${#JWT_SECRET} chars"' '''),
        ("SHOW", "In " + c("k8s/04-backend.yaml") + ": " + c("envFrom: configMapRef") + " (every key) and " + c("env: valueFrom: secretKeyRef") + " (one key each). In " + c("05-frontend.yaml") + ": " + c("configMapKeyRef") + " for one key."),
        ("SAY", "The ConfigMap provides APP_ENV, APP_MESSAGE and the database host; the Secret provides the password and the JWT key. I only print the secret lengths, never the values.")])
    E.step("7.4", "Change the ConfigMap, see it in the app", "Tab 1", [
        run('''kubectl patch configmap campus-events-config -n m2-project --type merge \\
  -p '{"data":{"APP_MESSAGE":"Updated ConfigMap, no new image needed"}}'
kubectl rollout restart deployment/backend -n m2-project
kubectl rollout status deployment/backend -n m2-project
curl -s http://campus-events.127.0.0.1.nip.io/api/info; echo'''),
        ("SHOW", "About page shows the new message."),
        ("NOTE", "Environment variables are read when a container starts, so after changing a ConfigMap the pods are restarted. The Helm chart does this automatically with a checksum annotation.")],
        None, "new message")

    # ------------------------------------------------------------------ section 8
    E.add(("break",), blk("13. Section 8 - Rolling updates and rollbacks", "h1"))
    E.step("8.1", "Update the backend to 1.1.0 and monitor it", "Tab 1 + watch tab", [
        ("GO", "Watch tab: Ctrl+C, then:"),
        run("kubectl get pods -n m2-project -l app.kubernetes.io/name=backend -w"),
        ("GO", "Tab 1:"),
        run('''kubectl set image deployment/backend backend=docker.io/$DH/campus-events-backend:1.1.0 -n m2-project
kubectl annotate deployment/backend -n m2-project kubernetes.io/change-cause="backend 1.1.0" --overwrite
kubectl rollout status deployment/backend -n m2-project'''),
        ("SHOW", "The watch tab: one new pod starts, becomes Ready, then one old pod terminates, and so on. " + c("maxSurge: 1, maxUnavailable: 0") + " means there is never less capacity than desired."),
        run('''kubectl set image deployment/frontend frontend=docker.io/$DH/campus-events-frontend:1.1.0 -n m2-project
kubectl annotate deployment/frontend -n m2-project kubernetes.io/change-cause="frontend 1.1.0" --overwrite
kubectl rollout status deployment/frontend -n m2-project
curl -s http://campus-events.127.0.0.1.nip.io/api/info; echo'''),
        ("SHOW", "Browser, About page and footer: <b>1.1.0</b>. The app stayed up during the update (tested: 300 of 300 requests answered)."),
        ("NOTE", "Earlier scaling: the backend has 2 replicas now. That's fine; " + c("kubectl scale ... --replicas=3") + " first if you prefer.")],
        None, "1.1.0 live")
    E.step("8.2", "Deployment history", "Tab 1", [
        run('''kubectl rollout history deployment/backend -n m2-project
kubectl rollout history deployment/backend -n m2-project --revision=2
kubectl get replicasets -n m2-project -l app.kubernetes.io/name=backend'''),
        ("SAY", "Each revision is a ReplicaSet. The old one is kept, scaled to zero, which is what makes a rollback instant. CHANGE-CAUSE comes from the annotation.")])
    E.step("8.3", "A broken release, then a rollback", "Tab 1", [
        run('''kubectl set image deployment/backend backend=docker.io/$DH/campus-events-backend:9.9.9 -n m2-project
kubectl annotate deployment/backend -n m2-project kubernetes.io/change-cause="backend 9.9.9 (does not exist)" --overwrite
kubectl rollout status deployment/backend -n m2-project --timeout=30s
kubectl get pods -n m2-project -l app.kubernetes.io/name=backend'''),
        ("SHOW", "One new pod in <b>ErrImagePull / ImagePullBackOff</b>, the old pods still Running; the site still answers (" + c("curl .../api/info") + ")."),
        ("SAY", "Because maxUnavailable is zero, a bad version never takes the old pods down. Now I roll back."),
        run('''kubectl rollout undo deployment/backend -n m2-project
kubectl rollout status deployment/backend -n m2-project
kubectl rollout history deployment/backend -n m2-project'''),
        run('''kubectl rollout undo deployment/backend -n m2-project --to-revision=1
kubectl rollout status deployment/backend -n m2-project
curl -s http://campus-events.127.0.0.1.nip.io/api/info; echo'''),
        ("SHOW", "First " + c("undo") + " returns to the previous revision (1.1.0); " + c("--to-revision=1") + " goes back to <b>1.0.0</b>. The history renumbers: a rollback creates a new revision."),
        ("NOTE", "kubectl warns that the rollback doesn't update the " + c("last-applied-configuration") + " annotation. That's expected: the file in Git still says 1.0.0.")],
        None, "stuck, then rolled back")
    E.step("8.4", "Pause Minikube", "Tab 1 + Tab 2", [
        ("GO", "Tab 2: Ctrl+C on " + c("minikube tunnel") + ". Watch tab: Ctrl+C."),
        run('''kubectl config set-context --current --namespace=default
minikube stop'''),
        ("NOTE", "Sections 9-11 run on EC2. " + c("minikube start") + " later brings everything back (the data too).")])

    # ------------------------------------------------------------------ section 9
    E.add(("break",), blk("14. Section 9 - K3s on an AWS EC2 instance (instead of VirtualBox)", "h1"),
          blk("K3s is a lightweight, certified Kubernetes distribution: one binary, with Traefik (Ingress), CoreDNS, "
              "a local-path storage provisioner and ServiceLB included. It runs on an Ubuntu EC2 instance here, as agreed in place of the VirtualBox VM."))
    E.step("9.1", "Launch the instance", "AWS console", [
        ("GO", c("https://eu-north-1.console.aws.amazon.com/ec2/home?region=eu-north-1#LaunchInstances:") + " (region <b>eu-north-1</b>)."),
        ("TYPE", "Name " + c("campus-events-k3s") + ". AMI <b>Ubuntu Server 24.04 LTS</b>, 64-bit (x86). Instance type <b>t3.medium</b> (2 vCPU, 4 GiB)."),
        ("CLICK", "Key pair -> <b>Create new key pair</b>: name " + c("campus-events-k3s") + ", type <b>ED25519</b>, format <b>.pem</b> -> Create (it downloads)."),
        ("CLICK", "Network settings -> Edit -> Create security group " + c("campus-events-k3s-sg") + ". Auto-assign public IP: <b>Enable</b>. Inbound rules:"),
        ("TYPE", "SSH, TCP 22, source <b>My IP</b> &nbsp;|&nbsp; HTTP, TCP 80, source <b>Anywhere</b> (0.0.0.0/0) &nbsp;|&nbsp; Custom TCP <b>6443</b>, source <b>My IP</b> (the Kubernetes API, for kubectl on your Mac)."),
        ("TYPE", "Storage: <b>20 GiB gp3</b>. -> <b>Launch instance</b>."),
        ("NOTE", "t3.medium is not free tier: about 0.045 USD per hour. Stop it when you're not recording, and terminate it after grading (section 17). Stopping and starting changes the public IP."),
        ("SHOW", "Instance <b>Running</b>, its <b>Public IPv4 address</b>.")])
    E.step("9.2", "Save the IP and the key", "Tab 1", [
        run('''mv ~/Downloads/campus-events-k3s.pem "$KEY" && chmod 400 "$KEY"
echo 'export EC2_IP=REPLACE-WITH-EC2-PUBLIC-IP' >> ~/a3.env
open -e ~/a3.env'''),
        ("TYPE", "Put the real IP in place of " + c("REPLACE-WITH-EC2-PUBLIC-IP") + ", save, close."),
        run('''source ~/a3.env
ssh -i "$KEY" ubuntu@"$EC2_IP"'''),
        ("CLICK", "Type " + c("yes") + " to trust the host key. You are now on the EC2 instance (prompt " + c("ubuntu@ip-...") + ").")])
    E.step("9.3", "Install K3s", "EC2 (ssh)", [
        run('''PUBLIC_IP=$(curl -s https://checkip.amazonaws.com); echo "$PUBLIC_IP"
curl -sfL https://get.k3s.io | sh -s - --tls-san "$PUBLIC_IP"
sudo k3s kubectl get nodes'''),
        ("NOTE", c("--tls-san") + " adds the public IP to the API server's TLS certificate, so kubectl on your Mac can connect by that IP."),
        run('''mkdir -p ~/.kube
sudo cp /etc/rancher/k3s/k3s.yaml ~/.kube/config
sudo chown "$USER": ~/.kube/config && chmod 600 ~/.kube/config
echo 'export KUBECONFIG=$HOME/.kube/config' >> ~/.bashrc && export KUBECONFIG=$HOME/.kube/config
kubectl get nodes -o wide
kubectl version
kubectl get pods -A'''),
        ("SHOW", "One node <b>Ready</b>, version " + c("v1.3x.x+k3s1") + "; system pods: coredns, traefik, local-path-provisioner, metrics-server, svclb-traefik."),
        ("SAY", "This is kubectl on the server itself, using the kubeconfig K3s wrote. Next, kubectl on my Mac.")],
        None, "node Ready")
    E.step("9.4", "Configure kubectl on the Mac for K3s", "Tab 3 (new)", [
        ("GO", "Leave the ssh session open in its tab. Open <b>Tab 3</b> (Cmd+T):"),
        run('''source ~/a3.env
ssh -i "$KEY" ubuntu@"$EC2_IP" 'cat ~/.kube/config' > ~/.kube/k3s-ec2.yaml
sed -i '' "s/127.0.0.1/$EC2_IP/" ~/.kube/k3s-ec2.yaml && chmod 600 ~/.kube/k3s-ec2.yaml
export KUBECONFIG=~/.kube/k3s-ec2.yaml
kubectl get nodes -o wide
kubectl cluster-info'''),
        ("NOTE", "In Tab 3, " + c("KUBECONFIG") + " points to K3s; Tab 1 still points to Minikube. Check with " + c("kubectl get nodes") + " whenever you're unsure which cluster a tab uses."),
        ("SAY", "Same kubectl, different cluster: the kubeconfig file decides which API server it talks to.")],
        None, "EC2 node from the Mac")
    E.step("9.5", "Deploy the same manifests on K3s", "Tab 3", [
        run('''cd "$REPO"
kubectl apply -f k8s/00-namespace.yaml
kubectl create secret generic campus-events-secrets -n m2-project \\
  --from-literal=POSTGRES_PASSWORD="$(openssl rand -hex 24)" \\
  --from-literal=JWT_SECRET="$(openssl rand -hex 32)"
kubectl apply -f k8s/
kubectl patch configmap campus-events-config -n m2-project --type merge \\
  -p '{"data":{"APP_ENV":"k3s-ec2","APP_MESSAGE":"Hello from K3s on AWS EC2"}}'
kubectl rollout restart deployment/backend -n m2-project
kubectl rollout status deployment/backend -n m2-project'''),
        run("kubectl get namespace m2-project && kubectl get deploy,svc,cm,secret,pvc,ingress -n m2-project"),
        ("SHOW", "All 7 resource types the PDF lists: Namespace, Deployments, Services, ConfigMaps, Secrets, PersistentVolumeClaims (StorageClass <b>local-path</b>), Ingress (class <b>traefik</b>)."),
        ("SAY", "The very same YAML files run unchanged on Minikube and on K3s. Only the cluster changed.")],
        None, "all Ready")
    E.step("9.6", "Test from the host machine", "Tab 3 + browser", [
        run('''curl -s http://$EC2_IP/api/health; echo
curl -s http://$EC2_IP/api/info; echo
open "http://$EC2_IP"'''),
        ("SHOW", "Browser on the Mac: the app from the EC2 public IP, About page environment <b>k3s-ec2</b>. Register, create an event."),
        ("SAY", "Traefik listens on port 80 of the instance and routes to the frontend Service by the Ingress rule.")],
        None, "app on EC2")

    # ------------------------------------------------------------------ section 10
    E.add(("break",), blk("15. Section 10 - Helm chart", "h1"))
    E.step("10.1", "Install Helm, branch feat/helm-chart", "Tab 3", [
        run('''brew install helm
helm version
git switch -c feat/helm-chart
cp -R "$SOL/myapp" .
find myapp -type f | sort'''),
        ("SHOW", "The structure the PDF asks for: " + c("Chart.yaml") + ", " + c("values.yaml") + ", " + c("charts/") + ", " + c("templates/") + " with deployment, service, ingress, configmap, secret and NOTES.txt. Plus " + c("pvc.yaml") + " (database storage) and " + c("_helpers.tpl") + " (names and labels).")])
    E.step("10.2", "Customize values.yaml", "Tab 3", [
        run('''sed -i '' "s/REPLACE-WITH-DOCKERHUB-USER/$DH/g" myapp/values.yaml
sed -i '' "s/host: campus-events.127.0.0.1.nip.io/host: $EC2_IP.nip.io/" myapp/values.yaml
sed -i '' "s/APP_ENV: helm/APP_ENV: k3s-helm/" myapp/values.yaml
git diff --no-index "$SOL/myapp/values.yaml" myapp/values.yaml'''),
        ("SHOW", "values.yaml, top to bottom: frontend and backend <b>image and tag</b>, <b>replicaCount</b>, <b>service type and port</b>, extra <b>env</b>, database storage, <b>ingress host</b>, <b>config</b> (application configuration -> ConfigMap), secrets (generated)."),
        run('''helm lint ./myapp
helm template campus-events ./myapp -n m2-project | less'''),
        ("SAY", "helm template renders the YAML locally without touching the cluster: the same kinds of objects as my handwritten manifests, now parameterized."),
        *pr("feat/helm-chart", "feat(helm): add the myapp helm chart")], "myapp/values.yaml")
    E.step("10.3", "Deploy with Helm", "Tab 3", [
        ("SAY", "First I remove the handwritten deployment, so Helm owns everything in the namespace."),
        run('''kubectl delete namespace m2-project
helm install campus-events ./myapp -n m2-project --create-namespace --wait --timeout 5m'''),
        ("SHOW", "The NOTES.txt output: URL and useful commands."),
        run('''helm list -n m2-project
kubectl get all,pvc,ingress -n m2-project
curl -s http://$EC2_IP.nip.io/api/info; echo
open "http://$EC2_IP.nip.io"'''),
        ("NOTE", "Deleting the namespace also deleted the old database volume: register again on the new deployment.")],
        "myapp/templates/deployment.yaml", "release deployed")
    E.step("10.4", "Upgrade, history, rollback with Helm", "Tab 3", [
        run('''helm upgrade campus-events ./myapp -n m2-project --reuse-values \\
  --set backend.replicaCount=4 \\
  --set-string backend.image.tag=1.1.0 --set-string frontend.image.tag=1.1.0 --wait
kubectl get deploy -n m2-project
helm history campus-events -n m2-project'''),
        ("SHOW", "4 backend replicas, footer 1.1.0, revision 2."),
        run('''helm rollback campus-events 1 -n m2-project --wait
helm history campus-events -n m2-project
helm get values campus-events -n m2-project'''),
        ("SAY", "Helm versions the whole release (images, replicas and config together), so one command rolls everything back."),
        ("NOTE", "The Secret survives upgrades: the chart reads the existing one back with " + c("lookup") + " instead of generating a new password that Postgres would reject.")],
        "myapp/templates/secret.yaml", "revision 3 = rollback to 1")

    # ------------------------------------------------------------------ section 11
    E.add(("break",), blk("16. Section 11 - GitHub Actions pipeline", "h1"),
          blk("On every push to main: lint the chart and manifests, build multi-arch images tagged " + c("sha-<commit>") +
              ", push them to Docker Hub, copy the chart to EC2 over SSH and run " + c("helm upgrade --install") +
              " there, then smoke-test the public URL. Pull requests run lint and build only."))
    E.step("11.1", "Prepare the server for the pipeline", "EC2 (ssh tab)", [
        run('''curl -fsSL https://raw.githubusercontent.com/helm/helm/main/scripts/get-helm-4 | bash
helm version
helm list -n m2-project'''),
        ("SHOW", "The server sees the same release you installed from the Mac: there is one cluster, so there is one release."),
        ("GO", "AWS console -> Security groups -> " + c("campus-events-k3s-sg") + " -> Edit inbound rules -> SSH rule source <b>Anywhere-IPv4</b> -> Save."),
        ("NOTE", "GitHub's hosted runners have no fixed IP range small enough to list, so port 22 must be reachable from anywhere. Only key authentication is enabled (no passwords) and the host key is pinned. Set it back to My IP after grading.")])
    E.step("11.2", "Secrets and variables in GitHub", "Tab 3", [
        ("OFF-CAM", "Docker Hub -> Personal access tokens -> Generate a second token " + c("github-actions") + ", <b>Read &amp; Write</b>. Copy it."),
        run('''gh secret set DOCKERHUB_TOKEN          # paste the token, Enter
gh secret set EC2_SSH_KEY < "$KEY"
ssh-keyscan -t ed25519 "$EC2_IP" 2>/dev/null | gh secret set EC2_KNOWN_HOSTS
gh variable set DOCKERHUB_USERNAME --body "$DH"
gh variable set EC2_HOST --body "$EC2_IP"
gh secret list && gh variable list'''),
        ("SHOW", "GitHub -> Settings -> Secrets and variables -> Actions: 3 secrets (values hidden), 2 variables."),
        ("SAY", "Secrets are encrypted by GitHub and masked in logs; the IP and the username are not secret, so they are plain variables.")])
    E.step("11.3", "Branch ci/github-actions: pull request run", "Tab 3", [
        run('''git switch -c ci/github-actions
mkdir -p .github && cp -R "$SOL/.github/workflows" .github/
git add -A && git commit -m "ci: build, push and deploy to k3s with github actions"
git push -u origin ci/github-actions
gh pr create --base main --fill
gh pr checks --watch'''),
        ("SHOW", "On the PR page: checks <b>Lint chart and manifests</b>, <b>Build backend</b>, <b>Build frontend</b> green; <b>Deploy</b> skipped (only main deploys)."),
        ("SAY", "The pull request is tested before it can be merged: the chart is linted, and both images must build.")],
        ".github/workflows/ci-cd.yml", "PR checks green")
    E.step("11.4", "Merge: the pipeline deploys", "Tab 3 + browser", [
        run('''gh pr merge --merge --delete-branch
git switch main && git pull --ff-only
gh run watch'''),
        ("GO", "GitHub -> <b>Actions</b> -> the run on main: the graph validate -> build (x2) -> deploy."),
        ("SHOW", "Deploy job log: the " + c("helm upgrade") + " output, " + c("helm history") + ", the pods, and the smoke test that checks that the new version answers."),
        run('''helm history campus-events -n m2-project
kubectl get pods -n m2-project
curl -s http://$EC2_IP.nip.io/api/info; echo'''),
        ("SHOW", "Docker Hub: new tags " + c("sha-xxxxxxx") + " and " + c("latest") + ". About page: version <b>sha-xxxxxxx</b>, message <i>Deployed by GitHub Actions run N</i>."),
        ("SAY", "From merge to running on Kubernetes with no manual step. The environment link on the run page opens the live app.")],
        None, "deployed by CI")
    E.step("11.5", "A code change, end to end", "Tab 1 or 3", [
        run('''git switch -c feat/new-tagline
sed -i '' 's/Reserve your seat in one click./Reserve your seat in one click. Now running on Kubernetes!/' frontend/src/pages/Home.jsx
git diff'''),
        *pr("feat/new-tagline", "feat(frontend): mention kubernetes in the home tagline")[:1],
        ("SHOW", "Checks pass on the PR -> " + c("gh pr merge --merge --delete-branch") + " -> " + c("git switch main && git pull") + " -> " + c("gh run watch") + "."),
        ("SHOW", "Refresh " + c("http://<EC2_IP>.nip.io") + ": the new tagline. A rolling update replaced the pods with zero downtime."),
        ("SAY", "Recap: a three-tier app in Git with branches and pull requests, containerized with Docker, run on Minikube with scaling, self-healing, ConfigMaps, Secrets, rolling updates and rollbacks; then on K3s in AWS, packaged with Helm, and deployed automatically by GitHub Actions. Stop recording.")],
        None, "change live")

    # ------------------------------------------------------------------ troubleshooting
    E.add(("break",), blk("17. Troubleshooting", "h1"))
    E.table([["Symptom", "Cause / fix"],
             [c("ImagePullBackOff") + " on every pod", "Wrong image name (placeholder not replaced: " + c("grep image: k8s/*.yaml") + "), the tag wasn't pushed, or the Docker Hub repository is private."],
             [c("exec format error"), "An image built for one architecture only. Use " + c("scripts/publish.sh") + " (amd64 + arm64)."],
             ["Backend " + c("Init:0/1") + " for a long time", "The database isn't Ready: " + c("kubectl describe pod -l app.kubernetes.io/name=db") + ", " + c("kubectl logs deploy/db") + ". Is the Secret there? Is the PVC Bound?"],
             ["Backend logs " + c("password authentication failed"), "The Secret changed after Postgres initialised its volume. Postgres keeps the first password: delete the PVC (data loss) or put the old password back."],
             [c("campus-events.127.0.0.1.nip.io") + " doesn't load", c("minikube tunnel") + " not running (Tab 2), or the ingress addon isn't ready: " + c("kubectl get pods -n ingress-nginx") + ". Fallback: " + c("minikube service frontend -n m2-project") + "."],
             ["nip.io doesn't resolve", "Some routers/DNS block answers pointing to private IPs. Use " + c("8.8.8.8") + " as DNS, or add " + c("127.0.0.1 campus-events.127.0.0.1.nip.io") + " to /etc/hosts."],
             ["kubectl talks to the wrong cluster", c("kubectl config current-context") + " / " + c("kubectl get nodes") + ". Tab 3 needs " + c("export KUBECONFIG=~/.kube/k3s-ec2.yaml") + "."],
             ["Mac kubectl to K3s: " + c("x509: certificate is valid for ...") , "K3s was installed without " + c("--tls-san <public IP>") + ", or the IP changed (stop/start). Rerun the install command with the current IP (it updates in place), and fetch the kubeconfig again."],
             ["Mac kubectl to K3s: timeout", "Port 6443 not open to My IP in the security group, or your IP changed (other network)."],
             ["http://EC2_IP times out", "Port 80 not open in the security group, or Traefik not running: " + c("kubectl get pods -n kube-system") + "."],
             ["CI deploy: " + c("Host key verification failed"), "EC2_KNOWN_HOSTS is empty or from an old IP: rerun the " + c("ssh-keyscan | gh secret set") + " line."],
             ["CI deploy: " + c("Permission denied (publickey)") + " / timeout", "EC2_SSH_KEY isn't the whole .pem file, or port 22 isn't open to Anywhere."],
             ["CI deploy: " + c("helm: command not found"), "Helm isn't installed on the EC2 instance (step 11.1)."],
             ["CI deploy fails with " + c("rolled back due to rollback-on-failure"), "The new pods weren't Ready in 5 min. Helm restored the previous revision; check " + c("kubectl describe pod") + " on the server."],
             ["CI push: " + c("unauthorized"), "DOCKERHUB_TOKEN lacks Write access, or DOCKERHUB_USERNAME is wrong."]],
            [62, 112])
    E.add(blk("18. Cleanup after grading", "h1"))
    E.table([["What", "How"],
             ["EC2 instance (costs money)", "EC2 -> Instances -> select -> Instance state -> <b>Terminate</b>. Then delete the security group and the key pair (EC2 -> Key pairs)."],
             ["Minikube", c("minikube delete") + " (frees the disk space)."],
             ["Docker Hub tokens", "Docker Hub -> Personal access tokens -> delete both. " + c("docker logout") + "."],
             ["GitHub", "Settings -> Secrets and variables -> Actions: delete the 3 secrets. Keep the repository (it is part of the deliverable)."],
             ["Local files", c("rm ~/.kube/k3s-ec2.yaml ~/a3.env") + "; keep or delete " + c("~/.ssh/campus-events-k3s.pem") + "."]],
            [50, 124])


def escape_b(s):
    from xml.sax.saxutils import escape
    return escape(s)
