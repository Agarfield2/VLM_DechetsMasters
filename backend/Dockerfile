FROM php:8.3-cli
RUN apt-get update \
    && apt-get install -y --no-install-recommends libpq-dev \
    && docker-php-ext-install pdo_pgsql
WORKDIR /app
EXPOSE 8080
# Serveur integre PHP : suffisant pour le MVP et la demo (voir docs/architecture.md)
CMD ["php", "-S", "0.0.0.0:8080", "-t", "public", "public/index.php"]
