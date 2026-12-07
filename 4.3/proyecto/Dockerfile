# API Laravel 13: se instala PDO PostgreSQL para conectar al nodo database.
FROM php:8.4-cli

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl libpq-dev unzip libonig-dev libxml2-dev \
    && docker-php-ext-install -j"$(nproc)" mbstring dom pdo_pgsql \
    && rm -rf /var/lib/apt/lists/*

# Composer oficial, sin copiar credenciales de Composer.
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer
WORKDIR /var/www/html

# Instala dependencias desde los lockfiles para que la imagen sea reproducible.
COPY composer.json composer.lock ./
RUN composer install --no-dev --no-interaction --prefer-dist --no-progress --optimize-autoloader --no-scripts

# .dockerignore excluye .env, credenciales, vendor local y datos de desarrollo.
COPY . .

RUN mkdir -p storage/framework/cache/data storage/framework/sessions \
        storage/framework/views storage/logs bootstrap/cache \
    && chown -R www-data:www-data storage bootstrap/cache \
    && php artisan package:discover --ansi

USER www-data
EXPOSE 8000
CMD ["php", "artisan", "serve", "--host=0.0.0.0", "--port=8000"]
