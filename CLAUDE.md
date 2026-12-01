# Osphere-CRM

Plataforma SaaS de atención con IA y CRM para negocios que venden por WhatsApp. La definición
completa está en `docs/fase-1-alcance.md` a `docs/fase-4-arquitectura-stack.md`; ante una duda de
diseño, esos documentos mandan.

## Arquitectura

Monolito modular en Python. Una sola imagen corre en dos procesos:

- `api`: webhook de Meta, API del panel y WebSockets (FastAPI + Uvicorn).
- `worker`: cola y tareas periódicas (Procrastinate).

Todo el estado vive en un PostgreSQL, que también hace de cola, de canal de tiempo real
(`LISTEN/NOTIFY`) y de registro de sesiones. No hay Redis. Caddy sirve el panel y hace de proxy.

## Stack (Fase 4, sección 1)

| Pieza | Versión |
|---|---|
| Python | 3.14.10, dependencias con uv 0.13.10 y `uv.lock` |
| FastAPI / Starlette / Uvicorn / Pydantic | 0.165.0 / 1.10.0 / 0.55.0 / 2.14.4 |
| SQLAlchemy Core / Alembic / psycopg 3 | 2.1.9 / 1.20.1 / 3.3.9 |
| PostgreSQL | 18.7 |
| Procrastinate | 3.12.0 |
| React / Vite / TanStack Query / React Router | 19.3.1 / 8.4.0 / 5.108.4 / 8.5.3 |
| Caddy | 2.11.9 |

Se usa SQLAlchemy **Core**, no el ORM. Logs con structlog, no loguru. Autenticación propia
(argon2id + sesión en base), no JWT ni `python-jose`.

## Estructura

```
servidor/                 Python: paquete osphere_crm (api y worker, una imagen)
  osphere_crm/modulos/<modulo>/
  migraciones/            Alembic
  tests/
panel/                    React + Vite (TypeScript)
infra/                    Caddy (imagen con el panel compilado) y scripts de PostgreSQL
compose.yaml              Base de todos los entornos; compose.override.yaml suma lo de desarrollo
docs/                     Fases de definición y análisis
```

## Reglas de los módulos (Fase 4, sección 3)

- **Un dueño por tabla.** Solo el módulo dueño hace `INSERT`, `UPDATE` o `DELETE` sobre ella.
- **Transacción compartida.** Los métodos que escriben reciben la conexión en transacción (`tx`)
  del llamador.
- **Dependencias hacia abajo.** Un módulo solo importa módulos de capas inferiores. import-linter lo
  verifica en CI; cada módulo nuevo se suma a su capa en `servidor/pyproject.toml` al crearse.
- **Externos por interfaz.** IA, Meta y correo se usan por `typing.Protocol`, con un adaptador real
  y uno de prueba.
- **Aislamiento por cliente.** Toda transacción de cliente sale de `nucleo.transaccion(tenant_id)`,
  que fija `app.tenant_id` para RLS. El `tenant_id` sale de la sesión o del canal, nunca del pedido.
- No se crean carpetas de módulos vacías: un módulo existe cuando tiene código.

Orden de capas: `nucleo` → {`identidad`, `uso`, `canales`, `ia`} → `clientes` → {`configuracion`,
`notificaciones`, `mensajeria`} → `crm` → `conversaciones` → `bot` → {`ingesta`, `bandeja`,
`operacion`, `evaluacion`, `privacidad`}.

## Comandos

```
cp .env.example .env                                   # primera vez, completar valores
docker compose up                                      # entorno local completo (migra al arrancar)
docker compose run --rm migraciones                    # migraciones a mano
docker compose -f compose.yaml up -d                   # como en producción: imágenes ya construidas
cd servidor && DATABASE_URL=postgresql+psycopg://app:cambiar@localhost:5432/osphere_crm uv run pytest
                                                       # tests contra el PostgreSQL del compose
cd servidor && uv run ruff check && uv run mypy . && uv run lint-imports
cd panel && npm test && npm run build
```

## Vocabulario

- Los hitos se llaman **Hito 1** (piloto en Olivetti Store), **Hito 2** (primer cliente externo) e
  **Hito 3** (CRM y planes). "H1–H16" en la Fase 3 son respuestas de Santino, no hitos.
- El código, las tablas y los comentarios van en español, como los documentos.

## Pendientes que afectan al código

- Proveedor de hosting sin definir (Fase 4, R3): no hay workflow de despliegue todavía.
- Validar que Procrastinate encole con la conexión de SQLAlchemy (Fase 4, ADR-7): primera tarea del
  núcleo.
