# Caddy con el panel compilado adentro: no hay proceso de frontend en producción (Fase 4, 8.4).
# Se construye desde la raíz del repositorio: docker build -f infra/caddy/Dockerfile .

FROM node:26.14.0-slim@sha256:0266f6c9d930c7e62881a56f737231ea23fc02b0e96703da0784a09032f71389 AS panel
WORKDIR /panel
COPY panel/package.json panel/package-lock.json ./
RUN npm ci
COPY panel ./
RUN npm run build

FROM caddy:2.11.9-alpine@sha256:003a97808e781aa9f7e75cc2f43d34d461099031faf5e20faefb9f61126836f0
COPY infra/caddy/Caddyfile /etc/caddy/Caddyfile
COPY infra/caddy/panel /etc/caddy/panel
COPY --from=panel /panel/dist /srv/panel
# Caddy necesita escribir certificados y estado en /data y /config, que son volúmenes.
RUN addgroup -S caddy && adduser -S -G caddy caddy \
    && mkdir -p /data /config && chown -R caddy:caddy /data /config
USER caddy
HEALTHCHECK --interval=10s --timeout=3s --retries=3 \
    CMD wget -q --spider http://127.0.0.1:2019/config/ || exit 1
