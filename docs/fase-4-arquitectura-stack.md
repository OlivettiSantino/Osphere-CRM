# Osphere-CRM · Fase 4: arquitectura y stack

Fecha: 2026-12-01 · Estado: borrador para aprobar · Base: `docs/fase-1-alcance.md`,
`docs/fase-2-flujo-bot.md` y `docs/fase-3-modelo-datos.md`

Este documento cierra la definición técnica de la v1. Con lo que dice, la Fase 6 crea el repositorio,
el entorno local y el despliegue de un "hola mundo" sin decidir nada más. No cambia el modelo de
datos: lo que la arquitectura pide de la Fase 3 está en "Cambios propuestos", al final.

Marcas de origen de los números: **[M]** medido, **[D]** documentado en fuente oficial (enlace en la
sección de fuentes), **[E]** estimado. Versiones y precios verificados el 2026-12-01. Los precios son
en USD **sin impuestos argentinos**.

**Decisiones de Santino del 2026-12-01**, ya incorporadas:

| # | Decisión |
|---|---|
| P1 | Equipo: dos personas que manejan todos los lenguajes |
| P2 | Python + FastAPI, el stack del ERP. Reemplaza la elección anterior de TypeScript + NestJS |
| P3 | ~~99,5 % en horario de atención~~ → reemplazada por P11 |
| P4 | ~~Vultr~~ → reemplazada por la decisión de hosting de abajo |
| P5 | Los impuestos los revisa el contador; no cambian el diseño |
| P6 | Respaldo diario en el piloto; archivo continuo de WAL antes del primer cliente externo |
| P7 | Sentry con un usuario gratis |
| P8 | Subdominio del dominio de Osphere |
| P9 | Los mensajes de más de 2 h (configurable) tras una caída se derivan sin respuesta del bot |
| P10 | Bandeja del piloto con refresco cada 5 s |
| Q1 | 15 h por semana por persona (30 h entre los dos; ver la sección 14) |
| Q2 | Tabla `sesiones` aprobada y aplicada en la Fase 3 (C1) |
| Q3 | El umbral de mensajes viejos es un valor de plataforma; la columna por cliente no se suma hasta que un cliente la pida |
| Q4 | El CRM y el ERP van en la misma cuenta del proveedor, en servidores separados |
| P11 | Piloto sin compromiso de disponibilidad ni franjas de guardia: alertas al teléfono y mejor esfuerzo. Antes del primer cliente externo se fija el objetivo con datos reales de caídas; punto de partida 99 % en horario de atención |
| P12 | Recorte de alcance en tres hitos (piloto, primer cliente externo, CRM y planes), sin sumar horas. Detalle en la sección 14 y en `fase-1-alcance.md` |
| Hosting | Misma cuenta que el ERP, servidores separados. **El proveedor queda pendiente** hasta que se defina dónde va el ERP; Vultr São Paulo es el candidato evaluado, no una decisión |

## 1. Resumen

Un monolito modular en Python con FastAPI, desplegado como **una sola imagen** que corre en dos
procesos: `api` (webhook de Meta, API del panel y WebSockets) y `worker` (cola y tareas por tiempo).
Todo el estado vive en **un PostgreSQL**, que también hace de cola (Procrastinate), de canal de
eventos para el tiempo real (`LISTEN/NOTIFY`) y de registro de sesiones. No hay Redis. El webhook
valida la firma, guarda el evento como trabajo en la cola dentro de una transacción y responde 200;
el worker lo traduce con el adaptador del canal y lo procesa. El bot agrupa mensajes con un trabajo
que se reprograma solo, llama a la IA por una interfaz propia y confirma el turno en una transacción
que verifica que el resultado siga vigente; el envío a Meta sale de esa misma transacción como
trabajo pendiente (bandeja de salida), así una falla no deja cambios sin mensaje ni mensaje sin
cambios. Todo corre con Docker Compose en un VPS, detrás de Caddy, que además sirve la aplicación
React; el proveedor se elige junto con el del ERP (misma cuenta, servidores separados). Reutiliza del
ERP el lenguaje, el acceso a datos, las migraciones, el esquema de despliegue y el script de
respaldo. Costo de infraestructura con los precios de referencia de Vultr São Paulo: USD 24/mes en el
piloto y USD 90/mes con 50 clientes.

| Pieza | Elección | Versión |
|---|---|---|
| Lenguaje | Python | 3.14.10 |
| Backend | FastAPI (Starlette, Uvicorn, Pydantic) | 0.165.0 (1.10.0 / 0.55.0 / 2.14.4) |
| Acceso a datos | SQLAlchemy Core + Alembic + psycopg 3 | 2.1.9 / 1.20.1 / 3.3.9 |
| Base | PostgreSQL | 18.7 |
| Cola y trabajos diferidos | Procrastinate, sobre el mismo PostgreSQL | 3.12.0 |
| Tiempo real | WebSockets de FastAPI, alimentados por `LISTEN/NOTIFY` | — |
| Frontend | React + Vite + TanStack Query + React Router | 19.3.1 / 8.4.0 / 5.108.4 / 8.5.3 |
| Autenticación | Propia: argon2id + sesión en base con cookie `httpOnly` | argon2-cffi 25.1.0 |
| IA | SDK oficial `anthropic` detrás de la interfaz `ProveedorIA` | 2.15.0 |
| Hosting | VPS con Docker Compose; proveedor pendiente, el mismo que el ERP (candidato: Vultr São Paulo) | — |
| Proxy y HTTPS | Caddy | 2.11.9 |
| Despliegue | GitHub Actions → imagen en GHCR → `docker compose` por SSH | — |
| Monitoreo | Sentry (errores y logs) + UptimeRobot + Healthchecks.io | sentry-sdk 3.0.2 |
| Respaldos | `pg_dump` diario cifrado a Backblaze B2 (script del ERP) + backups del proveedor; WAL continuo antes del primer cliente externo | wal-g 3.0.10 |
| Correo transaccional | Resend, región São Paulo | SDK 2.56.2 |

**Cómo se cumple cada requisito no funcional del alcance:**

| Requisito | Dónde se explica |
|---|---|
| Datos aislados por cliente | Sección 12, aislamiento en el código (FK compuestas, RLS con `SET LOCAL`, tests de dos clientes) |
| Firma de los webhooks verificada | Sección 12, firma del webhook; sección 4, paso 2 |
| Secretos cifrados | Sección 12, cifrado de tokens y variables de entorno |
| Logs estructurados sin datos personales | Sección 8.9 (JSON a stdout) y sección 12, datos personales en logs |
| Respaldo diario con restauración probada | Secciones 8.10 y 11, restauración semanal automática y simulacro mensual |
| p95 < 10 s después de la agrupación | Sección 10 |
| Disponibilidad: sin compromiso en el piloto; objetivo antes del primer cliente externo (partida 99 % en horario) | Sección 11 |
| Ley 25.326 | Sección 12, ubicación de los datos; C4 |
| Infraestructura < USD 100/mes | Sección 9 |
| Volumen de 50.000 conversaciones/mes | Secciones 5 (carga de la cola) y 15 |
| Evaluación fuera de producción | Sección 13 |

## 2. Diagrama de componentes

```mermaid
flowchart LR
    subgraph Externos
        META[Meta · WhatsApp Cloud API]
        CLAUDE[API de Claude]
        RESEND[Resend · São Paulo]
        B2[Backblaze B2]
        SENTRY[Sentry]
        UPTIME[UptimeRobot / Healthchecks.io]
    end

    subgraph Navegador
        WEB[Panel React · bandeja, CRM, operador]
    end

    subgraph VPS["VPS (proveedor pendiente, misma cuenta que el ERP) · Docker Compose"]
        CADDY[Caddy · HTTPS + archivos del panel]
        API[api · FastAPI + Uvicorn<br/>webhook, REST, WebSockets]
        WORKER[worker · Procrastinate<br/>trabajos y tareas periódicas]
        PG[(PostgreSQL 18<br/>datos + tablas de Procrastinate<br/>+ LISTEN/NOTIFY)]
        BACKUP[respaldo · pg_dump diario<br/>y WAL continuo]
    end

    META -- webhook firmado --> CADDY
    WEB -- HTTPS + WebSocket --> CADDY
    CADDY --> API
    API -- SQL / encola en la transacción --> PG
    PG -- NOTIFY eventos de bandeja --> API
    PG -- NOTIFY trabajo nuevo --> WORKER
    WORKER -- toma trabajos / SQL --> PG
    WORKER -- POST /messages --> META
    WORKER -- Messages API --> CLAUDE
    WORKER -- emails --> RESEND
    BACKUP -- volcado y WAL cifrados --> B2
    API -. errores .-> SENTRY
    WORKER -. errores .-> SENTRY
    UPTIME -. chequeo /salud .-> CADDY
    WORKER -. latido .-> UPTIME
    BACKUP -. latido .-> UPTIME
```

Procesos: `caddy`, `api`, `worker`, `postgres` y `respaldo`. `api` y `worker` son la misma imagen con
distinto comando. El conjunto de evaluación y las migraciones son comandos de un solo uso sobre esa
imagen (`docker compose run --rm worker …`).

## 3. Módulos del monolito

Cada módulo es un paquete de Python en `servidor/osphere_crm/modulos/<nombre>`, con su router de
FastAPI (si expone API), sus servicios, sus consultas de SQLAlchemy Core y sus tareas de
Procrastinate. Reglas:

- **Un dueño por tabla.** Solo el módulo dueño ejecuta `INSERT`, `UPDATE` o `DELETE` sobre ella. Los
  demás leen por consultas propias o llaman a un método del dueño.
- **Transacción compartida.** Los métodos que escriben reciben la conexión en transacción (`tx`) del
  llamador. Una operación que cruza módulos (por ejemplo, abrir conversación y registrar el mensaje)
  ocurre en una sola transacción.
- **Dependencias hacia abajo.** Un módulo solo importa módulos de capas inferiores. Se verifica en CI
  con un contrato de capas de import-linter 2.17.
- **Trabajos como contrato.** Un módulo puede encolar un trabajo por nombre aunque lo consuma otro;
  eso no es una dependencia de código. La tabla de la sección 5 dice quién consume cada uno.
- **Inversión de dependencias.** Los servicios externos (IA, Meta, correo) se usan por interfaces
  (`typing.Protocol`) con un adaptador real y uno de prueba.

| Capa | Módulo | Responsabilidad | Tablas que escribe | Depende de |
|---|---|---|---|---|
| 0 | `nucleo` | Pool de conexiones, transacción con `SET LOCAL app.tenant_id`, uuid v7, configuración validada al arrancar, logs, cifrado de tokens, cola (envoltorio de Procrastinate), publicación de eventos de bandeja (`pg_notify`), **auditoría** (`registrar_evento(tx, …)`) | `eventos` (única vía de escritura); tablas de Procrastinate | — |
| 1 | `identidad` | Usuarios, operadores, contraseñas, sesiones, roles, dependencias de autorización de FastAPI | `usuarios`, `operadores`, `sesiones` | nucleo |
| 1 | `uso` | Catálogo de planes y contador mensual con umbrales de 80 % y 100 % | `planes`, `uso_mensual` | nucleo |
| 1 | `canales` | Alta de canales y token cifrado, plantillas, **adaptadores** de entrada (Meta → formato interno, verificación de firma) y de salida (formato interno → Meta) para WhatsApp y chat web de prueba | `canales`, `plantillas` | nucleo |
| 1 | `ia` | Interfaz `ProveedorIA`, adaptador de Anthropic, armado del prompt con caché, precios y cálculo de costo | `precios_modelo` | nucleo |
| 2 | `clientes` | Alta del cliente, ajustes, horario de atención (¿está abierto?, próxima apertura), etapas visibles, configuración activa, cambio de plan | `clientes`, `ajustes_cliente`, `horarios_atencion`, `etapas_cliente` | nucleo, uso |
| 3 | `configuracion` | Versiones del bot, campos de calificación y opciones, etiquetas, textos de origen | `configuraciones_bot`, `campos_calificacion`, `opciones_campo`, `etiquetas`, `textos_origen` | nucleo, clientes |
| 3 | `notificaciones` | Avisos por panel y email, agrupación de emails fuera de horario, adaptador de correo | `notificaciones` | nucleo, identidad, clientes |
| 3 | `mensajeria` | **Módulo único de envío**: registra entrantes, crea salientes con clave de idempotencia, envía a Meta por el adaptador, actualiza estados de entrega | `mensajes` | nucleo, canales |
| 4 | `crm` | Contactos, leads (etapas, clasificación, cierres y reaperturas), datos de calificación, etiquetas del contacto, notas | `contactos`, `contacto_etiquetas`, `leads`, `datos_lead`, `notas` | nucleo, configuracion |
| 5 | `conversaciones` | Máquina de estados (las 16 transiciones), derivaciones, recordatorios, cierre por inactividad, tope del plan | `conversaciones`, `derivaciones` | nucleo, clientes, uso, identidad, notificaciones, mensajeria, crm |
| 6 | `bot` | Agrupación, turno, regeneración, validación y aplicación de las seis herramientas, registro del turno | `turnos`, `turno_mensajes`, `usos_herramienta` | nucleo, ia, clientes, configuracion, uso, mensajeria, crm, conversaciones |
| 7 | `ingesta` | Endpoint del webhook y trabajo que procesa cada evento de Meta | — | nucleo, canales, crm, mensajeria, conversaciones, bot |
| 7 | `bandeja` | API del panel para agentes y administradores, endpoint de WebSocket | — | nucleo, identidad, canales, notificaciones, mensajeria, crm, conversaciones |
| 7 | `operacion` (Hito 3) | API del panel del operador: alta de clientes, canales, configuración, precios | — | nucleo, identidad, uso, canales, ia, clientes, configuracion |
| 7 | `evaluacion` (Hito 3) | Casos y corridas de evaluación; comando de línea | `casos_evaluacion`, `ejecuciones_evaluacion` | nucleo, ia, configuracion, bot |
| 7 | `privacidad` (Hito 3) | Anonimización a pedido y por retención: orquesta los métodos de anonimizar de cada dueño en una transacción | — | nucleo, crm, mensajeria, conversaciones, bot |

**Sin ciclos:** cada flecha va de una capa a una capa estrictamente menor o, dentro de la capa 3,
entre módulos que no se importan entre sí. El orden topológico es nucleo → {identidad, uso, canales,
ia} → clientes → {configuracion, notificaciones, mensajeria} → crm → conversaciones → bot → {ingesta,
bandeja, operacion, evaluacion, privacidad}. El contrato de import-linter declara exactamente estas
capas y rompe el CI si alguien importa hacia arriba.

**Las 32 tablas (las 31 originales más `sesiones`) tienen un solo dueño.** Excepciones justificadas, ninguna rompe la regla de escritura:

- `eventos`: lo escriben todos los procesos, pero siempre por `nucleo.auditoria.registrar_evento(tx)`,
  en la transacción del cambio. El dueño del `INSERT` es uno solo.
- `clientes.config_bot_activa_id`: la activación la pide `configuracion`, pero el `UPDATE` lo hace
  `clientes.activar_configuracion(tx, id)`. La FK compuesta valida que la versión sea del mismo cliente.
- `uso_mensual`: suman la ingesta (conversaciones) y el bot (tokens y costo), siempre por métodos de
  `uso` (`contar_conversacion`, `sumar_turno`).
- Anonimización: toca ocho tablas, cada una por el método `anonimizar_…` de su dueño; `privacidad`
  solo orquesta.

**Quién puede trabajar en qué sin pisarse.** Una persona toma el eje del mensaje (`canales`,
`mensajeria`, `ingesta`, `ia`, `bot`) y la otra el eje del panel (`identidad`, `crm`, `bandeja`,
frontend). `conversaciones` y `nucleo` son compartidos: cambios en ellos van con revisión de la otra
persona. Los contratos entre ejes son los métodos públicos de cada módulo y los nombres de trabajos de
la sección 5; se fijan en la semana 1.

## 4. Recorrido de un mensaje

Caso base: el contacto escribe dos mensajes seguidos en una conversación en `bot`.

| # | Paso | Proceso | Módulo |
|---|---|---|---|
| 1 | Meta hace `POST /webhooks/meta`. Caddy lo pasa a `api` | api | ingesta |
| 2 | Se verifica `X-Hub-Signature-256` (HMAC-SHA256 del cuerpo crudo con el app secret, `hmac.compare_digest`). Firma inválida → 401 y log sin cuerpo | api | canales |
| 3 | En una transacción corta se encola `webhook_meta` con el cuerpo como argumento del trabajo. El trabajo **es** el evento guardado. Se responde 200 | api | ingesta, nucleo |
| 4 | El worker se despierta por `NOTIFY` al confirmar y toma el trabajo. El adaptador de WhatsApp traduce el cuerpo a eventos internos: `MensajeEntrante`, `EstadoEntrega` | worker | ingesta, canales |
| 5 | Por cada `MensajeEntrante`, en una transacción: resolver canal y cliente por `phone_number_id`, fijar `app.tenant_id`, contacto (alta o actualización de `nombre_perfil`), lead abierto o nuevo con origen, conversación abierta o nueva (con `uso.contar_conversacion` y transición 1 o 2), insertar el mensaje (un `wamid` repetido choca con el único y se ignora), actualizar `ultimo_mensaje_en` y `ultimo_entrante_en`, `pg_notify` a la bandeja | worker | crm, conversaciones, uso, mensajeria |
| 6 | Si la conversación está en `bot`: `bot.programar_lote(tx, conversacion)` encola `bot_lote` con vencimiento en `momento + agrupacion_seg` (sección 5.1). En `esperando_humano`: renueva el aviso si pasó `recordatorio_min` (transición 12). En `humano`: nada más (16) | worker | bot, conversaciones |
| 7 | Llega el segundo mensaje a los 6 s: pasos 1 a 6 otra vez. El lote ya tiene un trabajo esperando, así que no se encola otro | api, worker | — |
| 8 | A los 15 s del primer mensaje vence el trabajo. El worker verifica que la conversación siga en `bot` y que no haya entrantes más nuevos que `ahora − agrupacion_seg`. Como el segundo llegó a los 6 s, se reprograma para 15 s después de ese y termina | worker | bot |
| 9 | Al vencer otra vez, arma el lote: entrantes que no entraron en un turno confirmado. Si el más viejo supera la antigüedad máxima (2 h, P9), deriva sin IA (sección 11). Calcula `intento`. Si el lead está en `perdido`, lo reabre (H3). Crea `turnos` (`en_curso`) y `turno_mensajes` en su propia transacción. En paralelo, marca como leído y muestra "escribiendo…" en WhatsApp | worker | bot, crm, mensajeria |
| 10 | Llama a la IA con el prompt armado en el orden de caché (sección 10). Valida cada herramienta pedida contra el estado actual sin aplicarla. Si todas son válidas, el turno termina con esa respuesta; si alguna se rechaza, devuelve los resultados y vuelve a llamar (máximo dos veces más) | worker | bot, ia |
| 11 | **Confirmación** en una transacción: bloquea la fila de la conversación (`FOR UPDATE`), verifica estado `bot`, que ningún mensaje del lote haya entrado en otro turno confirmado y (desde el Hito 3) que no haya entrantes nuevos. Aplica los efectos de las herramientas, crea el saliente `pendiente` con su `clave_idempotencia`, encola `mensajeria_enviar` como respaldo, cierra el turno (`enviado`), suma tokens y costo al mes, publica a la bandeja | worker | bot, crm, conversaciones, mensajeria, uso |
| 12 | Tras el commit, el mismo worker envía a Meta (`POST /{phone_number_id}/messages`, con `biz_opaque_callback_data` = clave de idempotencia). Con el `wamid` devuelto marca `enviado`. El trabajo de respaldo, al correr, ve `enviado` y termina sin hacer nada | worker | mensajeria, canales |
| 13 | Meta entrega al teléfono y manda webhooks de estado (`delivered`, `read`). Pasos 1 a 4; el estado solo avanza | api, worker | mensajeria |

**Regeneración (Hito 3).** Si en el paso 11 aparecen entrantes nuevos y `intento < 3`, el turno se
cierra `descartado_mensaje_nuevo`, sus `usos_herramienta` quedan `descartada`, no se aplica ningún
efecto y el costo queda registrado. El mensaje nuevo ya encoló su propio `bot_lote` (paso 6), que
corre después con el lote ampliado como intento siguiente. En `intento = 3` se confirma igual y los
mensajes nuevos forman el lote siguiente.

**Hitos 1 y 2, sin regeneración.** El paso 11 no mira entrantes nuevos: confirma y envía. El mensaje
que llegó mientras el bot generaba ya encoló su `bot_lote` (paso 6); como el `lock` de la
conversación está tomado, ese trabajo espera a que termine el turno actual y después corre como un
turno normal con `intento = 1`. Para decidir si adelantar la regeneración, el turno registra en el log
cuántos entrantes llegaron mientras generaba. Activarla en el Hito 3 es agregar esa verificación al
paso 11: no cambia tablas, trabajos ni módulos.

**Respuesta descartada por un agente (Hito 2).** Si un agente toma la conversación mientras el bot
genera (transición 5), su transacción cambia el estado a `humano`. El paso 11 lo ve y cierra el turno
`descartado_agente`. Lo mismo con el tope del plan (`descartado_tope`, Hito 3). En el Hito 1 no pasa:
la bandeja mínima no toma conversaciones en `bot`.

**Derivación.** Si el bot llamó a `derivar`, en la misma confirmación del paso 11:
`conversaciones.derivar` pasa a `esperando_humano` (transición 4), crea la `derivacion` y la nota de
resumen, crea las `notificaciones` de panel y email para los agentes de guardia (email con
`programada_para` en la apertura si está cerrado) y encola el recordatorio y el aviso al administrador
(sección 5). El `responder` del mismo lote sale en el paso 12 como siempre.

```mermaid
sequenceDiagram
    autonumber
    participant M as Meta
    participant A as api
    participant DB as PostgreSQL
    participant W as worker
    participant IA as API de Claude
    participant B as Bandeja (navegador)

    M->>A: POST webhook (mensaje 1)
    A->>A: verifica firma
    A->>DB: encola webhook_meta (transacción)
    A-->>M: 200
    DB-->>W: NOTIFY trabajo nuevo
    W->>DB: contacto, lead, conversación, mensaje<br/>encola bot_lote (vence a los 15 s)
    M->>A: POST webhook (mensaje 2, a los 6 s)
    A->>DB: encola webhook_meta
    A-->>M: 200
    W->>DB: mensaje 2 (bot_lote ya está en espera)
    Note over W,DB: vence bot_lote; hay un entrante<br/>más nuevo → se reprograma
    W->>DB: vence otra vez: arma lote, turno en_curso
    W->>M: marcar leído + escribiendo…
    W->>IA: prompt (prefijo en caché) + lote
    M->>A: POST webhook (mensaje 3 mientras genera)
    A->>DB: encola webhook_meta
    W->>DB: mensaje 3, encola bot_lote nuevo
    IA-->>W: herramientas pedidas
    W->>DB: confirmación: hay entrante nuevo → turno descartado (intento 1)
    Note over W,DB: a los 15 s del mensaje 3
    W->>IA: intento 2 con el lote ampliado
    IA-->>W: responder + derivar
    W->>DB: confirmación: efectos, saliente pendiente,<br/>derivación, notificaciones, NOTIFY
    DB-->>A: NOTIFY bandeja
    A-->>B: WebSocket: conversación derivada
    W->>M: POST /messages (saliente)
    M-->>W: wamid
    W->>DB: saliente enviado
    M->>A: webhook de estado (delivered)
```

**Las 16 transiciones de la Fase 2**, con el módulo que la ejecuta y el proceso donde corre. Todas
escriben `conversaciones` por `conversaciones` y su evento por `nucleo.auditoria`.

| # | De → a | Disparador | Módulo que la inicia | Proceso | Hito |
|---|---|---|---|---|---|
| 1 | (ninguna) → `bot` | Primer mensaje, plan < 100 % | ingesta → conversaciones.abrir | worker (`webhook_meta`) | 1 |
| 2 | (ninguna) → `esperando_humano` | Primer mensaje, plan al 100 % | ingesta → conversaciones.abrir | worker (`webhook_meta`) | 3 |
| 3 | `bot` → `bot` | Lote respondido sin derivar | bot (confirmación) | worker (`bot_lote`) | 1 |
| 4 | `bot` → `esperando_humano` | `derivar`, falla de `derivar` o lote demasiado viejo | bot → conversaciones.derivar | worker (`bot_lote`) | 1 |
| 5 | `bot` → `humano` | Agente toma o escribe | bandeja → conversaciones.tomar | api | 2 |
| 6 | `bot` → `esperando_humano` | Plan al 100 % | conversaciones (`aplicar_tope`) | worker | 3 |
| 7 | `bot` → `cerrada` | 72 h sin mensajes | conversaciones (periódica) | worker | 1 |
| 8 | `bot` → `cerrada` | Agente cierra | bandeja → conversaciones.cerrar | api | 2 |
| 9 | `esperando_humano` → `humano` | Agente toma (en el piloto, su primera respuesta) | bandeja → conversaciones.tomar | api | 1 |
| 10 | `esperando_humano` → `bot` | Agente devuelve a la IA | bandeja → conversaciones.devolver | api | 2 |
| 11 | `esperando_humano` → `cerrada` | Agente cierra | bandeja → conversaciones.cerrar | api | 2 |
| 12 | `esperando_humano` → `esperando_humano` | Contacto escribe / vence recordatorio o aviso | ingesta → conversaciones / conversaciones (`recordatorio`, `aviso_admin`) | worker | 1 (estado); 2 (recordatorio y aviso) |
| 13 | `humano` → `bot` | Agente devuelve a la IA | bandeja → conversaciones.devolver | api | 2 |
| 14 | `humano` → `cerrada` | Agente cierra | bandeja → conversaciones.cerrar | api | 2 |
| 15 | `humano` → `cerrada` | 72 h sin mensajes | conversaciones (periódica) | worker | 1 |
| 16 | `humano` → `humano` | Contacto o agente escriben | ingesta → mensajeria / bandeja → mensajeria | worker / api | 1 |

## 5. Cola y trabajos diferidos

**Por qué PostgreSQL alcanza.** Al tope del alcance hay unos 1,4 millones de trabajos por mes (un
`webhook_meta` por mensaje y estado, un `bot_lote` por turno y uno de envío por saliente): unos 0,5
por segundo en promedio. Procrastinate toma trabajos con bloqueo de filas y permite encolar con la
conexión de la aplicación, **dentro de su transacción** (`configure(connection=conn)`), que es lo que
resuelve el problema de "cambios sin mensaje". Redis sumaría un servicio que operar, respaldar y
monitorear sin una necesidad que PostgreSQL no cubra a este volumen.

**Conexión compartida.** La aplicación usa SQLAlchemy Core sobre psycopg 3 asíncrono. Para encolar en
la misma transacción, `nucleo.cola` toma la conexión psycopg que hay debajo de la conexión de
SQLAlchemy (`await conn.get_raw_connection()`) y la pasa a `configure(connection=…)`. La documentación
de Procrastinate dice que no valida el tipo de conexión y que el `INSERT` corre en la transacción del
llamador; que funcione a través de SQLAlchemy se prueba con un test en la primera semana de la Fase 6.
Si no funcionara, `nucleo` usa psycopg directo para esas transacciones (SQLAlchemy Core sigue sirviendo
para armar el SQL).

Configuración común del worker: `listen_notify=True` (despierta al confirmarse un trabajo nuevo);
`fetch_job_polling_interval=0.5` (por defecto es 5 s y es lo que detecta los trabajos programados al
vencer); `update_heartbeat_interval=10` y `stalled_worker_timeout=30` (valores por defecto);
`shutdown_graceful_timeout=30`.

### 5.1 Agrupación con espera

No es una cola simple: cada mensaje nuevo corre la espera. Se diseña como **trabajo que se reprograma
solo**:

1. Tarea `bot_lote` con dos claves por conversación:
   - `queueing_lock = "lote:{conversacion_id}"`: como máximo un trabajo esperando (`todo`).
   - `lock = "conv:{conversacion_id}"` con `lock_mode="mutex"`: como máximo un trabajo corriendo.
2. Cada entrante en `bot` intenta encolar con `schedule_at = momento + agrupacion_seg`, dentro de un
   punto de guardado (`begin_nested()`). Si ya hay uno esperando, Procrastinate lanza
   `AlreadyEnqueued`, que aborta solo el punto de guardado; la transacción sigue. El trabajo que espera
   se ocupa.
3. Al vencer, el trabajo lee `max(momento)` de los entrantes sin turno. Si `max + agrupacion_seg >
   ahora`, encola uno nuevo con ese vencimiento (permitido, porque este ya está corriendo y no cuenta
   como esperando) y termina.
4. Si no, ejecuta el turno.

**Cancelación:** no se cancela nada. El trabajo, al correr, verifica que la conversación siga en `bot`;
si no, termina sin efectos. Es más simple y más seguro que cancelar, porque un cambio de estado
siempre gana.

### 5.2 Reintentos

| Tarea | Reintentos (`RetryStrategy`) | Idempotencia |
|---|---|---|
| `webhook_meta` | 5, `exponential_wait=2` | Únicos de `mensajes (canal_id, id_externo)`; estados que solo avanzan; únicos parciales de conversación y lead abiertos |
| `bot_lote` | 2, `wait=5`. La llamada a la IA tiene tope de 45 s | Confirmación con verificación (sección 6) |
| `mensajeria_enviar` | 6, `exponential_wait=3` (hasta ≈ 15 min); error 131056 de Meta (límite por usuario) espera 4^n s | Estado del saliente y `clave_idempotencia` (sección 6) |
| `notificaciones_despachar` | 5, `exponential_wait=2` | `notificaciones.clave_idempotencia` + `Idempotency-Key` de Resend |
| Periódicas | Sin reintento: la siguiente ejecución recupera | Consultas por condición, no por evento |

Un trabajo que agota sus intentos queda `failed`; una tarea periódica cada 5 min los cuenta y avisa a
Sentry si hay alguno nuevo. `mensajeria_enviar` fallido definitivo marca el saliente `fallido` con
`error_codigo`.

### 5.3 Trabajos por tiempo

| Trabajo | Cómo se programa | Cómo se cancela | Dueño |
|---|---|---|---|
| Agrupación de mensajes (Hito 1) | `bot_lote` con `schedule_at`, se reprograma solo (5.1) | Al correr verifica estado `bot` | bot |
| Recordatorio a agentes de guardia (10 min) (Hito 2) | Al derivar: `conversaciones_recordatorio` con `schedule_at` = ahora + `recordatorio_min` si está abierto, o próxima apertura + `recordatorio_min`; `queueing_lock = derivacion_id` | Al correr verifica `derivaciones.resuelta_en IS NULL` | conversaciones |
| Aviso al administrador (30 min) (Hito 2) | Igual, con `aviso_admin_min`, tarea `conversaciones_aviso_admin` | Igual | conversaciones |
| Aviso repetido si el contacto escribe en espera (Hito 2) | No es trabajo: en la ingesta, `UPDATE derivaciones SET ultimo_aviso_en = now() WHERE ultimo_aviso_en < now() − recordatorio_min` y, si actualizó, crea notificaciones | — | conversaciones |
| Derivación olvidada (24 h, repetida) (Hito 2) | Periódica cada hora, consulta 26 de la Fase 3 | La derivación resuelta deja de aparecer | conversaciones |
| Cierre de conversaciones por inactividad (72 h) (Hito 1) | Periódica cada 10 min, consulta 15 | Un mensaje nuevo actualiza `ultimo_mensaje_en` | conversaciones |
| Cierre de leads inactivos (30 días) (Hito 3) | Periódica cada hora; procesa los clientes cuya hora local es las 03:00, consulta 24 | Actividad nueva o conversación en `esperando_humano`/`humano` | crm |
| Emails (inmediatos y programados para la apertura) (Hito 1) | Periódica cada minuto: `notificaciones_despachar` toma las de email pendientes con `programada_para ≤ ahora`, las junta por usuario y manda un email con el total | Ver C2 (estado `cancelada`, opcional) | notificaciones |
| Tope del plan (transición 6) (Hito 3) | `conversaciones_aplicar_tope` encolado por quien registró `alcanzado_100_en` | No se cancela | conversaciones |
| Retención de datos personales (Hito 3) | Periódica a diario, consulta 25 | `retencion_dias` NULL la apaga | privacidad |
| Conciliación de uso (Hito 3) | Periódica a diario, 04:00 UTC | — | uso |
| Turnos colgados (Hito 1) | Periódica cada 5 min: turnos `en_curso` con más de 5 min → `error` (deriva con `falla_bot` si la conversación sigue en `bot` y el lote quedó sin responder) | — | bot |
| Trabajos trabados (worker muerto) (Hito 1) | Periódica cada minuto: `get_stalled_jobs()` y `retry_job()` (receta de la documentación de Procrastinate) | — | nucleo |
| Limpieza de trabajos terminados (Hito 1) | Periódica a diario: borra los terminados con más de 3 días (C4) | — | nucleo |
| Respaldo y prueba de restauración (Hito 1); WAL (Hito 2) | Fuera de la app: contenedor `respaldo` (sección 11) | — | infraestructura |

Las tareas periódicas usan `@app.periodic` de Procrastinate: la base garantiza que se encolen una sola
vez por período aunque haya varios workers. No se usan temporizadores en memoria.

### 5.4 Si el worker se cae a mitad de un trabajo

- **Apagado limpio (SIGTERM, por ejemplo en un despliegue):** Procrastinate deja de tomar trabajos y
  espera los activos hasta `shutdown_graceful_timeout` (30 s); Docker espera 40 s antes de matar.
- **Caída abrupta:** el worker deja de actualizar su latido. A los 30 s se considera trabado y la
  tarea periódica de trabajos trabados (cada minuto) los reintenta. Hasta entonces, el `lock` de esa
  conversación queda tomado: **la conversación espera como máximo ≈ 1,5 min**. Cada trabajo es
  idempotente:
  - `webhook_meta`: los únicos de la base absorben lo ya insertado.
  - `bot_lote` antes de confirmar: no hubo efectos externos (la IA no cambia nada afuera). El turno
    viejo queda `en_curso` y lo cierra la tarea de turnos colgados; el reintento crea otro. El costo de
    la llamada perdida no se conoce (la respuesta murió con el proceso); se ve en la consola de Anthropic.
  - `bot_lote` después de confirmar y antes de enviar: el saliente ya está `pendiente` con su trabajo de
    respaldo, que lo envía.
  - `mensajeria_enviar` después de que Meta aceptó y antes de marcar `enviado`: ver la ventana de
    duplicado en la sección 6.

## 6. Concurrencia y consistencia

**Dos workers en la misma conversación.** Tres barreras:

1. El `lock` de `bot_lote` por conversación impide que dos trabajos de la misma conversación corran a
   la vez.
2. La confirmación toma `SELECT … FROM conversaciones WHERE id = :id FOR UPDATE`: dos confirmaciones
   de la misma conversación se ejecutan una después de la otra.
3. La confirmación verifica que **ningún mensaje del lote** esté ya en `turno_mensajes` de un turno
   `enviado` o `sin_respuesta`. Si un trabajo trabado se reintentó mientras el original seguía vivo (por
   ejemplo, un worker congelado que despierta), el segundo en confirmar encuentra los mensajes
   respondidos y cierra su turno como descartado. No hay dos respuestas al mismo lote.

El orden por conversación queda garantizado porque los turnos se confirman en serie y cada uno toma
todos los entrantes sin responder, ordenados por `momento` (la hora de Meta), no por orden de llegada
del webhook. La ingesta puede procesar en paralelo webhooks de la misma conversación: inserta, no
decide.

**El agente toma la conversación mientras el bot genera.** La acción del agente es una transacción
que bloquea la misma fila, cambia el estado y registra el evento. Si llega antes que la confirmación
del bot, el bot ve `humano` y descarta (`descartado_agente`). Si llega después, el agente ya ve en la
bandeja la respuesta del bot, que salió porque estaba confirmada. No hay estado intermedio.

**Herramientas, respuesta y envío sin quedar a medias.** Meta no participa de una transacción, así
que la garantía se arma en dos partes:

- **Todo lo interno es atómico.** Efectos de las herramientas, saliente `pendiente`, derivación,
  notificaciones, cierre del turno, uso del mes, eventos y el trabajo `mensajeria_enviar` se escriben en
  **una** transacción. O queda todo o no queda nada: nunca hay cambios sin mensaje registrado ni
  mensaje registrado sin sus cambios.
- **El envío es "al menos una vez" desde la bandeja de salida.** Un saliente `pendiente` siempre tiene
  un trabajo que lo envía; se reintenta hasta `enviado` o `fallido`. El worker lo envía apenas confirma
  para no sumar latencia; el trabajo, programado 30 s después, es el respaldo.

**La ventana de duplicado.** La Cloud API no acepta clave de idempotencia. Si el proceso muere entre la
aceptación de Meta y el `UPDATE … enviado` (milisegundos), el reintento podría enviar dos veces. Para
achicarla: se manda `biz_opaque_callback_data` con la clave de idempotencia, que Meta devuelve en los
webhooks de estado; el reintento espera 30 s y, antes de enviar, consulta si ya llegó un estado con esa
clave (en ese caso completa el `wamid` y no reenvía). El riesgo residual es un duplicado si Meta tampoco
mandó el estado en 30 s; queda en logs con la clave para medirlo.

**Turno que ya se confirmó y el agente toma un instante después.** La decisión de enviar se toma al
confirmar: una vez confirmado, el mensaje sale. Volver a verificar al enviar rompería la garantía (los
efectos quedarían aplicados sin su mensaje). Ver cambio propuesto C3.

**Contadores.** `uso_mensual` se actualiza con `INSERT … ON CONFLICT DO UPDATE … RETURNING`, que es
atómico; el aviso de 80 % y el 100 % usan `UPDATE … WHERE aviso_80_en IS NULL`, así solo una
transacción los dispara (Fase 3, sección 7).

## 7. Tiempo real

**Cómo llega un mensaje nuevo a la bandeja:**

1. Toda transacción que cambia algo visible en la bandeja (mensaje nuevo, cambio de estado,
   derivación, notificación de panel) llama a `nucleo.tiempo_real.publicar(tx, evento)`, que ejecuta
   `pg_notify('bandeja', json)`. PostgreSQL entrega el `NOTIFY` **solo si la transacción confirma**: no
   hay avisos de cambios que se revirtieron.
2. El evento lleva solo identificadores: `{tipo, tenant_id, conversacion_id, mensaje_id?, usuario_id?}`.
   Nada de texto ni teléfono (el límite de carga es 8000 bytes y además no hace falta).
3. Cada proceso `api` abre al arrancar una conexión psycopg dedicada con `LISTEN bandeja` y la lee con
   `conn.notifies()`. Al recibir un evento, lo reenvía a los WebSockets abiertos de ese cliente (y del
   usuario, para avisos personales). El registro de sockets abiertos vive en memoria de cada proceso:
   es inevitable (son conexiones) y no es estado de negocio.
4. El navegador invalida la consulta correspondiente de TanStack Query y la vuelve a pedir por REST,
   con la sesión y el aislamiento de siempre. El canal en tiempo real **no transporta datos**, solo
   avisa qué refrescar.
5. Al reconectar (con espera creciente), el cliente refresca todo lo visible: si se perdieron eventos,
   no importa.

Así el worker, que no tiene conexiones de navegador, llega a la bandeja sin Redis ni un segundo
servicio. Con varios procesos `api`, cada uno escucha el mismo canal y reenvía a sus propios sockets:
no hace falta nada más.

El WebSocket se autentica con la misma cookie de sesión en el saludo. El servidor decide a qué
cliente pertenece el socket según la sesión, nunca según lo que pida el navegador.

**Piloto (P10):** la bandeja mínima del Hito 1 refresca cada 5 s con TanStack Query
(`refetchInterval`), sin WebSockets. El tiempo real entra en el Hito 2 con la bandeja
completa. Los avisos de derivación por email salen igual desde el Hito 1.

## 8. Stack

Criterios, en el orden del pedido: (1) lo que el equipo ya maneja, (2) cubrir los requisitos sin
sumar piezas, (3) costo, (4) madurez y documentación. **Equipo (P1):** dos personas que manejan todos
los lenguajes. Con eso, el criterio 1 se decide por lo que ya está construido y probado en el ERP
Osphere (`~/Escritorio/osphereerp`): Python, FastAPI, SQLAlchemy 2 + Alembic, PostgreSQL, Caddy,
Docker Compose, un flujo de despliegue en GitHub Actions, un script de respaldo con rclone cifrado y
temporizador de systemd, y un frontend React + Vite + TanStack Query con cliente generado desde el
OpenAPI.

**Qué se reutiliza del ERP:** la estructura de Compose y Caddy, el flujo de despliegue con guarda, el
script de respaldo (`scripts/backup.sh` y su temporizador), las convenciones de Alembic y pytest, la
disciplina de fijar dependencias con el motivo de cada pin, y la generación del cliente del panel
desde el OpenAPI. **Qué no:** `python-jose` (el propio ERP anota una vulnerabilidad sin corrección,
`GHSA-3qf3-8w2g-rqmx`) y la autenticación por JWT.

### 8.1 Lenguaje y framework del backend

| Opción | Equipo | Piezas | Madurez | Comentario |
|---|---|---|---|---|
| **Python 3.14.10 + FastAPI 0.165.0** | Es el stack del ERP | WebSockets incluidos (Starlette 1.10.0); servidor Uvicorn 0.55.0; validación con Pydantic 2.14.4 | Alta | Reutiliza despliegue, respaldos, convenciones y criterio de auditoría del ERP |
| TypeScript + NestJS 12.6.3 | Lo manejan, pero no hay nada construido | Módulos e inyección de dependencias incluidos | Alta | Elegido antes; descartado el 2026-12-01 (P2): pierde la reutilización del ERP |
| Python + Django | Mismo lenguaje | Admin y autenticación incluidos | Alta | Más pesado; el ERP no lo usa |

**Elegido: Python + FastAPI** (P2). Versión **3.14.10** (soporte hasta 2030-10-31). La 3.15.2 salió
en octubre de 2026 y no todas las dependencias la declaran todavía; el ERP sigue en 3.11 (soporte
hasta 2027-10-31) por un pin de Pydantic, que el CRM no hereda. Dependencias con uv 0.13.10 y
`uv.lock`, como el ERP.

### 8.2 Base de datos

| Opción | A favor | En contra |
|---|---|---|
| **PostgreSQL 18.7** | RLS, índices parciales, `INCLUDE`, `ON CONFLICT`, bloqueo de filas, `LISTEN/NOTIFY`, `uuidv7()` nativo; el ERP ya lo usa | — |
| PostgreSQL 19.0 | Lo más nuevo | Salió el 2026-11-19: una versión .0 de dos semanas para el piloto |
| MySQL 8 / MariaDB | Conocido en general | Sin RLS ni índices parciales; la Fase 3 usa ambos |

**Hipótesis confirmada: PostgreSQL**, versión **18.7**. Motivos: el modelo de la Fase 3 se apoya en
RLS, únicos parciales y FK compuestas; además la base hace de cola y de canal de tiempo real, lo que
evita dos servicios. Se pasa a 19 cuando salga la 19.2 o 19.3.

**Acceso a datos:**

| Opción | Versión | Comentario |
|---|---|---|
| **SQLAlchemy Core + Alembic + psycopg 3 (async)** | 2.1.9 / 1.20.1 / 3.3.9 | Lo mismo que el ERP salvo el driver: psycopg 3 en vez de asyncpg, porque es el que usa Procrastinate y así la app y la cola comparten la transacción. SQL explícito: `FOR UPDATE`, `ON CONFLICT`, `SET LOCAL`, CTE. Migraciones de Alembic con SQL a mano para RLS e índices parciales |
| SQLAlchemy ORM | 2.1.9 | Útil para pantallas CRUD; agrega estado de sesión que complica las transacciones del bot. Se puede usar en `operacion` si conviene |
| asyncpg directo (como el ERP) | 0.32.0 | Procrastinate no lo soporta como conector: no se podría encolar en la misma transacción |

**Elegido: SQLAlchemy Core sobre psycopg 3 asíncrono, con Alembic.** Las migraciones son archivos
versionados que se corren con un comando (12 factores, punto 12).

### 8.3 Cola y trabajos diferidos

| Opción | Piezas nuevas | Encolar en la transacción | Comentario |
|---|---|---|---|
| **Procrastinate 3.12.0** | Ninguna | Sí (`configure(connection=conn)`) | `queueing_lock` y `lock` por clave, `schedule_at`/`schedule_in`, reintentos con espera exponencial, `@app.periodic` con una sola ejecución, latido y trabajos trabados, `LISTEN/NOTIFY`, cancelación. Requiere PostgreSQL 13+ y Python 3.11+ |
| pgqueuer 2.2.0 | Ninguna | No verificado (su documentación no respondió) | Más nuevo; menos funciones verificadas |
| Celery o Dramatiq + Redis | Redis | No: hace falta una tabla de salida propia | Muy usados; suman un servicio |

**Elegida: Procrastinate.** Cumple el criterio 2 (no suma servicios) y resuelve la atomicidad entre
el cambio y el trabajo. Queda detrás de `nucleo.cola`, así que cambiarla toca un solo módulo.
Precaución documentada: un trabajo trabado retiene su `lock` hasta que la tarea de trabajos trabados lo
reintenta (sección 5.4).

### 8.4 Frontend

| Opción | Comentario |
|---|---|
| **React 19.3.1 + Vite 8.4.0 + TanStack Query 5.108.4 + React Router 8.5.3** | Lo mismo que el ERP (React 18 + Vite + TanStack Query). La bandeja es una aplicación con sesión: no necesita renderizado en servidor |
| Next.js | Renderizado en servidor innecesario; suma un proceso Node |
| HTMX con plantillas de FastAPI | Menos código de frontend, pero la bandeja en tiempo real y el pipeline piden estado en el cliente |

**Elegido: React + Vite**, en TypeScript. Se compila a archivos estáticos que sirve Caddy: no hay
proceso de frontend. Los tipos y el cliente de la API se generan desde el OpenAPI que publica FastAPI,
como en el ERP (la herramienta exacta se fija en la Fase 6; el ERP usa openapi-typescript-codegen).

### 8.5 Autenticación

| Opción | Comentario |
|---|---|
| **Propia: argon2id + sesión en base + cookie `httpOnly`** | Pocas líneas, sin tablas ajenas al modelo salvo `sesiones` (C1). Revocación inmediata al desactivar un usuario |
| JWT como el ERP (`python-jose`) | Sin revocación sin una lista en base; `python-jose` con vulnerabilidad abierta según el ERP |
| Bibliotecas de usuarios para FastAPI | Traen su propio modelo de usuario, que choca con `usuarios` y `operadores` |

**Elegida: propia.** Hash **argon2id** con argon2-cffi 25.1.0 (completa el "algoritmo en Fase 4" de
`hash_contrasena`). Sesión: token aleatorio de 32 bytes (`secrets.token_bytes`) en cookie `httpOnly`,
`Secure`, `SameSite=Lax`; en la base se guarda su hash. Duración 12 h, renovable con el uso. Detalle de
roles en la sección 12.

### 8.6 Tiempo real

| Opción | Comentario |
|---|---|
| **WebSockets nativos de FastAPI + `LISTEN/NOTIFY`** | Incluidos en Starlette; el puente con el worker es PostgreSQL. La reconexión se resuelve con un hook chico en el panel |
| python-socketio 5.18.1 | Salas y reconexión ya hechas, pero suma una biblioteca y su protocolo en los dos extremos |
| Server-Sent Events | Más simple y solo servidor → cliente; válido. WebSockets gana porque ya viene en el framework y permite crecer a acciones del agente por el mismo canal |

**Elegido: WebSockets del propio FastAPI.** No suma servicios ni bibliotecas. Ver la sección 7.

### 8.7 Hosting

Latencia medida desde la conexión de Santino en Argentina el 2026-12-01 **[M]** (tiempo de conexión
TCP, mediana de 5): Vultr Santiago 51 ms, Vultr São Paulo 60 ms, Vultr Nueva Jersey 172 ms, Hetzner
Ashburn 183 ms. `api.anthropic.com` 27 ms y `graph.facebook.com` 34 ms, porque responden desde nodos
de borde en el país; el servidor real de ambos está en EE. UU.

**Qué cambia "cercano".** Para el **bot**, poco: el recorrido es Meta → servidor → Anthropic →
servidor → Meta, y Anthropic y Meta están en EE. UU. Un servidor en EE. UU. ahorraría unos 0,3 s por
turno. Para el **panel**, sí: 60 ms contra 180 ms por pedido. Por la **Ley 25.326**, ni Brasil, ni
Chile, ni EE. UU. están en la lista de países con protección adecuada (Disposición 60/2016 y Res. AAIP
34/2019), así que la ubicación del VPS no evita las cláusulas de transferencia: el texto ya sale a
Anthropic en EE. UU.

| Opción | Plan | USD/mes | Respaldo automático | Comentario |
|---|---|---|---|---|
| **Vultr São Paulo** | 2 vCPU, 4 GB, 80 GB (piloto) / 4 vCPU, 8 GB, 160 GB (50 clientes) | 20 / 40 | +20 % | Mismo precio en todas sus regiones; tiene también Santiago para recuperarse en otra región. Precios de su API oficial (la página de precios no abrió) |
| AWS Lightsail sa-east-1 | 2 vCPU, 4 GB / 2 vCPU, 8 GB | 24 / 44 | Instantáneas a USD 0,05/GB | Infraestructura de AWS; en São Paulo trae la mitad de transferencia |
| Akamai/Linode São Paulo | 2 vCPU, 4 GB / 4 vCPU, 8 GB | 33,60 / 67,20 | USD 5 / 10 | 40 % más caro en São Paulo |
| Hetzner Ashburn (la guía del ERP) | — | — | — | Sin región en Sudamérica; 183 ms desde Argentina. Su precio en Ashburn no se pudo confirmar |
| BAEHOST Buenos Aires | 4 vCPU, 16 GB | ARS 40.560 | Sin precio publicado | Datos en el país; proveedor chico, sin almacenamiento de objetos ni región de respaldo |
| DigitalOcean | — | — | — | Sin región en Sudamérica |
| Oracle Always Free | 2 OCPU, 12 GB | 0 | — | Oracle puede reclamar instancias con poco uso; sin acuerdo de servicio |

**Decisión: misma cuenta que el ERP, servidores separados. El proveedor queda pendiente** hasta que
se defina dónde va el ERP. Una sola cuenta da una factura y un panel; servidores separados evitan que
una caída o un pico de uno afecte al otro. **Vultr São Paulo es el candidato evaluado**, no una
decisión: es el más barato con región cercana y deja Santiago como segunda región. La guía del ERP
(`docs/DEPLOY.md`) recomienda Hetzner Ashburn, que no tiene región en Sudamérica. Lo que el CRM
necesita de cualquier proveedor: VPS que no duerma, 2 vCPU y 4 GB para el piloto ampliables a 4 vCPU
y 8 GB antes del primer cliente externo sin migrar, backups automáticos y una segunda región para
restaurar. Los costos de la sección 9 usan los precios de Vultr como referencia.

**Base administrada:** descartada para la v1. Una base administrada en São Paulo suma entre USD 15 y
60 al mes y otra pieza; a este volumen PostgreSQL en el mismo VPS alcanza. Es lo primero que se separa
si el volumen crece (sección 15).

**Dominio (P8):** un subdominio del dominio de Osphere para el panel y el webhook (por ejemplo
`crm.` y `crm-staging.`), con certificados de Caddy.

### 8.8 Despliegue

| Opción | Comentario |
|---|---|
| **GitHub Actions → GHCR → `docker compose` por SSH** | Imagen construida una vez en CI (12 factores, punto 5); mismo esquema que el flujo `deploy.yml` del ERP |
| Coolify / Dokku en el VPS | Interfaz cómoda, pero es otra pieza que mantener en el mismo servidor |
| Kubernetes | Sobredimensionado para un VPS |

**Elegido: GitHub Actions + GHCR + Compose.** Detalle en la sección 13. El límite de almacenamiento de
paquetes privados del plan gratis de GitHub no se verificó: se conservan las últimas 10 imágenes.

### 8.9 Monitoreo

| Necesidad | Opción elegida | Alternativas | Costo |
|---|---|---|---|
| Errores y logs | **Sentry Developer** (5.000 errores/mes, 5 GB de logs, 30 días, 1 usuario, P7). sentry-sdk 3.0.2 | Grafana Cloud gratis (50 GB de logs, 14 días); Better Stack (3 GB, 3 días) | 0 |
| Disponibilidad externa | **UptimeRobot gratis** (50 monitores, cada 5 min, uso comercial permitido) con su app para alertas en el teléfono (P3) | Better Stack Uptime (10 monitores) | 0 |
| Latidos (worker, respaldo, WAL, prueba de restauración) | **Healthchecks.io Hobbyist** (20 chequeos) | Latidos de Better Stack | 0 |

Los logs salen por stdout en JSON con structlog 26.1.0, que permite atar `tenant_id`,
`conversacion_id` y `turno_id` al contexto de cada pedido o trabajo. El ERP usa loguru; para un
sistema con trabajos concurrentes conviene structlog por el contexto por tarea. Las métricas mínimas
(p95 de turno, trabajos en cola, edad del trabajo más viejo, saliente pendiente más viejo) se calculan
desde la base y se exponen en `/salud/detalle` para UptimeRobot y el panel del operador.

### 8.10 Respaldos

| Etapa | Mecanismo | Pérdida máxima |
|---|---|---|
| **Piloto (P6)** | `pg_dump` diario con el script del ERP: rclone con capa `crypt` hacia Backblaze B2, temporizador de systemd, latido a Healthchecks, bloqueo de objetos en el bucket. Más backups automáticos del proveedor | 1 día |
| **Antes del primer cliente externo (P6)** | Se suma archivo continuo de WAL con **wal-g 3.0.10** hacia B2 (cifrado), con un respaldo base semanal | Minutos |
| Alternativa a wal-g | pgBackRest 2.60.1: más completo y más configuración | — |

B2: los primeros 10 GB gratis y USD 6,95 por TB-mes; egreso gratis hasta 3 veces lo almacenado.
Retención de volcados: 14 diarios y 6 mensuales; WAL: 14 días. La región de B2 se elige al crear la
cuenta; conviene la de la UE, que es país adecuado para la Ley 25.326 (región **sin verificar**).
Cloudflare R2 (USD 0,015/GB, 10 GB gratis) es la alternativa, también prevista en el script del ERP.
La clave de cifrado de tokens (`CLAVES_TOKENS`) no va en el respaldo: se guarda aparte, en el gestor de
contraseñas del equipo, igual que el ERP hace con su clave de certificados.

### 8.11 Correo transaccional

| Opción | Gratis | Plan pago | Región | Idempotencia |
|---|---|---|---|---|
| **Resend** | 3.000/mes, 100/día | Pro USD 20: 50.000/mes | **São Paulo (sa-east-1)**, EE. UU., Irlanda, Tokio | `Idempotency-Key`, 24 h |
| Postmark | 100/mes | USD 15: 10.000 | EE. UU. | No |
| Amazon SES | Créditos iniciales | USD 0,10 por 1.000 | Región a elegir | No; rebotes por SNS (otra pieza) |
| Brevo | 300/día | Starter USD 9 (cifra a confirmar) | Sin verificar | No verificado |

**Elegido: Resend**, por la región São Paulo y la clave de idempotencia; SDK de Python 2.56.2. Piloto
en el plan gratis; Pro desde el Hito 2. Volumen estimado con 50 clientes **[E]**: unas 12.500
derivaciones por mes (25 % de las conversaciones) × 1,5 agentes de guardia + recordatorios ≈ 25.000
emails. Los emails no llevan datos del contacto: dicen "Tenés una derivación nueva en {negocio}" con
el enlace al panel.

### 8.12 Herramientas de desarrollo

Backend: pytest 9.2.0 (unitarias e integración contra PostgreSQL real en Docker), httpx 0.29.0
(cliente de Meta y tests de la API), ruff 0.17.6, mypy 2.4.1, import-linter 2.17. Frontend: Vitest
5.1.2 y Playwright 1.65.1 para el recorrido de la bandeja. Mailpit en el entorno local para ver los
emails. Cifrado con `cryptography` 50.0.2 (AES-GCM). La imagen base de Python se fija por versión
exacta y digest en la Fase 6.

## 9. Costos de infraestructura

Mensuales, en USD, sin impuestos. La IA y las plantillas de Meta las paga el cliente y no entran. El
proveedor está pendiente (sección 8.7): los precios de VPS son los de Vultr São Paulo, como
referencia.

| Servicio | Piloto (Hito 1) | 50 clientes (Hito 3) | Fuente |
|---|---|---|---|
| VPS producción (referencia Vultr São Paulo) | 2 vCPU / 4 GB: 20 | 4 vCPU / 8 GB: 40 | API de Vultr `/v2/plans` |
| Backups automáticos del VPS (+20 %) | 4 | 8 | Vultr, citado en búsqueda (página de precios no abrió) |
| VPS de pruebas (staging, Hito 3) | — | 2 vCPU / 4 GB: 20 | API de Vultr |
| Backblaze B2 (volcados y WAL) | 0 (< 10 GB) | ≈ 2 (≈ 60 GB) **[E]** | backblaze.com/cloud-storage/pricing |
| Resend | 0 (Free) | 20 (Pro) | resend.com/pricing |
| Sentry | 0 (Developer) | 0 (Developer) | sentry.io/pricing |
| UptimeRobot | 0 | 0 | uptimerobot.com/pricing |
| Healthchecks.io | 0 | 0 | healthchecks.io/pricing |
| GitHub (repo, Actions, GHCR) | 0 (supuesto) | 0 (supuesto) | Sin verificar |
| Dominio y DNS | Subdominio del de Osphere | Igual | — |
| **Total** | **24** | **90** | |

- **Impuestos (P5):** con IVA 21 %, piloto USD 29 y 50 clientes USD 109. Lo define el contador; no
  cambia el diseño.
- **Primer cliente externo (Hito 2):** VPS de 4 vCPU / 8 GB con backups (48), Resend Pro (20) y B2
  (≈ 1): unos USD 69, sin entorno de pruebas.
- Si más adelante hace falta Sentry para las dos personas (Team, USD 29 mensual), el escenario de 50
  clientes pasa a USD 119; para quedar bajo el tope se apaga el VPS de pruebas cuando no se usa.

## 10. Presupuesto de latencia

Intervalo medido: desde el cierre del lote (vencimiento de `bot_lote`, `turnos.iniciado_en`) hasta
que Meta acepta el saliente. No incluye la agrupación ni la entrega de Meta al teléfono.

| Paso | p95 | Origen |
|---|---|---|
| 1. Demora en tomar el trabajo vencido (sondeo cada 0,5 s) | 0,5 s | **[D]** Procrastinate sondea con `fetch_job_polling_interval` (5 s por defecto); el valor de 0,5 s es configuración **[E]** |
| 2. Leer contexto: lead, datos, etiquetas, notas, historial (≈ 6 consultas locales) | 0,05 s | **[E]** |
| 3. Marcar leído + "escribiendo…" | 0 (en paralelo) | — |
| 4. Llamada a la IA: primer token + ≈ 300 tokens de salida + razonamiento con esfuerzo bajo | 5,0 s | **[E]**. Red al borde de Anthropic: 27 ms **[M]** |
| 5. Segunda llamada cuando una herramienta se rechaza (supuesto: 10 % de los turnos) | +1,5 s sobre el p95 | **[E]** |
| 6. Confirmación (una transacción) | 0,05 s | **[E]** |
| 7. `POST /messages` a Meta | 1,0 s | **[E]**: Meta no documenta latencia. Red al borde: 34 ms **[M]** |
| **Suma conservadora del p95** | **≈ 8,1 s** | Margen ≈ 1,9 s contra 10 s |

El cambio de lenguaje no mueve estos números: el tiempo es casi todo espera de red, y el worker es
asíncrono.

**Regeneración (Hito 3).** No suma al intervalo medido: un turno descartado termina antes de que
cierre el lote ampliado, que espera 15 s desde el último mensaje. Sí multiplica el costo: hasta 3
llamadas por lote, todas registradas en `turnos`. Solo agrega espera si la IA tarda más que la
agrupación (más de 15 s), porque el lote siguiente espera el `lock` del activo. **En los Hitos 1 y 2**
no hay descarte: cada lote cuesta una llamada (o dos si se rechaza una herramienta), y el mensaje que
llega mientras el bot genera se responde en el turno siguiente, con la misma latencia medida.

**Lo que hace falta para sostener el número:**

- **Una sola llamada a la IA por turno** en el caso normal: el bot pide todas las herramientas en una
  respuesta y la plataforma no devuelve resultados si todas son válidas. Es la decisión que más pesa
  en el p95 (ADR-8).
- **Caché de prompt.** Valores vigentes **[D]**: prefijo mínimo de 512 tokens en Haiku 5.5, Sonnet 5.5
  y Opus 5.5; duración de 5 min por defecto o 1 h; escritura 1,25× (5 min) o 2× (1 h); lectura 0,1× en
  Haiku 5.5 y 0,05× en Sonnet 5.5; hasta 4 puntos de corte; orden del prefijo: herramientas → sistema
  → mensajes. El prompt se arma así:
  1. Herramientas: las seis definiciones fijas de la plataforma, en orden fijo y con JSON estable.
  2. Sistema, bloque 1: reglas de la plataforma, iguales para todos los clientes. **Corte 1.** Se
     comparte entre clientes del mismo modelo.
  3. Sistema, bloque 2: prompt y conocimiento de la versión de configuración. **Corte 2.**
  4. Mensaje 1: historial de la conversación hasta el lote anterior, con formato determinista. Entre
     turnos solo crece al final. **Corte 3.**
  5. Mensaje 2, sin caché: estado del lead, datos registrados, etiquetas, notas recientes, hora local,
     si está abierto, y el lote nuevo.

  La hora y todo lo que cambia en cada turno van **después** del último corte: una hora en el bloque de
  sistema invalidaría la caché en cada llamada. Con la duración de 5 min, la caché se mantiene en
  conversaciones activas (los turnos de una conversación están a menos de 5 min); el bloque 1 se
  mantiene tibio entre clientes. Si `tokens_cache_lectura / entrada total` de un cliente queda bajo el
  50 %, se pasa ese cliente a 1 h.
- **Medir antes del piloto.** Los pasos 4, 5 y 7 son estimados. Una prueba con 100 turnos reales
  contra Haiku 5.5 y Sonnet 5.5 da el p95 medido (está en la tarea "pruebas de integración y medición
  de latencia" del Hito 1). Si el paso 4 supera 7 s, se baja el esfuerzo o se usa Haiku como modelo por
  defecto. Hasta que exista el panel del operador (Hito 3), el p95 de los últimos 7 días sale de una
  consulta sobre `turnos` y el log de envío (ver C5).

## 11. Disponibilidad y fallas

**Objetivo (P11).**

- **Hito 1 (piloto):** sin compromiso de disponibilidad ni franjas de guardia, porque el único
  cliente es Osphere. Alertas al teléfono y mejor esfuerzo. El piloto **registra cada caída**
  (inicio, fin, causa y si fue en horario de atención) desde el día 1: UptimeRobot guarda el
  historial y cada caída se anota con su causa.
- **Antes del Hito 2:** se fija el objetivo con esos datos. Punto de partida: **99 % mensual dentro
  del horario de atención**. Con un horario típico de 10 h por día, 6 días por semana (unas 260 h por
  mes) son **2 h 36 min** de caída en horario por mes. Con ese objetivo se decide también quién
  atiende las alertas en cada franja.
- Fuera de horario, siempre mejor esfuerzo.

| Falla | Qué pasa | Cómo se entera alguien | Cómo se recupera |
|---|---|---|---|
| Proceso `api` o `worker` cae | Docker lo reinicia (`restart: unless-stopped`, chequeo de salud) en segundos. Meta reintenta los webhooks no confirmados. Los trabajos del worker muerto se retoman en ≈ 1,5 min (5.4) | Sentry (error), Healthchecks (falta el latido del worker cada minuto) | Automático |
| VPS cae o se pierde | Todo cae. Meta reintenta webhooks: los documentos oficiales dicen 36 h en una página y 7 días en otra; los mensajes llegan tarde, no se pierden | UptimeRobot en 5 min, push al teléfono y email | Reinicio desde el panel del proveedor. Si se perdió: VPS nuevo desde el backup del proveedor o, si eso falla, desde B2 (volcado + WAL desde el Hito 2) en la región principal o la secundaria con el procedimiento escrito. Objetivo desde el Hito 2: 1 h en horario |
| PostgreSQL cae o se corrompe | `api` responde 503 al webhook (Meta reintenta); el worker no toma trabajos | `/salud` falla → UptimeRobot; Sentry | Reinicio. Corrupción: restaurar; en el piloto se pierde hasta un día, con WAL minutos (P6). Se reaplican las anonimizaciones posteriores (Fase 3, sección 9) |
| Cola atascada (trabajos vencidos sin tomar) | Las respuestas se demoran | `/salud/detalle` reporta la edad del trabajo más viejo; UptimeRobot busca la palabra "ok" | Reinicio del worker; los trabajos se retoman |
| Meta no responde o devuelve 5xx | Los salientes quedan `pendiente` y se reintentan hasta ≈ 15 min entre intentos | Sentry por la tasa de errores; métrica de saliente pendiente más viejo | Automático. El agente ve "pendiente" en la bandeja |
| Meta deja de mandar webhooks (token o suscripción vencidos) | No entran mensajes | Alerta si un canal activo no recibe ningún webhook en 6 h en horario de atención (periódica) | Operador revisa la app de Meta |
| API de Claude cae, limita (429) o rechaza (`refusal`) | El SDK reintenta 2 veces. Si falla, el turno termina `error` y la conversación pasa a `esperando_humano` con `falla_bot`: el contacto lo atiende una persona | Sentry; tasa de `falla_bot` en el panel del operador | Automático para el contacto. Si dura, el operador cambia de modelo en la configuración (interfaz `ProveedorIA`) |
| Resend cae | Los emails quedan `pendiente` y se reintentan. El aviso en el panel no depende del email | Sentry; edad de la notificación pendiente más vieja | Automático |
| Webhooks acumulados tras una caída larga (P9) | Al volver, entran mensajes de horas atrás | Log y conteo de derivaciones por antigüedad | Si el entrante más viejo del lote tiene más de `LOTE_ANTIGUEDAD_MAX_MIN` (120 por defecto), el bot no responde: deriva con `falla_bot` y avisa a los agentes. Ver C8 (aplicado); valor de plataforma (Q3) |

**¿Es alcanzable el 99 % en horario?** Probablemente sí, con: (a) UptimeRobot con notificación push al
teléfono de las dos personas (desde el Hito 1); (b) en horario de atención, alguien responde una alerta
en menos de 1 h. Con 15 h semanales cada una, eso es **estar ubicable**, no trabajar: el horario de un
cliente (unas 60 h semanales) supera las horas del equipo, así que el reparto de franjas se acuerda
antes del Hito 2; (c) el procedimiento de recuperación escrito y probado. Los reinicios y despliegues
suman minutos por mes; una caída del proveedor en horario que se resuelve en 1 h deja margen para otra.
Los datos de caídas del piloto confirman o corrigen esta cuenta.

**Restauración probada.** Todos los domingos el contenedor `respaldo` restaura el último volcado en
un PostgreSQL temporal, corre las migraciones pendientes y verifica conteos de tablas y la última
fecha de `mensajes`. Si pasa, manda un latido a Healthchecks; si no, alerta. Una vez por mes se hace el
simulacro completo a mano (VPS nuevo en la región secundaria desde B2) y se anota el tiempo; el primero
es parte del Hito 2. Con WAL activo, el simulacro restaura a un momento puntual.

## 12. Seguridad

**Firma del webhook.** El endpoint lee el cuerpo crudo (`await request.body()`) antes de parsearlo,
calcula HMAC-SHA256 con `META_APP_SECRET` y lo compara con `X-Hub-Signature-256` usando
`hmac.compare_digest`. Sin firma válida no se encola nada. El `GET` de verificación compara el
`hub.verify_token` con `META_VERIFY_TOKEN`. Ambos son variables de entorno (Fase 3, sección 10).

**Cifrado de tokens de Meta.** AES-256-GCM (`cryptography`, `AESGCM`) con nonce aleatorio de 12 bytes
por token. Las claves viven en `CLAVES_TOKENS` (JSON `{ "1": "<base64 32 bytes>" }`) y la activa en
`CLAVE_TOKENS_ACTIVA`. Para rotar: se agrega la versión 2, se marca activa y un comando reescribe
`token_cifrado` y `token_clave_version`; luego se quita la 1. El token descifrado solo existe en
memoria de `mensajeria`, nunca se loguea ni sale por la API. No hay gestor de secretos aparte: el
`.env` del VPS tiene permisos `600` y dueño el usuario de despliegue; en CI van como secretos de GitHub.
La app no arranca si falta una variable obligatoria (pydantic-settings 2.16.3 valida al inicio).

**Aislamiento por cliente en el código.** Las tres barreras de la Fase 3:

1. FK compuestas en la base.
2. RLS: la aplicación se conecta con el rol `app` (sin `BYPASSRLS`). `nucleo.transaccion(tenant_id)`
   es un administrador de contexto asíncrono que abre la transacción y ejecuta
   `SELECT set_config('app.tenant_id', :t, true)` antes de todo; no hay otra forma de obtener una
   transacción de cliente. El `tenant_id` sale de la sesión (panel) o del canal resuelto (webhook),
   nunca de un parámetro del pedido.
3. Los métodos de los módulos reciben el `tenant_id` explícito. Un test de integración crea dos clientes
   y recorre todos los endpoints y consultas verificando que nada cruza.

Accesos sin cliente fijado, con el rol `plataforma` y por funciones acotadas: resolver el canal en el
webhook, las tareas periódicas que recorren clientes y el panel del operador. Las tablas de
Procrastinate tienen permisos solo para la cola.

**Sesiones y roles.** Sesión en base (C1) con cookie `httpOnly`, `Secure`, `SameSite=Lax`. Los pedidos
que cambian algo exigen además el encabezado `Origin` del panel. Roles, aplicados con dependencias de
FastAPI en cada router:

| Rol | Ve | Puede |
|---|---|---|
| `operador` | Todos los clientes (rol `plataforma`) | Alta de clientes, canales, plantillas, configuración, precios, casos de evaluación |
| `admin_cliente` | Su cliente | Todo lo del agente + configuración del bot, horarios, agentes de guardia, anonimizar |
| `agente` | Su cliente | Bandeja, CRM, notas, etiquetas |

Contraseñas: argon2id con los parámetros por defecto de argon2-cffi, mínimo 12 caracteres. Intentos de
ingreso limitados por IP y por email con un contador en memoria del proceso: es estado blando que se
puede perder sin daño, aceptado mientras haya una sola instancia de `api`.

**Datos personales en logs.** Un procesador de structlog borra las claves `texto`, `telefono`,
`nombre`, `email`, `authorization`, `cookie` y los cuerpos de pedidos. Los logs llevan solo IDs
(`tenant_id`, `conversacion_id`, `mensaje_id`, `turno_id`). Sentry con `send_default_pii=False` y un
`before_send` que borra cuerpos y encabezados. El cuerpo del webhook nunca se loguea; vive en el
trabajo de Procrastinate, que se borra a los 3 días (C4).

**Ubicación de los datos (Ley 25.326).**

| Servicio | Qué datos | Región | ¿País adecuado? |
|---|---|---|---|
| Proveedor del VPS, pendiente (VPS, base, backups del VPS) | Todos | Candidato: São Paulo, Brasil | No → cláusulas (igual con Hetzner Ashburn, EE. UU.) |
| Backblaze B2 | Volcados y WAL cifrados con rclone `crypt` / wal-g (la clave no está en B2) | UE (a verificar al crear la cuenta) | Sí, si es UE |
| Anthropic | Prompt, datos del lead, últimos mensajes | EE. UU. (inferencia global por defecto) | No → cláusulas |
| Meta | Mensajes (es el canal) | Global | No → contrato del cliente con Meta |
| Resend | Email y nombre de agentes; sin datos de contactos | São Paulo | No → cláusulas |
| Sentry | Errores sin datos personales | Región a elegir al crear la cuenta; conviene UE | Sí, si es UE |
| UptimeRobot, Healthchecks.io | Ninguno | — | — |

La consulta legal (alcance y Fase 3, H15) tiene que sumar: los trabajos de Procrastinate con el cuerpo
del webhook (3 días), la retención de volcados y WAL y los proveedores de esta tabla.

## 13. Entornos y despliegue

**Repositorio.** Uno solo:

```
servidor/          Python: paquete osphere_crm (api y worker, una imagen), pyproject.toml + uv.lock
  osphere_crm/modulos/<modulo>/
  migraciones/     Alembic
  tests/
panel/             React + Vite (TypeScript), cliente generado desde el OpenAPI
infra/             compose, Caddyfile, scripts de respaldo y WAL
```

| Entorno | Dónde | Datos | Meta | IA |
|---|---|---|---|---|
| Desarrollo | `docker compose up`: postgres, `api` con `uvicorn --reload`, `worker`, Vite, Mailpit | Semillas sintéticas | Fixtures firmadas y número de prueba de Meta por túnel | Clave de desarrollo con tope de gasto |
| Pruebas automáticas | GitHub Actions con PostgreSQL 18.7 de servicio | Creados por cada test | Adaptador falso | Proveedor falso |
| Staging (Hito 3) | VPS de pruebas, mismo compose que producción, `crm-staging.` | Sintéticos + casos de evaluación anonimizados | Número de prueba de Meta | Clave de staging |
| Producción | VPS del proveedor pendiente, `crm.` | Reales | Números de los clientes | Clave de producción |

**Hitos 1 y 2, sin staging:** lo que en la v1 completa se prueba en staging se prueba en local
(fixtures firmadas, `web_prueba` y el número de prueba de Meta por túnel) antes de desplegar.

Mismas versiones de PostgreSQL, Python y Caddy en todos (12 factores, punto 10).

**Cómo se despliega:**

1. PR → CI: ruff, mypy, contrato de capas de import-linter, pytest (unitarias e integración), build del
   panel. Todo verde para fusionar a `main`.
2. Fusión → CI construye las imágenes una vez (servidor; Caddy con el panel compilado), las etiqueta
   con el SHA y las sube a GHCR.
3. Despliegue automático a staging (Hito 3): por SSH, `docker compose pull`, migraciones
   (`docker compose run --rm worker alembic upgrade head`) y `docker compose up -d`.
4. Prueba de humo en staging (Hito 3): salud, ingreso, webhook firmado de prueba.
5. Aprobación manual (entorno protegido de GitHub) → mismo procedimiento en producción con la misma
   imagen. **En los Hitos 1 y 2** se salta del paso 2 al 5, y la prueba de humo corre contra
   producción después de desplegar.

Los reinicios cortan unos segundos el webhook; Meta reintenta, no se pierde nada.

**Cómo se vuelve atrás.** `IMAGEN=<sha anterior> docker compose up -d`. Para que funcione, las
migraciones son **expandir y luego contraer**: una columna se agrega en una versión y la vieja se
borra recién en la siguiente, así la versión anterior corre contra el esquema nuevo. No se corren
migraciones hacia atrás en producción. Si una migración rompió datos, se restaura el respaldo.

**El webhook de Meta en desarrollo.** Tres niveles:

1. **Sin Meta (lo diario):** fixtures JSON de webhooks reales anonimizados en `servidor/tests/fixtures`
   y un script que las firma con el app secret de desarrollo y las manda a `localhost`. Cubre texto,
   audio, sticker, estados y duplicados.
2. **Chat web de prueba:** el canal `web_prueba` permite conversar con el bot sin WhatsApp.
3. **Con Meta real:** app de Meta de desarrollo con su número de prueba, webhook apuntado a un túnel.
   ngrok gratis da un dominio de desarrollo (si es fijo no se verificó); la alternativa es un túnel
   rápido de cloudflared 2026.11.2, con URL nueva en cada arranque, que un script registra en la
   suscripción de la app.

**Cómo se corre el conjunto de evaluación.**

- **Hitos 1 y 2:** los casos se arman con conversaciones del piloto y se guardan como archivos JSON
  anonimizados **fuera del repositorio y de la base** (por ejemplo en el gestor de archivos privado
  del equipo; son conversaciones reales). Un script local los corre con `bot.MotorTurno` y el
  aplicador de efectos en memoria contra una versión de configuración y un modelo, y escribe el
  resultado en un archivo. No toca producción.
- **Hito 3:** pasa a las tablas `casos_evaluacion` y `ejecuciones_evaluacion`; los archivos se
  importan con `cli casos importar`. El comando:

```
docker compose run --rm worker python -m osphere_crm.cli evaluar --config <config_bot_id> --modelo claude-haiku-5-5 [--casos activos]
```

- Usa el mismo motor del bot (`bot.MotorTurno`) con un **aplicador de efectos en memoria**: las
  herramientas se validan y aplican sobre una copia del estado del caso, nada se escribe en `leads`
  ni se envía a Meta. El motor depende de la interfaz `AplicadorEfectos`, no de la base.
- Corre en **staging**. Los casos se pasan de producción con `cli casos exportar` / `importar` (ya
  están anonimizados).
- Usa una clave de Anthropic de un espacio de trabajo propio de evaluación: su gasto y sus límites no
  se mezclan con producción. Guarda `ejecuciones_evaluacion` con costo, y un resumen por corrida.
- Opción para el Hito 3: modo `--lote` con la Message Batches API (50 % de descuento) para comparar
  modelos con muchas corridas.

## 14. Plan por hito

Recorte del 2026-12-01 (P12): tres hitos. Las horas, las semanas y el punto de control de la semana 3
están en `fase-1-alcance.md`, sección "Plazo e hitos". Resumen, todo **[E]** salvo las 30 h semanales:

| Hito | Horas con margen | Semanas de calendario (30 h) | Termina en la semana |
|---|---|---|---|
| Hito 1 · Piloto en Olivetti Store | 462 | 15,4 | 16 |
| Hito 2 · Primer cliente externo | 126 | 4,2 | 20 |
| Hito 3 · CRM y planes | 235 | 7,8 | 28 |

El diseño de las secciones 3 a 13 es el de la v1 completa. Nada se borra: lo que entra después del
piloto queda marcado con su hito en esta sección, en la tabla de transiciones (sección 4) y en la de
trabajos por tiempo (sección 5.3).

**Hito 1 · Piloto** (solo lo necesario para saber si el bot sirve):

| Módulo | Alcance en el Hito 1 |
|---|---|
| `nucleo` | Completo: transacciones con RLS, cola, auditoría, logs, cifrado, configuración |
| `identidad` | Ingreso de agentes y administrador, sesiones; operador creado por comando |
| `clientes`, `configuracion`, `canales` | Un solo cliente cargado por **comandos y semillas SQL**. Canal WhatsApp y `web_prueba`; una plantilla fija |
| `uso` | Contador de conversaciones y suma de tokens y costo por turno. Sin avisos ni tope |
| `crm` | Los servicios que usan las herramientas: los datos se guardan desde el primer mensaje. Sin pantallas |
| `mensajeria` | Completo: entrantes, salientes, bandeja de salida, estados, plantilla fija |
| `conversaciones` | Transiciones 1, 3, 4, 7, 9, 12 (solo el estado), 15, 16; derivación; **cierre por inactividad** (sin él, una conversación en `humano` no vuelve al bot, porque la bandeja mínima no cierra ni devuelve) |
| `notificaciones` | Solo email con Resend al derivar, incluida la acumulación fuera de horario |
| `ia`, `bot` | Agrupación, seis herramientas, caché, registro de costo, lotes viejos. **Sin regeneración:** la confirmación no descarta por mensajes nuevos (sección 6) y se registra cuántos turnos recibieron uno mientras generaban |
| `ingesta` | Completo |
| `bandeja` | Mínima: lista de derivadas, historial, responder, plantilla fija, refresco cada 5 s |
| Evaluación | Casos del piloto como archivos anonimizados fuera del repositorio y de la base; script que usa `bot.MotorTurno` con el aplicador de efectos en memoria (sección 13) |

Infraestructura del Hito 1: un VPS de producción (proveedor pendiente, sección 8.7), PostgreSQL,
Caddy, CI con despliegue a producción con aprobación manual, respaldo diario con el script del ERP y
prueba de restauración semanal, Sentry, UptimeRobot con alertas al teléfono, Healthchecks, Resend
gratis, B2, subdominio. **Sin** entorno de pruebas ni compromiso de disponibilidad.

**Hito 2 · Primer cliente externo** (antes del CRM en pantalla):

- `bandeja` completa con WebSockets: tomar y asignar (5, 9), cerrar (8, 11, 14), devolver a la IA
  (10, 13), elegir plantilla. Con esto aparece el descarte por agente (`descartado_agente`).
- `conversaciones` y `notificaciones`: avisos en el panel, recordatorio, aviso al administrador,
  aviso repetido (12), derivación olvidada.
- `clientes`: alta manual del cliente externo por comandos; prueba de aislamiento con dos clientes
  reales antes de darlo de alta.
- `uso`: reporte mensual para el cobro manual. Sin tope automático.
- Infraestructura, **antes del alta**: archivo continuo de WAL con wal-g (P6), simulacro de
  restauración en otra región, VPS más grande, Resend Pro. Objetivo de disponibilidad fijado con los
  datos de caídas del piloto (sección 11).

**Hito 3 · CRM y planes** (después del primer cliente externo):

- Pantallas de `crm`: contactos, pipeline (incluido marcar `ganado` y `perdido`), etiquetas, notas,
  datos; cierre de leads a 30 días.
- `uso`: avisos de 80 %, tope al 100 % (transiciones 2 y 6, `aplicar_tope`), conciliación, panel de
  uso y de planes.
- `bot`: **regeneración** (sección 4) y `descartado_tope`.
- `operacion`: panel del operador.
- `privacidad`: anonimización a pedido y retención (según la consulta legal).
- `evaluacion`: tablas `casos_evaluacion` y `ejecuciones_evaluacion`, comando y exportación entre
  entornos.
- Entorno de pruebas (staging) y despliegue en dos pasos.

## 15. Evolución

**v1.1.**

- **Instagram y Messenger:** un adaptador nuevo por canal en `canales` (entrada y salida) y una ruta
  de webhook por objeto de Meta. El resto del sistema no cambia porque trabaja con el formato interno.
- **Embedded Signup:** flujo OAuth en `operacion` y `canales`, más una tarea periódica que renueva
  tokens antes de vencer.
- **Conocimiento desde archivos:** almacenamiento de objetos (B2 o R2, no disco local) para los
  archivos, pgvector en el mismo PostgreSQL para los fragmentos y trabajos de extracción e indexado en
  una cola propia. La extracción usa CPU: es el primer trabajo que conviene correr en un proceso
  `worker` separado (Procrastinate permite un worker por cola). El prompt suma un bloque con los
  fragmentos recuperados después del corte 3 de la caché, para no invalidarla.

**Si el volumen creciera diez veces** (500.000 conversaciones/mes, unos 5 mensajes por segundo de
promedio), en este orden:

1. **La base a su propio servidor** (o administrada), con más memoria. Es el cuello de botella natural
   porque hace de datos, cola y tiempo real.
2. **Más procesos `worker`**, separados por cola (ingesta, bot, envío). Ya son sin estado.
3. **Más procesos `api`** (Uvicorn con varios workers o varias réplicas detrás de Caddy). El tiempo
   real ya funciona con varios procesos, y el límite de intentos de ingreso pasa a la base.
4. **Particionar `mensajes` y `eventos` por mes** (Fase 3, sección 8).
5. Si `NOTIFY` o la cola en PostgreSQL empiezan a competir con las transacciones del negocio, ahí se
   justifica Redis para la cola y el canal de eventos. `nucleo.cola` y `nucleo.tiempo_real` son los
   dos únicos puntos que cambian.

## 16. Decisiones de arquitectura

**ADR-1 · Python y FastAPI, el stack del ERP.** *Contexto:* dos personas que manejan todos los
lenguajes; el criterio pasa a ser lo ya construido. *Decisión:* Python 3.14 + FastAPI (P2).
*Descartadas:* TypeScript + NestJS (elegido antes, sin nada construido), Django. *Consecuencias:* se
reutilizan despliegue, respaldos, convenciones y criterio de auditoría del ERP; el panel sigue en
TypeScript y toma los tipos del OpenAPI.

**ADR-2 · PostgreSQL como cola, sin Redis.** *Contexto:* trabajos diferidos, reintentos y atomicidad
con los cambios. *Decisión:* Procrastinate en el mismo PostgreSQL. *Descartadas:* Celery o Dramatiq +
Redis, pgqueuer. *Consecuencias:* un servicio menos y encolado transaccional; la base carga con la cola
(≈ 0,5 trabajos/s, holgado). Un worker muerto demora su conversación hasta ≈ 1,5 min. Cambiar implica
tocar `nucleo.cola`.

**ADR-3 · Un VPS con PostgreSQL propio.** *Contexto:* tope de USD 100 y volumen chico. *Decisión:*
un VPS con Docker Compose y respaldos en B2, en la misma cuenta que el ERP y en otro servidor;
proveedor pendiente (candidato: Vultr São Paulo). *Descartadas:* base administrada, Kubernetes,
plataformas que duermen la app, compartir servidor con el ERP. *Consecuencias:* barato y simple; es un
punto único de falla, aceptable sin compromiso en el piloto y con un objetivo en horario desde el
primer cliente externo (P11).

**ADR-4 · Agrupación con trabajo que se reprograma.** *Contexto:* cada mensaje corre la espera.
*Decisión:* `queueing_lock` (uno esperando) y `lock` (uno corriendo) por conversación; el trabajo
verifica el último mensaje al vencer y se reprograma. *Descartadas:* cancelar y reencolar en cada
mensaje, temporizadores en memoria. *Consecuencias:* sin carreras de cancelación; un trabajo extra cada
tanto.

**ADR-5 · Confirmación con verificación y bandeja de salida.** *Contexto:* herramientas al final del
turno, regeneración, agentes que toman, reintentos. *Decisión:* una transacción de confirmación que
bloquea la conversación, verifica vigencia y escribe efectos, saliente y trabajo de envío juntos.
*Descartadas:* bloqueo durante toda la llamada a la IA; aplicar herramientas a medida que llegan.
*Consecuencias:* nunca quedan a medias; el envío es al menos una vez, con una ventana de duplicado
mínima.

**ADR-6 · Tiempo real por `LISTEN/NOTIFY` y avisos sin datos.** *Contexto:* el worker produce los
cambios y no tiene sockets. *Decisión:* `pg_notify` en la transacción, WebSockets nativos en `api`, el
navegador vuelve a pedir por REST. *Descartadas:* Redis pub/sub, python-socketio, servicio externo,
enviar datos por el socket. *Consecuencias:* sin piezas nuevas y sin avisos de cambios revertidos; un
pedido REST extra por evento; la reconexión la escribe el equipo.

**ADR-7 · SQLAlchemy Core sobre psycopg 3, con Alembic.** *Contexto:* el modelo usa RLS, únicos
parciales, `INCLUDE` y FK compuestas, y la cola necesita la misma transacción. *Decisión:* SQLAlchemy
Core con el driver psycopg 3 y migraciones de Alembic. *Descartadas:* asyncpg (el del ERP; Procrastinate
no lo soporta), ORM completo. *Consecuencias:* SQL explícito y las convenciones del ERP; hay que validar
en la Fase 6 que Procrastinate encole con la conexión de SQLAlchemy.

**ADR-8 · Un turno, una llamada a la IA.** *Contexto:* p95 < 10 s. *Decisión:* la plataforma valida las
herramientas pedidas y, si todas son válidas, no devuelve resultados al modelo. *Descartada:* el bucle
completo de herramientas en cada turno. *Consecuencias:* la mitad de latencia y de costo de salida en
el caso normal; el modelo no ve el "ok" de sus herramientas en ese turno (no lo necesita: el turno
siguiente se arma desde la base).

**ADR-9 · El cuerpo del webhook se guarda como trabajo.** *Contexto:* el webhook tiene que guardar el
evento antes de responder, y el modelo no tiene tabla de eventos crudos. *Decisión:* el trabajo
`webhook_meta` guarda el cuerpo; se borra a los 3 días. *Descartada:* tabla `webhooks_recibidos`.
*Consecuencias:* sin cambio de modelo; el cuerpo con datos personales vive 3 días en las tablas de la
cola (C4).

**ADR-10 · Sesiones en base, autenticación propia.** *Contexto:* revocar el acceso de un agente al
instante, procesos sin estado. *Decisión:* tabla `sesiones` (C1) y argon2id. *Descartadas:* JWT como el
ERP, bibliotecas de usuarios. *Consecuencias:* una consulta por pedido (por PK); C1 aprobado y aplicado
en la Fase 3.

## 17. Preguntas abiertas para Santino

P1 a P12 y Q1 a Q4 quedaron resueltas (ver el comienzo). Quedan, de más a menos bloqueante:

1. **R1 · `ganado` sin pantalla hasta el Hito 3.** En el Hito 2 los agentes del cliente externo no
   pueden marcar una venta; esas ventas no quedan registradas para medir conversión y no se
   recuperan después. ¿Se suma al Hito 2 una acción mínima en la bandeja ("marcar ganado / perdido",
   unas 5 h) o se acepta el hueco?
2. **R2 · Supresión de datos antes del Hito 3.** ¿Alcanza con resolver a mano un pedido de la Ley
   25.326 durante el Hito 2, o se adelanta el comando de anonimización (es la misma función, sin
   pantalla)?
3. **R3 · Proveedor de hosting.** Pendiente hasta definir el del ERP; hace falta antes de la semana 1
   de la Fase 6 para el despliegue del "hola mundo".

## 18. Supuestos tomados

| # | Supuesto | Motivo |
|---|---|---|
| A1 | Python 3.14 y no 3.15 ni 3.11 | 3.15 tiene dos meses; 3.11 termina su soporte en 2027 |
| A2 | psycopg 3 en vez de asyncpg | Procrastinate no soporta asyncpg para encolar en la transacción |
| A3 | Procrastinate puede encolar con la conexión psycopg que hay debajo de SQLAlchemy | La documentación dice que no valida el tipo de conexión; se prueba en la Fase 6 con un plan B (psycopg directo) |
| A4 | `fetch_job_polling_interval` acepta 0,5 s | La documentación no da un mínimo |
| A5 | PostgreSQL 18.7 y no 19.0 | 19.0 tiene dos semanas |
| A6 | Staging en un VPS aparte desde el Hito 3 | Decidido en P12; aísla producción y se puede apagar |
| A7 | Alta de clientes por comandos hasta el Hito 3 | Decidido en P12; el operador es el equipo |
| A8 | Los emails a agentes no llevan datos del contacto | Ley 25.326 y menos datos en Resend |
| A9 | La IA del bot usa esfuerzo bajo y razonamiento adaptativo | Latencia; se ajusta con la evaluación |
| A10 | 10 % de los turnos necesitan una segunda llamada a la IA | Sin datos; se mide antes del piloto |
| A11 | Meta tarda hasta 1 s en aceptar un envío (p95) | No documentado; se mide |
| A12 | Horario de atención típico de 260 h/mes para calcular el margen del 99 % | Cada cliente carga el suyo; Olivetti Store todavía no (Fase 2, P3) |
| A13 | Desde el Hito 2, una alerta en horario se atiende en menos de 1 h | Deja margen para una caída de 1 h dentro de las 2 h 36 min del 99 % |
| A14 | Trabajos terminados de Procrastinate se borran a los 3 días | Equilibrio entre diagnóstico y datos personales (C4) |
| A15 | Umbral de mensajes viejos por variable de entorno (`LOTE_ANTIGUEDAD_MAX_MIN=120`) | Decidido como valor de plataforma (Q3) |
| A16 | El lote viejo se deriva con el motivo existente `falla_bot` | Evita un motivo nuevo en el `CHECK` |
| A17 | GitHub gratis alcanza para repo, Actions y GHCR | No verificado; se revisa en la Fase 6 |
| A18 | La agrupación de emails fuera de horario usa la tarea de cada minuto, no un trabajo por notificación | Un solo mecanismo para inmediatos y programados |
| A19 | Un saliente confirmado se envía aunque un agente tome la conversación un instante después | Garantiza "sin cambios sin mensaje" (C3) |
| A20 | structlog en vez de loguru | Contexto por tarea en un sistema con trabajos concurrentes; reversible |
| A21 | 15 h semanales por persona, 30 h entre las dos | Confirmado en el recorte del 2026-12-01 |
| A22 | Tiempo completo = 40 h por persona | Solo para convertir a "semanas de esfuerzo" (80 h) en `fase-1-alcance.md` |
| A23 | El cierre por inactividad entra en el Hito 1 aunque el pedido del piloto no lo nombra | Sin él, una conversación en `humano` no vuelve nunca al bot (la bandeja mínima no cierra ni devuelve) |
| A24 | Los casos de evaluación del piloto viven en archivos fuera del repositorio y de la base hasta el Hito 3 | "Evaluación dentro de la base" quedó fuera del piloto; son conversaciones reales anonimizadas |
| A25 | Las horas por tarea y el margen del 20 % son estimados sin historial | El punto de control de la semana 3 los corrige |

## Cambios propuestos a otros documentos

**Aplicados el 2026-12-01 por decisión de Santino:**

- **C7 · `fase-1-alcance.md`, requisitos no funcionales:** el p95 se mide desde el cierre del lote hasta
  que Meta acepta el mensaje. La disponibilidad quedó como la definió P11: sin compromiso en el
  piloto; objetivo antes del primer cliente externo, con partida en 99 % en horario.
- **C11 · `fase-1-alcance.md`, Equipo:** dos personas que manejan todos los lenguajes, 15 h por semana
  cada una (30 h). Junto con el recorte (P12): alcance por hito, estimación en horas y semanas, punto
  de control en la semana 3 y riesgos del recorte.
- **Recorte (P12) en `fase-2-flujo-bot.md`:** hitos marcados en avisos, recordatorios, regeneración
  (Hito 3), transiciones 2 y 6 (Hito 3), bandeja mínima con plantilla fija, tope del plan y S8.
- **Recorte (P12) en `fase-3-modelo-datos.md`:** nota de hitos (el modelo no cambia; las tablas de
  evaluación se crean en el Hito 3), `turnos.intento` y `resultado`, `turno_mensajes`, confirmación sin
  descarte por mensajes nuevos en los Hitos 1 y 2, uso por hito y anonimización (Hito 3).
- **C8 · `fase-2-flujo-bot.md`, sección 8 (casos borde):** fila nueva "Mensajes viejos tras una caída":
  más de 2 h (configurable) → derivación con `falla_bot`, sin respuesta del bot.
- **C1 · `fase-3-modelo-datos.md`: tabla `sesiones`** (aprobada en Q2). Quedó como tabla de
  plataforma, **sin `tenant_id`**: el cliente sale de `usuarios.tenant_id` al validar la sesión, así no
  se guarda dos veces. Columnas `id`, `token_hash` único, `usuario_id` u `operador_id` (exactamente
  uno), `expira_en`, `ultimo_uso_en`, `ip`, `agente_usuario`, `creado_en`; índice por `expira_en`;
  excepción a "no se borra" para las vencidas. También: `hash_contrasena` = argon2id, el resumen pasa
  a 32 tablas (5 de plataforma), relaciones en el diagrama, sección 4 (tablas de plataforma), sección 9
  (`ip` y `agente_usuario` como datos personales de usuarios), sección 10 (tokens de sesión) y la lista
  de cambios aplicados.

**Descartado por ahora:**

- **C10 · columna `ajustes_cliente.lote_antiguedad_max_min`.** El umbral queda como valor de
  plataforma (Q3); se suma solo si un cliente lo pide.

**Propuestos, sin aplicar:**

- **C2 · `fase-3-modelo-datos.md`: estado `cancelada` en `notificaciones.estado`** (opcional), para no
  mandar el email de una derivación que alguien ya tomó antes del envío.
- **C3 · `fase-2-flujo-bot.md`, tabla de herramientas, `responder`:** "Envía el mensaje si la
  conversación sigue en `bot` **al confirmar el turno**" en lugar de "en el momento del envío" (sección
  6 de este documento).
- **C4 · `fase-3-modelo-datos.md`, sección 9:** sumar a la lista de la consulta legal los trabajos de
  Procrastinate con el cuerpo del webhook (3 días) y la retención de volcados (14 diarios, 6 mensuales)
  y de WAL (14 días).
- **C5 · `fase-3-modelo-datos.md`: columna `mensajes.enviado_en timestamptz` nula.** Hoy
  `estado_entrega_en` se pisa con `entregado` y `leido`, y `momento` del saliente es la creación: no
  queda guardado cuándo Meta lo aceptó, que es el final del intervalo del p95. Alternativa sin cambio:
  medir con el log del envío.
- **C6 · `fase-1-alcance.md`, presupuesto de operación:** "Servidor, base de datos, Redis, respaldos" →
  "Servidor, base de datos, respaldos, correo y monitoreo" (no hay Redis).
- **C9 · `fase-3-modelo-datos.md`, sección 10:** la clave de cifrado de tokens va en variables de
  entorno con versión (`CLAVES_TOKENS`, `CLAVE_TOKENS_ACTIVA`), sin gestor de secretos aparte, y se
  guarda fuera del respaldo.

## Fuentes

Versiones (PyPI, npm, python.org, GitHub, postgresql.org):
[Python, ciclos de vida](https://endoflife.date/python) ·
[FastAPI](https://pypi.org/project/fastapi/) ·
[SQLAlchemy](https://pypi.org/project/SQLAlchemy/) ·
[Alembic](https://pypi.org/project/alembic/) ·
[psycopg](https://pypi.org/project/psycopg/) ·
[Procrastinate](https://pypi.org/project/procrastinate/) ·
[argon2-cffi](https://pypi.org/project/argon2-cffi/) ·
[anthropic](https://pypi.org/project/anthropic/) ·
[sentry-sdk](https://pypi.org/project/sentry-sdk/) ·
[structlog](https://pypi.org/project/structlog/) ·
[resend](https://pypi.org/project/resend/) ·
[import-linter](https://pypi.org/project/import-linter/) ·
[uv](https://pypi.org/project/uv/) ·
[PostgreSQL](https://www.postgresql.org) ·
[uuidv7 en PG 18](https://www.postgresql.org/docs/18/functions-uuid.html) ·
[React](https://www.npmjs.com/package/react) ·
[Vite](https://www.npmjs.com/package/vite) ·
[Caddy](https://github.com/caddyserver/caddy/releases) ·
[wal-g](https://github.com/wal-g/wal-g/releases) ·
[pgBackRest](https://github.com/pgbackrest/pgbackrest/releases) ·
[cloudflared](https://github.com/cloudflare/cloudflared/releases)

Procrastinate (documentación estable):
[queueing locks](https://procrastinate.readthedocs.io/en/stable/howto/advanced/queueing_locks.html) ·
[locks](https://procrastinate.readthedocs.io/en/stable/howto/advanced/locks.html) ·
[programar](https://procrastinate.readthedocs.io/en/stable/howto/advanced/schedule.html) ·
[reintentos](https://procrastinate.readthedocs.io/en/stable/howto/advanced/retry.html) ·
[periódicas](https://procrastinate.readthedocs.io/en/stable/howto/advanced/cron.html) ·
[conexión externa (transacción)](https://procrastinate.readthedocs.io/en/stable/howto/production/external_connection.html) ·
[trabajos trabados](https://procrastinate.readthedocs.io/en/stable/howto/production/retry_stalled_jobs.html) ·
[apagado](https://procrastinate.readthedocs.io/en/stable/howto/advanced/shutdown.html) ·
[cancelación](https://procrastinate.readthedocs.io/en/stable/howto/advanced/cancellation.html) ·
[conectores](https://procrastinate.readthedocs.io/en/stable/howto/basics/connector.html) ·
[referencia](https://procrastinate.readthedocs.io/en/stable/reference.html)

Claude: [precios](https://platform.claude.com/docs/en/about-claude/pricing) ·
[caché de prompt](https://platform.claude.com/docs/en/build-with-claude/prompt-caching)

Meta: [webhooks de Graph API](https://developers.facebook.com/docs/graph-api/webhooks/getting-started) ·
[webhooks de WhatsApp](https://developers.facebook.com/docs/whatsapp/cloud-api/guides/set-up-webhooks) ·
[envío de mensajes](https://developers.facebook.com/docs/whatsapp/cloud-api/guides/send-messages) ·
[referencia de mensajes (`biz_opaque_callback_data`)](https://developers.facebook.com/docs/whatsapp/cloud-api/reference/messages/) ·
[indicador de escritura](https://developers.facebook.com/docs/whatsapp/cloud-api/typing-indicators) ·
[precios](https://developers.facebook.com/docs/whatsapp/pricing) ·
[versiones de Graph API](https://developers.facebook.com/docs/graph-api/changelog/versions)

Hosting y almacenamiento: [Vultr regiones (API)](https://api.vultr.com/v2/regions) ·
[Vultr planes (API)](https://api.vultr.com/v2/plans) ·
[Linode tipos (API)](https://api.linode.com/v4/linode/types) ·
[Akamai precios](https://www.akamai.com/cloud/pricing) ·
[Lightsail](https://aws.amazon.com/lightsail/pricing/) ·
[DigitalOcean regiones](https://docs.digitalocean.com/platform/regional-availability/) ·
[Hetzner ubicaciones](https://docs.hetzner.com/cloud/general/locations/) ·
[Oracle Always Free](https://docs.oracle.com/en-us/iaas/Content/FreeTier/resourceref.htm) ·
[BAEHOST](https://baehost.com/es-ar/vps-argentina/standard) ·
[Backblaze B2](https://www.backblaze.com/cloud-storage/pricing) ·
[Cloudflare R2](https://developers.cloudflare.com/r2/pricing/)

Servicios: [Resend precios](https://resend.com/pricing) ·
[Resend regiones](https://resend.com/docs/dashboard/domains/regions) ·
[Resend idempotencia](https://resend.com/docs/dashboard/emails/idempotency-keys) ·
[Postmark](https://postmarkapp.com/pricing) ·
[Amazon SES](https://aws.amazon.com/ses/pricing/) ·
[Sentry](https://sentry.io/pricing/) ·
[UptimeRobot](https://uptimerobot.com/pricing/) ·
[Healthchecks.io](https://healthchecks.io/pricing/) ·
[Better Stack](https://betterstack.com/pricing) ·
[Grafana Cloud](https://grafana.com/pricing/) ·
[ngrok](https://ngrok.com/pricing)

Ley 25.326: [AAIP, transferencias internacionales](https://www.argentina.gob.ar/aaip/datospersonales/transferencias-internacionales) ·
[Disposición 60/2016](https://www.argentina.gob.ar/normativa/nacional/267922/texto)

Repositorio del ERP (local): `osphereerp/pyproject.toml`, `osphereerp/docs/DEPLOY.md`,
`osphereerp/frontend/package.json`.
