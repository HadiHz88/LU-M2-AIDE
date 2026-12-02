# Frontend image: multi-stage build.
#   Stage 1 (build): full Node toolchain compiles React into static files.
#   Stage 2 (runtime): only nginx + those static files. No Node, no source,
#   no node_modules -> smaller image, smaller attack surface.
# Build:  docker build --build-arg APP_VERSION=1.0.0 -t campus-events-frontend ./frontend

# ---------- Stage 1: build ----------
# The output is static HTML/JS/CSS, identical for every CPU architecture, so
# this stage always runs natively ($BUILDPLATFORM), even in a multi-arch build.
FROM --platform=$BUILDPLATFORM node:22-alpine AS build
WORKDIR /app
COPY package.json package-lock.json ./
RUN npm ci
COPY . .
# Vite inlines VITE_* variables at build time: the footer shows this version.
ARG APP_VERSION=dev
ENV VITE_APP_VERSION=$APP_VERSION
RUN npm run build

# ---------- Stage 2: runtime ----------
# The "unprivileged" nginx variant runs as a non-root user, which is why it
# listens on 8080 (ports < 1024 need root). We map host port 80 -> 8080.
FROM nginxinc/nginx-unprivileged:1.30-alpine
# Base images lag behind security patches; apply them at build time
# (found with `scripts/scan.sh`). Needs root briefly, then back to nginx (101).
USER root
RUN apk upgrade --no-cache
USER 101
# A *template*: at container start the nginx entrypoint replaces ${BACKEND_URL}
# with the environment variable and writes /etc/nginx/conf.d/default.conf.
# Compose keeps the default below; Kubernetes sets it from the ConfigMap.
COPY nginx.conf.template /etc/nginx/templates/default.conf.template
ENV BACKEND_URL=http://backend:3000
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
  CMD wget -qO- http://127.0.0.1:8080/healthz || exit 1
