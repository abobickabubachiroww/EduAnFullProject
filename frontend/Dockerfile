
# Этап 1. Сборка приложения
FROM node:24-alpine AS builder

WORKDIR /app

# Копируем весь проект, включая конфигурацию Quasar
COPY . .

# Устанавливаем зависимости и собираем приложение
RUN npm ci
RUN npm run build

# Этап 2. Запуск через Nginx
FROM nginx:alpine

COPY --from=builder /app/dist/spa /usr/share/nginx/html

# Подключаем конфигурацию Nginx
COPY nginx.conf /etc/nginx/conf.d/default.conf

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]