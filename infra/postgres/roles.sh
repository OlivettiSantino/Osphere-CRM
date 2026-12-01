#!/bin/sh
# Corre una sola vez, al crear el volumen de datos (docker-entrypoint-initdb.d).
# Crea el rol `app`, con el que se conecta la aplicación. No es dueño de las tablas ni tiene
# BYPASSRLS, así RLS se le aplica siempre (Fase 3, sección 4). Las tablas las crea el rol de las
# migraciones; los privilegios por defecto le dan a `app` acceso a lo que se cree después.
set -eu

: "${APP_DB_PASSWORD:?Falta APP_DB_PASSWORD}"

psql -v ON_ERROR_STOP=1 -v clave="$APP_DB_PASSWORD" \
    --username "$POSTGRES_USER" --dbname "$POSTGRES_DB" <<'SQL'
CREATE ROLE app LOGIN NOSUPERUSER NOCREATEDB NOCREATEROLE NOBYPASSRLS PASSWORD :'clave';
GRANT CONNECT ON DATABASE osphere_crm TO app;
GRANT USAGE ON SCHEMA public TO app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT SELECT, INSERT, UPDATE, DELETE ON TABLES TO app;
ALTER DEFAULT PRIVILEGES IN SCHEMA public
    GRANT USAGE, SELECT ON SEQUENCES TO app;
SQL
