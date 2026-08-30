FROM node:20-alpine AS build

WORKDIR /app

COPY package*.json ./
RUN npm ci

COPY . .

ARG VITE_API_URL=http://localhost:8000/api
ENV VITE_API_URL=$VITE_API_URL

RUN npm run build

# ── Serve with Nginx ──────────────────────────────────────────────────────────
# Imagem "unprivileged": já roda como usuário não-root (nginx, uid 101) por
# padrão, escuta em 8080 (portas <1024 exigem root) — nginx.conf/
# docker-compose.yml ajustados. USER abaixo é redundante em runtime (a
# imagem base já troca de usuário), mas explícito porque scanners estáticos
# de Dockerfile (Trivy incluso) não resolvem o USER herdado da imagem base
# sem essa diretiva presente no próprio arquivo.
FROM nginxinc/nginx-unprivileged:alpine

COPY --from=build /app/dist /usr/share/nginx/html
COPY nginx.conf /etc/nginx/conf.d/default.conf

USER nginx

EXPOSE 8080

HEALTHCHECK --interval=30s --timeout=5s --start-period=10s --retries=3 \
    CMD wget -qO- http://localhost:8080/ || exit 1

CMD ["nginx", "-g", "daemon off;"]
