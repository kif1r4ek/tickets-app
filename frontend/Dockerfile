# Frontend: сборка Vite + раздача статики через nginx (+ проксирование /api).

# --- Этап 1: сборка ---
FROM node:25-alpine AS build
WORKDIR /app

# Сначала манифесты — слой с npm ci кешируется, пока зависимости не менялись.
COPY package.json package-lock.json ./
RUN npm ci

COPY . .
RUN npm run build

# --- Этап 2: раздача ---
# Образ nginx-unprivileged работает от непривилегированного пользователя (uid 101)
# и слушает порт 8080 — root внутри контейнера не нужен.
FROM nginxinc/nginx-unprivileged:1.27-alpine
COPY nginx.conf /etc/nginx/conf.d/default.conf
COPY --from=build /app/dist /usr/share/nginx/html

EXPOSE 8080
