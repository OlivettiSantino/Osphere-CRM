# Osphere-CRM

Atención con IA y CRM para negocios que venden por WhatsApp: un bot responde, califica y deriva a
una persona, y el equipo sigue cada contacto en una bandeja y un pipeline.

## Levantar el entorno local

Requisitos: Docker con Compose.

```
cp .env.example .env
docker compose up
```

- Panel: <http://localhost>
- Salud de la API: <http://localhost/api/salud>

## Documentación

| Documento | Contenido |
|---|---|
| [`docs/fase-1-alcance.md`](docs/fase-1-alcance.md) | Alcance de la v1 e hitos |
| [`docs/fase-2-flujo-bot.md`](docs/fase-2-flujo-bot.md) | Flujo del bot, estados y derivación |
| [`docs/fase-3-modelo-datos.md`](docs/fase-3-modelo-datos.md) | Modelo de datos |
| [`docs/fase-4-arquitectura-stack.md`](docs/fase-4-arquitectura-stack.md) | Arquitectura, stack y despliegue |

Convenciones de desarrollo en [`CLAUDE.md`](CLAUDE.md).
