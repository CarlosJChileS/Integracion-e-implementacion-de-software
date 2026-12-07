# Imagen de laboratorio para ejecutar la API Laravel en el puerto 8000.
FROM php:8.4-cli

# Instala extensiones usadas por Laravel y SQLite. Las capas temporales de apt
# no quedan en la imagen.
RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        unzip \
        libonig-dev \
        libsqlite3-dev \
        libxml2-dev \
    && docker-php-ext-install -j"$(nproc)" \
        dom \
        mbstring \
        pdo_sqlite \
    && rm -rf /var/lib/apt/lists/*

# Toma Composer de la imagen oficial; no copia credenciales de Composer.
COPY --from=composer:2 /usr/bin/composer /usr/bin/composer

WORKDIR /var/www/html

# Instala dependencias de producción en la imagen, sin necesitar vendor local.
COPY composer.json composer.lock ./
RUN composer install \
    --no-dev \
    --no-interaction \
    --prefer-dist \
    --no-progress \
    --optimize-autoloader \
    --no-scripts

# El contexto excluye .env, archivos de entorno reales y bases locales.
COPY . .

# Prepara cachés y permisos de escritura, y genera el manifiesto de paquetes.
RUN mkdir -p \
        storage/framework/cache/data \
        storage/framework/sessions \
        storage/framework/views \
        storage/logs \
        bootstrap/cache \
    && chown -R www-data:www-data storage bootstrap/cache \
    && php artisan package:discover --ansi

# Docker publica el servidor de laboratorio de Laravel en este puerto interno.
EXPOSE 8000

# Servidor integrado solo para la práctica; producción debe usar un servidor adecuado.
CMD ["php", "artisan", "serve", "--host=0.0.0.0", "--port=8000"]
