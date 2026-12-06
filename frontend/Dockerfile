
# Этап 1. Сборка приложения
FROM node:24-alpine AS builder

WORKDIR /app

# Копируем проект
COPY . .

# Устанавливаем зависимости
RUN npm ci

# Собираем приложение
RUN npm run build

# Этап 2. Запуск через Nginx
FROM nginx:alpine

COPY --from=builder /app/dist/spa /usr/share/nginx/html

EXPOSE 80

CMD ["nginx", "-g", "daemon off;"]
