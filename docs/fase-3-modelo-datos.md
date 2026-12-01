# Osphere-CRM · Fase 3: modelo de datos

Fecha: 2026-12-01 · Estado: borrador para aprobar · Base: `docs/fase-1-alcance.md` y
`docs/fase-2-flujo-bot.md`

Este documento define las tablas de la v1 con el detalle necesario para escribir las migraciones en
la Fase 7 sin decidir nada nuevo. No elige lenguaje, framework, ORM, cola ni hosting. Se asume
PostgreSQL como hipótesis de trabajo; lo específico de PostgreSQL lleva la marca **[PG]**.

Decisiones de la Fase 2 cerradas el 2026-12-01, que este modelo ya incorpora:

- Una conversación cuenta para el plan **al crearse** (S13 confirmado).
- Aviso al agente por **panel y email**, no por WhatsApp interno (ya aplicado en los dos documentos).
- **Stock:** el bot nunca lo confirma y deriva con `dato_faltante`. Conectar ERP, Drive (fotos y
  videos) o Excel de precios queda fuera de la v1 (sección 11).
- Campos obligatorios de Olivetti Store: `producto_interes`, `uso` y `localidad`.
- Tiempos por defecto: agrupación 15 s, recordatorio 10 min, aviso al administrador 30 min,
  inactividad 72 h.
- La bandeja mínima del piloto tiene una plantilla fija (según el pedido de esta fase).

**Recorte por hitos (2026-12-01, `fase-1-alcance.md`):** Hito 1 piloto, Hito 2 primer cliente
externo, Hito 3 CRM y planes. El modelo no cambia: todas las tablas se crean en el Hito 1 y los datos
del CRM se guardan desde el primer mensaje, salvo `casos_evaluacion` y `ejecuciones_evaluacion`, que
se crean en el Hito 3 (hasta entonces la evaluación corre sobre archivos anonimizados fuera de la
base). Lo que se posterga es comportamiento, marcado con su hito: regeneración (Hito 3), tope del plan
(Hito 3), anonimización y retención (Hito 3), asignación y recordatorios (Hito 2). Ojo: los
"H1 a H16" de este documento son respuestas de Santino, no hitos.

Respuestas de Santino a las preguntas H1 a H11 de la primera versión (2026-12-01), ya incorporadas:

| # | Decisión |
|---|---|
| H1 | El nombre sale del perfil de WhatsApp, que llega con cada mensaje. El bot lo pregunta solo si el cliente marcó que el agente lo necesita, un lote antes de derivar |
| H2 | Las herramientas de un turno descartado no se aplican |
| H3 | Si el lead está en `perdido` y la conversación sigue abierta, el lead se reabre en la etapa anterior y queda el evento. Si está en `ganado`, es postventa y deriva |
| H4 | Motivos `tope_plan` y `falla_bot` confirmados |
| H5 | Un lead sin actividad se cierra como `perdido` con `sin_respuesta` a los 30 días (configurable). Un lead `no_es_lead` se cierra en el momento |
| H6 | Retención de mensajes y notas configurable por cliente, según la consulta legal |
| H7 | El bot atiende exactamente el tope; la conversación siguiente aplica el 100 % |
| H8 | Mes calendario en la zona horaria del cliente. Con cobro manual, el primer mes se prorratea a mano |
| H9 | Clasificación vacía hasta que el bot clasifique; sin frío automático al cerrar |
| H10 | Email único en toda la plataforma |
| H11 | Los campos de calificación no tienen versiones; se desactivan, nunca se borran |
| H12 | Un lead `no_es_lead` que vuelve a interesarse en la misma conversación reabre el mismo lead. Vale para E8: el que reclamó y después quiere otra máquina sigue en el lead creado al volver |
| H13 | Al reabrir desde `perdido` se vuelve a la etapa previa. El motivo de no compra se vacía en el lead y queda en el evento de reapertura. En ese mismo lote el bot puede avanzar con la regla normal |
| H14 | Un lead con conversación en `esperando_humano` o `humano` no se cierra por tiempo. Los 30 días cuentan desde que la conversación vuelve al bot o se cierra. Una derivación olvidada dispara una alerta al administrador, no un cierre |
| H15 | La consulta legal cubre todos los datos personales, no solo los textos (lista en la sección 9) |

## Convenciones

- Nombres de tablas y columnas en español, sin tildes. La columna de cliente se llama `tenant_id`.
- Toda tabla tiene `id uuid` como clave primaria, generado por la aplicación en versión 7 (ordena
  por tiempo y no revela volúmenes), salvo donde se indica otra clave.
- Toda tabla tiene `creado_en timestamptz NOT NULL DEFAULT now()` salvo donde se indica.
- Las horas se guardan en UTC (`timestamptz`). La zona horaria del cliente solo se usa para mostrar,
  para el horario de atención y para el mes del plan.
- Los campos enumerados son `text` con `CHECK (col IN (...))`, no tipos `ENUM`. Ampliar un `CHECK`
  es un cambio de esquema que no toca filas.
- Montos en USD como `numeric(12,6)`.
- **FK compuesta:** toda clave foránea entre tablas de cliente se escribe `(tenant_id, x_id) →
  x (tenant_id, id)`. Por eso cada tabla de cliente tiene `UNIQUE (tenant_id, id)` además de la clave
  primaria. Así un hijo nunca puede apuntar a una fila de otro cliente (sección 4).
- Al borrar, el comportamiento por defecto es `RESTRICT`: en la v1 no se borran contactos, leads,
  conversaciones ni registros. Los datos personales se anonimizan (sección 9). Las excepciones están
  indicadas en cada tabla.
- Procesos que escriben: **webhook** (recibe de Meta), **worker del bot** (arma lotes, llama a la IA,
  aplica herramientas), **sistema** (tareas programadas y envíos a Meta y por email), **agente** y
  **administrador** (desde el panel del cliente) y **operador** (desde el panel de la plataforma).

## 1. Resumen

32 tablas: 5 de plataforma y 27 de cliente.

| Tabla | Nivel | Para qué sirve |
|---|---|---|
| `clientes` | Plataforma | El negocio que contrata; su `id` es el `tenant_id` del resto |
| `planes` | Plataforma | Tope de conversaciones por mes |
| `operadores` | Plataforma | Personas de Osphere que dan de alta clientes y configuran |
| `precios_modelo` | Plataforma | Precio por millón de tokens de cada modelo de IA, con vigencia, para calcular el costo del turno |
| `sesiones` | Plataforma | Sesiones abiertas de usuarios y operadores en el panel (Fase 4, C1) |
| `usuarios` | Cliente | Administradores y agentes del cliente; quién está de guardia |
| `canales` | Cliente | Número de WhatsApp (y chat web de prueba) con su token cifrado |
| `ajustes_cliente` | Cliente | Zona horaria, tiempos y mensaje fijo de fuera de horario |
| `horarios_atencion` | Cliente | Franjas de atención por día de la semana |
| `etapas_cliente` | Cliente | Nombre visible de cada una de las seis etapas fijas |
| `configuraciones_bot` | Cliente | Versiones inmutables de prompt, conocimiento y modelo |
| `campos_calificacion` | Cliente | Definición de los datos de calificación (de plataforma y propios) |
| `opciones_campo` | Cliente | Valores permitidos de un campo de calificación (incluida la lista de productos) |
| `etiquetas` | Cliente | Etiquetas propias y reservadas de la plataforma |
| `textos_origen` | Cliente | Mensajes precargados que identifican el origen del contacto |
| `plantillas` | Cliente | Plantillas de WhatsApp aprobadas para escribir fuera de la ventana de 24 h |
| `contactos` | Cliente | Una persona en un canal |
| `contacto_etiquetas` | Cliente | Etiquetas puestas a un contacto |
| `leads` | Cliente | Una oportunidad de venta: etapa, etapa alcanzada, fechas, clasificación, origen |
| `datos_lead` | Cliente | Valor de cada dato de calificación de un lead |
| `notas` | Cliente | Notas internas y resúmenes de derivación |
| `conversaciones` | Cliente | Un período de atención con estado; nunca se reabre |
| `mensajes` | Cliente | Cada mensaje entrante y saliente, con emisor, hora y estado de entrega |
| `derivaciones` | Cliente | Cada pase a humano: motivo, resumen, avisos y resolución |
| `notificaciones` | Cliente | Avisos a usuarios por panel y email |
| `turnos` | Cliente | Cada llamada del bot a la IA: versión de configuración, modelo, tokens, costo, resultado |
| `turno_mensajes` | Cliente | Qué mensajes entrantes entraron en cada turno |
| `usos_herramienta` | Cliente | Cada llamada a una de las seis herramientas |
| `eventos` | Cliente | Historial de cambios: estado, etapa, clasificación, datos, asignación, etiquetas |
| `uso_mensual` | Cliente | Contador de conversaciones y gasto de IA por mes, con avisos de 80 % y 100 % |
| `casos_evaluacion` | Cliente | Conversaciones del piloto anonimizadas con su resultado esperado |
| `ejecuciones_evaluacion` | Cliente | Resultado de correr un caso con una configuración y un modelo |

## 2. Diagrama entidad-relación

Cada línea es una clave foránea de la sección 3. Las 27 líneas `clientes ||--o{ ...` son el
`tenant_id`. `precios_modelo` no tiene claves foráneas: el turno guarda el costo ya calculado.

```mermaid
erDiagram
    planes ||--o{ clientes : "plan"
    clientes |o--o| configuraciones_bot : "config activa"
    clientes ||--|| ajustes_cliente : "tenant_id"
    clientes ||--o{ usuarios : "tenant_id"
    clientes ||--o{ canales : "tenant_id"
    clientes ||--o{ horarios_atencion : "tenant_id"
    clientes ||--o{ etapas_cliente : "tenant_id"
    clientes ||--o{ configuraciones_bot : "tenant_id"
    clientes ||--o{ campos_calificacion : "tenant_id"
    clientes ||--o{ opciones_campo : "tenant_id"
    clientes ||--o{ etiquetas : "tenant_id"
    clientes ||--o{ textos_origen : "tenant_id"
    clientes ||--o{ plantillas : "tenant_id"
    clientes ||--o{ contactos : "tenant_id"
    clientes ||--o{ contacto_etiquetas : "tenant_id"
    clientes ||--o{ leads : "tenant_id"
    clientes ||--o{ datos_lead : "tenant_id"
    clientes ||--o{ notas : "tenant_id"
    clientes ||--o{ conversaciones : "tenant_id"
    clientes ||--o{ mensajes : "tenant_id"
    clientes ||--o{ derivaciones : "tenant_id"
    clientes ||--o{ notificaciones : "tenant_id"
    clientes ||--o{ turnos : "tenant_id"
    clientes ||--o{ turno_mensajes : "tenant_id"
    clientes ||--o{ usos_herramienta : "tenant_id"
    clientes ||--o{ eventos : "tenant_id"
    clientes ||--o{ uso_mensual : "tenant_id"
    clientes ||--o{ casos_evaluacion : "tenant_id"
    clientes ||--o{ ejecuciones_evaluacion : "tenant_id"

    operadores |o--o{ configuraciones_bot : "creada por"
    operadores |o--o{ eventos : "actor"
    operadores |o--o{ casos_evaluacion : "creado por"
    operadores |o--o{ sesiones : "ingresó"
    usuarios |o--o{ sesiones : "ingresó"
    usuarios |o--o{ configuraciones_bot : "creada por"

    canales ||--o{ contactos : "canal"
    canales ||--o{ plantillas : "canal"
    canales ||--o{ leads : "canal de origen"
    canales ||--o{ conversaciones : "canal"
    canales ||--o{ mensajes : "canal"

    campos_calificacion ||--o{ opciones_campo : "valores"
    campos_calificacion ||--o{ datos_lead : "campo"
    campos_calificacion |o--o{ eventos : "campo"
    etiquetas ||--o{ contacto_etiquetas : "etiqueta"
    textos_origen |o--o{ leads : "origen"
    plantillas |o--o{ mensajes : "plantilla"

    contactos ||--o{ contacto_etiquetas : "etiquetado"
    contactos ||--o{ leads : "tiene"
    contactos ||--o{ conversaciones : "tiene"
    contactos |o--o{ eventos : "sujeto"

    leads ||--o{ datos_lead : "datos"
    leads ||--o{ notas : "notas"
    leads ||--|{ conversaciones : "atiende"
    leads ||--o{ turnos : "contexto"
    leads ||--o{ derivaciones : "derivado"
    leads |o--o{ eventos : "sujeto"

    conversaciones ||--o{ mensajes : "contiene"
    conversaciones ||--o{ turnos : "procesa"
    conversaciones ||--o{ usos_herramienta : "en"
    conversaciones ||--o{ derivaciones : "deriva"
    conversaciones |o--o{ notas : "escrita en"
    conversaciones |o--o{ notificaciones : "sobre"
    conversaciones |o--o{ eventos : "sujeto"
    conversaciones |o--o{ casos_evaluacion : "fuente"

    configuraciones_bot ||--o{ turnos : "usada en"
    configuraciones_bot ||--o{ ejecuciones_evaluacion : "evaluada"
    turnos ||--|{ turno_mensajes : "lote"
    mensajes ||--o{ turno_mensajes : "entra en"
    turnos ||--o{ usos_herramienta : "llama"
    mensajes |o--o| usos_herramienta : "enviado por responder"
    usos_herramienta |o--o{ eventos : "provoca"
    usos_herramienta |o--o{ notas : "anotar o derivar"
    usos_herramienta |o--o| derivaciones : "derivar"
    notas |o--o| derivaciones : "resumen"
    derivaciones |o--o{ notificaciones : "avisa"

    usuarios |o--o{ conversaciones : "asignado"
    usuarios |o--o{ mensajes : "agente emisor"
    usuarios |o--o{ notas : "autor"
    usuarios ||--o{ notificaciones : "destinatario"
    usuarios |o--o{ derivaciones : "resuelta por"
    usuarios |o--o{ contacto_etiquetas : "agregada por"
    usuarios |o--o{ eventos : "actor"

    casos_evaluacion ||--o{ ejecuciones_evaluacion : "corrida"

    precios_modelo {
        text modelo
        timestamptz vigente_desde
    }
```

## 3. Detalle por tabla

Abreviaturas: **NN** = `NOT NULL`; **—** = sin valor por defecto. En "FK" se indica la tabla
destino; si es de cliente, es compuesta con `tenant_id`.

### 3.1 Plataforma

#### `clientes`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id` | uuid | NN | — | Es el `tenant_id` |
| `nombre` | text | NN | — | Razón social o nombre comercial |
| `plan_id` | uuid | NN | — | FK `planes` RESTRICT |
| `config_bot_activa_id` | uuid | sí | NULL | FK `configuraciones_bot (tenant_id = id, id)` RESTRICT. NULL hasta cargar la primera versión |
| `bot_activo` | boolean | NN | false | Solo pasa a true si hay horario de atención y configuración activa (Fase 2, sección 9) |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Escribe: operador. La FK a `configuraciones_bot` es circular (la configuración apunta al
cliente), por eso es nula: se crea el cliente, luego la configuración y después se actualiza.

#### `planes`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id` | uuid | NN | — | |
| `nombre` | text | NN | — | |
| `tope_conversaciones_mes` | integer | NN | — | `CHECK (> 0)` |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `nombre`. Escribe: operador. No guarda precio: el precio de los planes está pendiente
y el cobro automático está fuera de la v1. El 80 % es fijo del alcance y no es columna.

#### `operadores`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id` | uuid | NN | — | |
| `email` | text | NN | — | Se guarda en minúsculas |
| `nombre` | text | NN | — | |
| `hash_contrasena` | text | NN | — | argon2id (Fase 4) |
| `activo` | boolean | NN | true | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `email`. Escribe: operador (el primero se crea con un comando administrativo
versionado).

#### `precios_modelo`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id` | uuid | NN | — | |
| `modelo` | text | NN | — | ID del modelo, por ejemplo `claude-haiku-5-5` |
| `usd_mtok_entrada` | numeric(10,4) | NN | — | Precio por millón de tokens de entrada sin caché |
| `usd_mtok_cache_escritura` | numeric(10,4) | NN | — | |
| `usd_mtok_cache_lectura` | numeric(10,4) | NN | — | |
| `usd_mtok_salida` | numeric(10,4) | NN | — | |
| `vigente_desde` | timestamptz | NN | — | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(modelo, vigente_desde)`. Escribe: operador. El worker usa el precio vigente al
iniciar el turno y guarda el costo calculado en `turnos`; cambiar un precio no reescribe la historia.

#### `sesiones`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id` | uuid | NN | — | |
| `token_hash` | bytea | NN | — | Hash SHA-256 del token de la cookie. El token en claro nunca se guarda |
| `usuario_id` | uuid | sí | NULL | FK `usuarios (id)` RESTRICT. Usuario del cliente |
| `operador_id` | uuid | sí | NULL | FK `operadores (id)` RESTRICT |
| `expira_en` | timestamptz | NN | — | 12 h desde el último uso |
| `ultimo_uso_en` | timestamptz | NN | now() | Se actualiza como máximo una vez por minuto |
| `ip` | inet | sí | NULL | **[PG]** Dato personal del usuario |
| `agente_usuario` | text | sí | NULL | Navegador, para que el usuario reconozca sus sesiones |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `token_hash`. `CHECK (num_nonnulls(usuario_id, operador_id) = 1)` **[PG]**. Índice
`(expira_en)` para la limpieza. Sin `tenant_id` y sin RLS: el cliente sale de `usuarios.tenant_id` al
validar la sesión, con el rol de plataforma (sección 4). Escribe: `identidad` (Fase 4) al ingresar, al
usar y al salir. **Excepción a "no se borra":** las sesiones vencidas o cerradas se borran; desactivar
un usuario borra sus sesiones en la misma transacción, así pierde el acceso al instante.

### 3.2 Configuración del cliente

Todas llevan `tenant_id uuid NN`, FK `clientes` RESTRICT, y `UNIQUE (tenant_id, id)` cuando tienen `id`.

#### `usuarios`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `email` | text | NN | — | En minúsculas. Destino de los avisos por email |
| `nombre` | text | NN | — | |
| `rol` | text | NN | — | `admin_cliente`, `agente` |
| `de_guardia` | boolean | NN | false | Recibe los avisos de derivación (Fase 2, sección 5) |
| `hash_contrasena` | text | NN | — | |
| `activo` | boolean | NN | true | Un usuario se desactiva, no se borra: firma mensajes y eventos |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `email` (global, ver supuesto Q13). Escribe: operador (alta a mano); el
administrador del cliente cambia `de_guardia`.

#### `canales`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `tipo` | text | NN | — | `whatsapp`, `web_prueba` |
| `nombre` | text | NN | — | Nombre interno, por ejemplo "WhatsApp tienda" |
| `id_externo` | text | sí | NULL | `phone_number_id` de Meta. NULL en `web_prueba` |
| `waba_id` | text | sí | NULL | Cuenta de WhatsApp Business. Necesario para gestionar plantillas |
| `numero_visible` | text | sí | NULL | Número en formato E.164, para mostrar |
| `token_cifrado` | bytea | sí | NULL | Token de acceso de Meta cifrado (sección 10) |
| `token_clave_version` | smallint | sí | NULL | Versión de la clave que cifró el token, para rotarla |
| `activo` | boolean | NN | true | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tipo, id_externo)`, global (el webhook resuelve el cliente por acá). `CHECK (tipo =
'web_prueba' OR (id_externo IS NOT NULL AND token_cifrado IS NOT NULL))`. Escribe: operador.

#### `ajustes_cliente`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `tenant_id` | uuid | NN | — | PK y FK `clientes` |
| `zona_horaria` | text | NN | `'America/Argentina/Buenos_Aires'` | Nombre IANA |
| `agrupacion_seg` | integer | NN | 15 | Espera desde el último mensaje antes de armar el lote |
| `recordatorio_min` | integer | NN | 10 | Recordatorio a agentes de guardia y mínimo entre avisos repetidos |
| `aviso_admin_min` | integer | NN | 30 | Aviso al administrador si nadie toma la derivación |
| `inactividad_h` | integer | NN | 72 | Cierre por inactividad en `bot` y `humano` |
| `lead_inactividad_dias` | integer | NN | 30 | Cierre automático del lead como `perdido` con `sin_respuesta` (H5) |
| `derivacion_olvidada_h` | integer | NN | 24 | Horas sin tomar una derivación antes de alertar al administrador; la alerta se repite con el mismo intervalo (H14) |
| `retencion_dias` | integer | sí | NULL | Días que se conservan los datos personales de un contacto desde que se cerró su última conversación. NULL = sin plazo hasta la consulta legal (H6, H15) |
| `mensaje_fuera_horario` | text | NN | — | Texto fijo sin IA para el tope del plan. La app carga la plantilla de la plataforma al crear la fila |
| `actualizado_en` | timestamptz | NN | now() | |

PK `tenant_id` (una fila por cliente, sin `id` ni `creado_en`). `CHECK` de todos los tiempos `> 0`.
Escribe: operador o administrador. No se versiona: estos valores no cambian lo que la IA responde; el
turno guarda si el negocio estaba abierto (`turnos.negocio_abierto`).

#### `horarios_atencion`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `dia_semana` | smallint | NN | — | 1 = lunes … 7 = domingo (ISO) |
| `abre` | time | NN | — | Hora local del cliente |
| `cierra` | time | NN | — | `CHECK (cierra > abre)`: una franja no cruza la medianoche |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tenant_id, dia_semana, abre)`. Varias filas por día permiten cortar al mediodía. Un
día sin filas está cerrado. Escribe: operador o administrador.

#### `etapas_cliente`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `tenant_id` | uuid | NN | — | |
| `etapa` | text | NN | — | `nuevo`, `consulta`, `calificado`, `listo_para_comprar`, `ganado`, `perdido` |
| `nombre_visible` | text | NN | — | Por defecto, el de la Fase 2 |

PK `(tenant_id, etapa)`. Sin `id` ni `creado_en`. Las seis filas se crean al dar de alta el cliente.
Escribe: operador o administrador. La lógica usa siempre `etapa`; `nombre_visible` solo se muestra.

#### `configuraciones_bot`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `version` | integer | NN | — | Correlativa por cliente |
| `prompt` | text | NN | — | Rol, tono y saludo |
| `conocimiento` | text | NN | `''` | Texto pegado: productos, precios, envíos, pagos, preguntas frecuentes |
| `modelo` | text | NN | — | ID del modelo de IA |
| `pedir_nombre_al_derivar` | boolean | NN | false | El agente necesita el nombre: si el contacto no tiene `nombre` ni `nombre_perfil`, el bot lo pregunta un lote antes de derivar (H1) |
| `creado_por_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT |
| `creado_por_operador_id` | uuid | sí | NULL | FK `operadores` RESTRICT |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tenant_id, version)`. `CHECK (num_nonnulls(creado_por_usuario_id,
creado_por_operador_id) = 1)` **[PG]**. Escribe: operador o administrador. Las filas son
inmutables: cambiar el prompt crea una versión nueva y mueve `clientes.config_bot_activa_id`. Así
cada turno sabe con qué prompt, conocimiento y modelo respondió, y la evaluación compara versiones.

#### `campos_calificacion`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `clave` | text | NN | — | Nombre que usa `registrar_dato`, en minúsculas y con guion bajo |
| `nombre_visible` | text | NN | — | |
| `tipo` | text | NN | — | `texto`, `numero`, `opcion`, `si_no` |
| `obligatorio` | boolean | NN | false | Cuenta para pasar a `calificado` |
| `orden` | smallint | NN | — | Orden de pedido (Fase 2, sección 2) |
| `de_plataforma` | boolean | NN | false | true solo en `producto_interes`: no se borra ni se renombra la clave |
| `es_personal` | boolean | NN | true | Se borra al anonimizar el contacto (sección 9) |
| `activo` | boolean | NN | true | Un campo se desactiva, no se borra |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tenant_id, clave)`. `CHECK (clave NOT IN ('clasificacion', 'motivo_no_compra',
'origen', 'nombre'))`: esas claves son columnas fijas de `leads` y `contactos`. Al dar de alta el
cliente se crea `producto_interes` (`de_plataforma = true`, `obligatorio = true`, `es_personal =
false`, `tipo = texto`; pasa a `opcion` cuando el cliente carga su lista de productos). Escribe:
operador o administrador.

#### `opciones_campo`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `campo_id` | uuid | NN | — | FK `campos_calificacion` RESTRICT: los campos y sus opciones se desactivan, nunca se borran (H11) |
| `valor` | text | NN | — | |
| `orden` | smallint | NN | — | |
| `activo` | boolean | NN | true | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(campo_id, valor)`. Escribe: operador o administrador. Guarda la lista de productos
de `producto_interes` y los valores permitidos de los campos propios (por ejemplo `uso`: hogar,
comercio).

#### `etiquetas`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `clave` | text | NN | — | Lo que usa `etiquetar` |
| `nombre_visible` | text | NN | — | |
| `reservada` | boolean | NN | false | Las de la plataforma: `postventa`, `proveedor`, `manipulacion`, `insulto`, `medio_no_texto` |
| `activa` | boolean | NN | true | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tenant_id, clave)`. Las reservadas se crean al dar de alta el cliente y no se
borran ni se renombra su clave. Escribe: operador o administrador.

#### `textos_origen`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `texto` | text | NN | — | Mensaje precargado del link de WhatsApp |
| `nombre_origen` | text | NN | — | Por ejemplo `sitio`, `mercado_libre` |
| `activo` | boolean | NN | true | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(tenant_id, texto)`. Escribe: operador o administrador. El webhook compara el primer
mensaje del contacto con estos textos para completar el origen del lead.

#### `plantillas`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `canal_id` | uuid | NN | — | FK `canales` RESTRICT |
| `nombre_meta` | text | NN | — | Nombre con que se aprobó en Meta |
| `idioma` | text | NN | `'es_AR'` | Código de idioma de Meta |
| `categoria` | text | NN | — | `utility`, `marketing`, `authentication` |
| `cuerpo` | text | NN | — | Texto con variables, para mostrar en la bandeja |
| `cantidad_variables` | smallint | NN | 0 | |
| `estado_meta` | text | NN | `'pendiente'` | `pendiente`, `aprobada`, `rechazada`, `pausada` |
| `activa` | boolean | NN | true | Visible en la bandeja |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(canal_id, nombre_meta, idioma)`. Escribe: operador (la v1 crea la plantilla en Meta
a mano y la registra acá). La bandeja mínima del piloto usa una sola fila.

### 3.3 CRM

#### `contactos`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `canal_id` | uuid | NN | — | FK `canales` RESTRICT. Un contacto es una persona **en un canal** |
| `id_externo` | text | sí | — | `wa_id` (teléfono) en WhatsApp; ID de sesión en `web_prueba`. NULL solo tras anonimizar |
| `nombre_perfil` | text | sí | NULL | Nombre del perfil de WhatsApp. Llega con cada mensaje; el webhook lo actualiza si cambió (H1) |
| `nombre` | text | sí | NULL | Nombre que el contacto dio (`registrar_dato(nombre)` o el agente) |
| `anonimizado_en` | timestamptz | sí | NULL | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(canal_id, id_externo)` (los NULL no chocan). `CHECK (anonimizado_en IS NOT NULL OR
id_externo IS NOT NULL)` y `CHECK (anonimizado_en IS NULL OR (id_externo IS NULL AND nombre IS NULL
AND nombre_perfil IS NULL))`. Escribe: webhook (alta), worker del bot (`nombre`), agente (`nombre`),
sistema (anonimización).

#### `contacto_etiquetas`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `tenant_id` | uuid | NN | — | |
| `contacto_id` | uuid | NN | — | FK `contactos` RESTRICT |
| `etiqueta_id` | uuid | NN | — | FK `etiquetas` RESTRICT |
| `agregada_por_tipo` | text | NN | — | `bot`, `agente` |
| `agregada_por_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT; NN si la agregó un agente |
| `creado_en` | timestamptz | NN | now() | |

PK `(tenant_id, contacto_id, etiqueta_id)`: repetir una etiqueta no cambia nada (Fase 2, sección 6).
Escribe: worker del bot (`etiquetar`, solo agrega) y agente (agrega y quita; quitar borra la fila y
deja un evento).

#### `leads`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `contacto_id` | uuid | NN | — | FK `contactos` RESTRICT |
| `canal_origen_id` | uuid | NN | — | FK `canales` RESTRICT. Canal donde nació el lead |
| `origen` | text | NN | `'desconocido'` | `anuncio_meta`, `texto_origen`, `mencionado`, `desconocido` |
| `texto_origen_id` | uuid | sí | NULL | FK `textos_origen` RESTRICT. Cuando `origen = texto_origen` |
| `origen_detalle` | text | sí | NULL | Lo que dijo el contacto cuando `origen = mencionado` |
| `anuncio_id_externo` | text | sí | NULL | `referral.source_id` de Meta |
| `anuncio_url` | text | sí | NULL | `referral.source_url` |
| `anuncio_titulo` | text | sí | NULL | `referral.headline` |
| `etapa` | text | NN | `'nuevo'` | `nuevo`, `consulta`, `calificado`, `listo_para_comprar`, `ganado`, `perdido` |
| `etapa_alcanzada` | text | NN | `'nuevo'` | `nuevo`, `consulta`, `calificado`, `listo_para_comprar`, `ganado`. No incluye `perdido` (E3: alcanzada `consulta`) |
| `en_consulta_en` | timestamptz | sí | NULL | Primera entrada a cada etapa. `nuevo` es `creado_en` |
| `en_calificado_en` | timestamptz | sí | NULL | |
| `en_listo_en` | timestamptz | sí | NULL | |
| `en_ganado_en` | timestamptz | sí | NULL | |
| `en_perdido_en` | timestamptz | sí | NULL | |
| `clasificacion` | text | sí | NULL | `caliente`, `tibio`, `frio`, `no_es_lead`. NULL hasta el primer lote con contenido |
| `motivo_no_compra` | text | sí | NULL | `precio`, `compro_en_otro_lado`, `no_le_sirve`, `sin_respuesta`, `otro` |
| `ultima_actividad_en` | timestamptz | NN | now() | Último mensaje de cualquier conversación del lead, o momento en que una conversación salió de `esperando_humano` o `humano` (vuelta al bot o cierre). Para el cierre a los 30 días (H5, H14) |
| `cerrado_en` | timestamptz | sí | NULL | Se completa al entrar en `ganado` o `perdido`, o al clasificarse `no_es_lead` |
| `creado_en` | timestamptz | NN | now() | Entrada a `nuevo` |

PK `id`. Restricciones:
- Índice único parcial `(tenant_id, contacto_id) WHERE cerrado_en IS NULL` **[PG]**: un solo lead
  abierto por contacto.
- `CHECK ((cerrado_en IS NOT NULL) = (etapa IN ('ganado', 'perdido') OR clasificacion =
  'no_es_lead'))`. Un lead `no_es_lead` se cierra sin cambiar de etapa, para no contarlo como venta
  perdida en la conversión (H5).
- `CHECK (etapa <> 'perdido' OR motivo_no_compra IS NOT NULL)`: obligatorio en `perdido`.
- `CHECK (origen <> 'texto_origen' OR texto_origen_id IS NOT NULL)`.

Escribe: webhook (crea con origen y anuncio; actualiza `ultima_actividad_en`), worker del bot
(`mover_etapa`, `registrar_dato` de `clasificacion`, `motivo_no_compra` y `origen`; reapertura),
agente (etapa en ambos sentidos, incluido `ganado`), sistema (cierre por inactividad).

Cierres y reaperturas (H3, H5), todos con su fila en `eventos`:

- **Cierre por inactividad:** una tarea diaria cierra como `perdido`, con `motivo_no_compra =
  sin_respuesta` y actor sistema, los leads abiertos con `ultima_actividad_en` más vieja que
  `ajustes_cliente.lead_inactividad_dias`, salvo los que tienen una conversación en
  `esperando_humano` o `humano` (H14). Como las transiciones 10, 11, 13, 14 y 15 actualizan
  `ultima_actividad_en`, los 30 días empiezan a contar cuando la conversación vuelve al bot o se
  cierra.
- **`no_es_lead`:** al registrar esa clasificación se completa `cerrado_en`.
- **Reapertura desde `perdido`** (H3, H13): si llega un lote en una conversación abierta cuyo
  lead está en `perdido`, el worker, antes de llamar a la IA, vuelve el lead a la etapa previa (el
  `valor_anterior` del último evento de etapa) y pone `motivo_no_compra` y `cerrado_en` en NULL.
  Deja un evento `reapertura` con actor sistema, `valor_anterior` = el motivo de no compra (por
  ejemplo `precio`) y `valor_nuevo` = la etapa a la que vuelve. Así se mide cuántos perdidos por
  cada motivo volvieron. Es la única vuelta atrás que no hace un agente. En ese mismo lote el bot
  puede avanzar la etapa con la regla normal (solo hacia adelante); no reevalúa desde cero.
- **Reapertura de `no_es_lead`** (H12): si en una conversación abierta el bot registra otra
  clasificación sobre un lead cerrado como `no_es_lead`, se reabre el mismo lead (`cerrado_en` en
  NULL) con un evento `reapertura` (`valor_anterior = no_es_lead`, `valor_nuevo` = la etapa actual)
  además del evento de clasificación. Nunca se crean dos leads para una persona en una conversación.
- **Lead en `ganado` con la conversación abierta:** no se reabre. El bot lo trata como postventa:
  `etiquetar`, `anotar`, `responder` y `derivar` funcionan; `registrar_dato` y `mover_etapa` sobre
  un lead `ganado` se rechazan.

#### `datos_lead`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `lead_id` | uuid | NN | — | FK `leads` RESTRICT |
| `campo_id` | uuid | NN | — | FK `campos_calificacion` RESTRICT |
| `valor` | text | NN | — | Validado contra `tipo` y `opciones_campo` al escribir |
| `registrado_por_tipo` | text | NN | — | `bot`, `agente` |
| `actualizado_en` | timestamptz | NN | now() | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(lead_id, campo_id)`. Escribe: worker del bot (`registrar_dato`) y agente. Cambiar un
valor actualiza la fila y deja el anterior en `eventos`.

#### `notas`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `lead_id` | uuid | NN | — | FK `leads` RESTRICT |
| `conversacion_id` | uuid | sí | NULL | FK `conversaciones` RESTRICT. En qué conversación se escribió |
| `tipo` | text | NN | — | `nota`, `resumen_derivacion` |
| `texto` | text | sí | — | NULL solo tras anonimizar |
| `autor_tipo` | text | NN | — | `bot`, `agente` |
| `autor_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT; NN si `autor_tipo = agente` |
| `uso_herramienta_id` | uuid | sí | NULL | FK `usos_herramienta` RESTRICT; NN si la escribió el bot |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Escribe: worker del bot (`anotar`, `derivar`) y agente. Visible solo para usuarios del
cliente; nunca se envía al contacto.

### 3.4 Atención

#### `conversaciones`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `contacto_id` | uuid | NN | — | FK `contactos` RESTRICT |
| `lead_id` | uuid | NN | — | FK `leads` RESTRICT. Toda conversación atiende un lead |
| `canal_id` | uuid | NN | — | FK `canales` RESTRICT |
| `estado` | text | NN | — | `bot`, `esperando_humano`, `humano`, `cerrada` |
| `asignado_a_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT |
| `ultimo_mensaje_en` | timestamptz | NN | now() | Último mensaje de cualquiera: inactividad y orden de la bandeja |
| `ultimo_entrante_en` | timestamptz | sí | NULL | Último mensaje del contacto: ventana de 24 h |
| `motivo_cierre` | text | sí | NULL | `inactividad`, `agente` |
| `cerrada_en` | timestamptz | sí | NULL | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Restricciones:
- Índice único parcial `(tenant_id, contacto_id) WHERE estado <> 'cerrada'` **[PG]**: una sola
  conversación abierta por contacto. También frena una carrera entre dos webhooks simultáneos.
- `CHECK ((estado = 'cerrada') = (cerrada_en IS NOT NULL))` y lo mismo con `motivo_cierre`.

Escribe: webhook (crea; actualiza `ultimo_*`), worker del bot (estado por `derivar`), agente (tomar,
asignar, devolver, cerrar), sistema (inactividad, tope del plan).

#### `mensajes`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `conversacion_id` | uuid | NN | — | FK `conversaciones` RESTRICT |
| `canal_id` | uuid | NN | — | FK `canales` RESTRICT. Repite el de la conversación para filtrar sin join |
| `direccion` | text | NN | — | `entrante`, `saliente` |
| `emisor_tipo` | text | NN | — | `contacto`, `bot`, `agente`, `sistema` |
| `emisor_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT; NN si `emisor_tipo = agente` |
| `tipo_contenido` | text | NN | — | `texto`, `audio`, `imagen`, `video`, `documento`, `sticker`, `reaccion`, `ubicacion`, `contacto`, `plantilla`, `otro` |
| `texto` | text | sí | NULL | Texto, pie de imagen o emoji de la reacción. NULL tras anonimizar |
| `media_id_externo` | text | sí | NULL | ID del medio en Meta. La v1 no descarga ni guarda archivos |
| `media_mime` | text | sí | NULL | |
| `plantilla_id` | uuid | sí | NULL | FK `plantillas` RESTRICT; NN si `tipo_contenido = plantilla` |
| `id_externo` | text | sí | NULL | `wamid` de Meta (o ID del chat de prueba). En salientes se completa al enviar |
| `clave_idempotencia` | uuid | sí | NULL | NN en salientes. Se genera al crear la fila y se reutiliza en cada reintento |
| `estado_entrega` | text | sí | NULL | Salientes: `pendiente`, `enviado`, `entregado`, `leido`, `fallido` |
| `estado_entrega_en` | timestamptz | sí | NULL | |
| `error_codigo` | text | sí | NULL | Código de error de Meta, sin datos personales |
| `momento` | timestamptz | NN | — | Hora del mensaje: la de Meta en entrantes; la de creación en salientes |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Restricciones:
- Único `(canal_id, id_externo)`: un reintento del webhook con el mismo `wamid` choca y se ignora.
- Único `clave_idempotencia`: un envío propio reintentado actualiza la misma fila.
- `CHECK ((direccion = 'entrante') = (emisor_tipo = 'contacto'))`.
- `CHECK ((direccion = 'saliente') = (clave_idempotencia IS NOT NULL AND estado_entrega IS NOT NULL))`.

Los estados de entrega solo avanzan (`pendiente` < `enviado` < `entregado` < `leido`; `fallido` desde
cualquiera). El webhook actualiza con `WHERE` sobre el orden, así un estado repetido o que llega
tarde no cambia nada: no hace falta otra tabla para su idempotencia.

Escribe: webhook (entrantes y estados de entrega), worker del bot (salientes del bot, en estado
`pendiente`), agente (salientes del agente), sistema (envío a Meta, mensaje fijo de fuera de horario).

#### `derivaciones`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `conversacion_id` | uuid | NN | — | FK `conversaciones` RESTRICT |
| `lead_id` | uuid | NN | — | FK `leads` RESTRICT |
| `motivo` | text | NN | — | `pide_humano`, `compra`, `dato_faltante`, `postventa`, `trabado` (bot); `tope_plan`, `falla_bot` (sistema) |
| `origen` | text | NN | — | `bot`, `sistema` |
| `uso_herramienta_id` | uuid | sí | NULL | FK `usos_herramienta` RESTRICT; NN si `origen = bot` |
| `nota_resumen_id` | uuid | sí | NULL | FK `notas` RESTRICT. NULL en `tope_plan` (no hay resumen del bot) |
| `fuera_de_horario` | boolean | NN | — | |
| `ultimo_aviso_en` | timestamptz | NN | now() | Para no repetir avisos más de uno cada `recordatorio_min` |
| `recordatorio_en` | timestamptz | sí | NULL | Cuándo se envió el recordatorio |
| `aviso_admin_en` | timestamptz | sí | NULL | Cuándo se avisó al administrador |
| `alerta_olvido_en` | timestamptz | sí | NULL | Última alerta al administrador por derivación sin tomar después de `derivacion_olvidada_h` (H14) |
| `resolucion` | text | sí | NULL | `tomada`, `devuelta_ia`, `cerrada` |
| `resuelta_por_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT |
| `resuelta_en` | timestamptz | sí | NULL | |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único parcial `(tenant_id, conversacion_id) WHERE resuelta_en IS NULL` **[PG]**: una
derivación pendiente por conversación. `CHECK ((origen = 'bot') = (motivo IN ('pide_humano', 'compra',
'dato_faltante', 'postventa', 'trabado')))`. Escribe: worker del bot (`derivar`), sistema (tope,
falla de `derivar`, recordatorios), agente (resolución).

#### `notificaciones`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `usuario_id` | uuid | NN | — | FK `usuarios` RESTRICT. Destinatario |
| `tipo` | text | NN | — | `derivacion`, `recordatorio`, `aviso_admin`, `derivacion_olvidada`, `mensaje_en_espera`, `uso_80`, `uso_100` |
| `canal` | text | NN | — | `panel`, `email` |
| `derivacion_id` | uuid | sí | NULL | FK `derivaciones` RESTRICT |
| `conversacion_id` | uuid | sí | NULL | FK `conversaciones` RESTRICT |
| `programada_para` | timestamptz | NN | now() | Fuera de horario, los emails se programan para la apertura |
| `estado` | text | NN | `'pendiente'` | `pendiente`, `enviada`, `fallida` |
| `enviada_en` | timestamptz | sí | NULL | |
| `leida_en` | timestamptz | sí | NULL | Solo panel |
| `clave_idempotencia` | text | NN | — | Por ejemplo `derivacion:{id}:{usuario}:{canal}` |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `clave_idempotencia`. No guarda el texto del aviso: se arma al enviarlo desde las
filas referidas, así no copia datos personales. Al abrir el negocio, el sistema junta los emails
pendientes de cada usuario en uno solo con el total (Fase 2, sección 5). Escribe: sistema; el agente
marca `leida_en`.

### 3.5 IA y registro

#### `turnos`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `conversacion_id` | uuid | NN | — | FK `conversaciones` RESTRICT |
| `lead_id` | uuid | NN | — | FK `leads` RESTRICT |
| `config_bot_id` | uuid | NN | — | FK `configuraciones_bot` RESTRICT. Versión con que respondió |
| `modelo` | text | NN | — | Copia del modelo usado |
| `intento` | smallint | NN | 1 | 1 a 3. Sube cuando un mensaje nuevo descarta el intento anterior. Hasta el Hito 3 (sin regeneración) siempre vale 1 |
| `resultado` | text | NN | `'en_curso'` | `en_curso`, `enviado`, `sin_respuesta`, `descartado_mensaje_nuevo`, `descartado_agente`, `descartado_tope`, `error`. `descartado_mensaje_nuevo` y `descartado_tope` aparecen desde el Hito 3; `descartado_agente`, desde el Hito 2 |
| `negocio_abierto` | boolean | NN | — | Lo que el bot recibió como "está abierto" |
| `tokens_entrada` | integer | NN | 0 | Sin caché |
| `tokens_cache_escritura` | integer | NN | 0 | |
| `tokens_cache_lectura` | integer | NN | 0 | |
| `tokens_salida` | integer | NN | 0 | Incluye razonamiento |
| `costo_usd` | numeric(12,6) | NN | 0 | Calculado con `precios_modelo` vigente |
| `iniciado_en` | timestamptz | NN | now() | Cierre del lote |
| `terminado_en` | timestamptz | sí | NULL | |
| `error_detalle` | text | sí | NULL | Sin datos personales |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. `CHECK (intento BETWEEN 1 AND 3)`. Escribe: worker del bot. Un turno suma todas las llamadas
a la IA del mismo lote (el bucle de herramientas), por eso los tokens son totales. Un turno
descartado conserva tokens y costo: el gasto ocurrió.

#### `turno_mensajes`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `tenant_id` | uuid | NN | — | |
| `turno_id` | uuid | NN | — | FK `turnos` RESTRICT |
| `mensaje_id` | uuid | NN | — | FK `mensajes` RESTRICT. Solo entrantes |

PK `(tenant_id, turno_id, mensaje_id)`. Sin `creado_en`. Escribe: worker del bot. Es N:M porque un
lote descartado se vuelve a procesar ampliado: los mensajes del intento 1 entran también en el 2.
Antes del Hito 3 también se repite un mensaje cuando un turno termina en `error` y el lote se vuelve
a procesar; por eso la tabla se mantiene N:M desde el Hito 1.

#### `usos_herramienta`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `turno_id` | uuid | NN | — | FK `turnos` RESTRICT |
| `conversacion_id` | uuid | NN | — | FK `conversaciones` RESTRICT |
| `orden` | smallint | NN | — | Orden de la llamada dentro del turno |
| `herramienta` | text | NN | — | `responder`, `registrar_dato`, `etiquetar`, `mover_etapa`, `derivar`, `anotar` |
| `parametros` | jsonb | NN | — | **[PG]** Los parámetros tal como los mandó el bot |
| `resultado` | text | NN | — | `ok`, `rechazada`, `error`, `descartada` |
| `detalle` | text | sí | NULL | Motivo del rechazo o error devuelto al bot, sin datos personales |
| `mensaje_id` | uuid | sí | NULL | FK `mensajes` RESTRICT. Mensaje creado por `responder` |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Único: `(turno_id, orden)`. Escribe: worker del bot.

#### `eventos`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `tipo` | text | NN | — | `estado_conversacion`, `asignacion`, `etapa`, `clasificacion`, `motivo_no_compra`, `origen`, `dato`, `nombre`, `etiqueta_agregada`, `etiqueta_quitada`, `reapertura`, `contacto_anonimizado` |
| `conversacion_id` | uuid | sí | NULL | FK `conversaciones` RESTRICT |
| `lead_id` | uuid | sí | NULL | FK `leads` RESTRICT |
| `contacto_id` | uuid | sí | NULL | FK `contactos` RESTRICT |
| `campo_id` | uuid | sí | NULL | FK `campos_calificacion` RESTRICT; NN si `tipo = dato` |
| `transicion` | smallint | sí | NULL | 1 a 16, número de la Fase 2 (sección 7); NN si `tipo = estado_conversacion` |
| `valor_anterior` | text | sí | NULL | Estado, etapa, valor, usuario asignado o clave de etiqueta. En `reapertura`: motivo de no compra o `no_es_lead` |
| `valor_nuevo` | text | sí | NULL | En `reapertura`: etapa a la que vuelve el lead |
| `actor_tipo` | text | NN | — | `sistema`, `bot`, `agente`, `operador` |
| `actor_usuario_id` | uuid | sí | NULL | FK `usuarios` RESTRICT |
| `actor_operador_id` | uuid | sí | NULL | FK `operadores` RESTRICT |
| `uso_herramienta_id` | uuid | sí | NULL | FK `usos_herramienta` RESTRICT; NN si `actor_tipo = bot` |
| `creado_en` | timestamptz | NN | now() | Momento del cambio |

PK `id`. `CHECK (num_nonnulls(conversacion_id, lead_id, contacto_id) >= 1)` **[PG]**. Solo se
inserta: nunca se actualiza ni se borra, salvo los valores personales al anonimizar. Escribe: todos
los procesos, en la misma transacción que el cambio que registra.

### 3.6 Uso y evaluación

#### `uso_mensual`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `tenant_id` | uuid | NN | — | FK `clientes` RESTRICT |
| `periodo` | date | NN | — | Primer día del mes en la zona horaria del cliente |
| `conversaciones` | integer | NN | 0 | Conversaciones creadas, sin `web_prueba` |
| `tokens_entrada` | bigint | NN | 0 | |
| `tokens_cache_escritura` | bigint | NN | 0 | |
| `tokens_cache_lectura` | bigint | NN | 0 | |
| `tokens_salida` | bigint | NN | 0 | |
| `costo_ia_usd` | numeric(14,6) | NN | 0 | Incluye turnos descartados |
| `tope_conversaciones` | integer | NN | — | Copia del plan al abrir el mes; se actualiza si se amplía |
| `aviso_80_en` | timestamptz | sí | NULL | |
| `alcanzado_100_en` | timestamptz | sí | NULL | No NULL = bot pausado para ese cliente |
| `actualizado_en` | timestamptz | NN | now() | |

PK `(tenant_id, periodo)`. Sin `id`. Escribe: webhook (suma conversaciones), worker del bot (suma
tokens y costo al cerrar cada turno), sistema (ampliación de plan, conciliación nocturna).

#### `casos_evaluacion`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `conversacion_origen_id` | uuid | sí | NULL | FK `conversaciones` RESTRICT. Conversación real de la que salió |
| `transcripcion` | jsonb | NN | — | **[PG]** Lotes de mensajes ya anonimizados, sin nombres ni teléfonos |
| `esperado_etapa` | text | sí | NULL | Mismos valores que `leads.etapa` |
| `esperado_clasificacion` | text | sí | NULL | Mismos valores que `leads.clasificacion` |
| `esperado_motivo_derivacion` | text | sí | NULL | Motivos de bot de `derivaciones.motivo`, o `ninguna` |
| `criterios` | text | sí | NULL | Lo demás que se revisa: sin promesas sin fuente, sin preguntas repetidas |
| `activo` | boolean | NN | true | |
| `creado_por_operador_id` | uuid | NN | — | FK `operadores` RESTRICT |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Escribe: operador.

#### `ejecuciones_evaluacion`

| Columna | Tipo | Nulo | Defecto | Notas |
|---|---|---|---|---|
| `id`, `tenant_id` | uuid | NN | — | |
| `caso_id` | uuid | NN | — | FK `casos_evaluacion` RESTRICT |
| `corrida_id` | uuid | NN | — | Agrupa las ejecuciones de una misma corrida |
| `config_bot_id` | uuid | NN | — | FK `configuraciones_bot` RESTRICT |
| `modelo` | text | NN | — | |
| `obtenido_etapa` | text | sí | NULL | |
| `obtenido_clasificacion` | text | sí | NULL | |
| `obtenido_motivo_derivacion` | text | sí | NULL | |
| `aprobado` | boolean | NN | — | |
| `observaciones` | text | sí | NULL | |
| `costo_usd` | numeric(12,6) | NN | 0 | No suma a `uso_mensual` |
| `creado_en` | timestamptz | NN | now() | |

PK `id`. Escribe: operador (comando de evaluación).

## 4. Aislamiento por cliente

Tres barreras, de la más fuerte a la más blanda:

1. **Integridad en la base.** Las 27 tablas de cliente tienen `tenant_id NOT NULL`, aunque se pueda
   deducir por la relación. Toda FK entre ellas es compuesta `(tenant_id, x_id) → (tenant_id, id)`:
   la base rechaza una conversación de un cliente que apunte a un contacto de otro. Ningún bug de la
   aplicación puede mezclar filas.
2. **Row Level Security [PG].** Cada tabla de cliente tiene una política `USING (tenant_id =
   current_setting('app.tenant_id')::uuid)`. La aplicación se conecta con un rol sin `BYPASSRLS` y
   fija `app.tenant_id` al comienzo de cada transacción (`SET LOCAL`). Una consulta que olvida el
   filtro devuelve cero filas, no las de otro cliente. Si la Fase 4 elige otra base, esta barrera se
   reemplaza por la 3 y por tests de aislamiento.
3. **Capa de acceso a datos.** Toda consulta de cliente recibe el `tenant_id` como argumento
   obligatorio. Los tests incluyen un caso de dos clientes que verifica que ninguna consulta cruza.

Todos los índices de tablas de cliente empiezan por `tenant_id`, salvo los únicos globales que
resuelven el cliente (abajo).

**Accesos sin cliente fijado**, cada uno con una función o rol propio y acotado:

- El webhook recibe el `phone_number_id` y busca `canales (tipo, id_externo)` para saber el
  `tenant_id`. Lee solo `id` y `tenant_id` de esa fila; desde ahí fija el cliente.
- Las tareas programadas (inactividad, recordatorios, apertura, tope, envío de notificaciones)
  recorren `clientes` y procesan cada uno con su `tenant_id` fijado.
- El panel del operador lee todos los clientes con un rol de plataforma; sus acciones quedan en
  `eventos` con `actor_operador_id`.

**Tablas de plataforma, sin `tenant_id`:** `clientes` (su `id` es el `tenant_id`), `planes`,
`operadores`, `precios_modelo`, `sesiones`. Ninguna guarda datos de contactos. `sesiones` apunta a
`usuarios`, que sí es de cliente; solo la lee y escribe la autenticación con el rol de plataforma.

## 5. Campos propios de cada cliente

Los datos de calificación cambian entre clientes (Olivetti pide `uso` y `localidad`; otro negocio
pedirá otros). Alternativas:

| Opción | A favor | En contra |
|---|---|---|
| **A. Columnas en `leads`** | Tipos y consultas directas | Imposible con varios clientes en una tabla: cada campo nuevo es una migración |
| **B. `jsonb` en `leads`** [PG] | Una sola fila por lead; flexible | Validación solo en la app; el historial va igual a otra tabla; borrar solo los campos personales obliga a reescribir el documento; atado a PostgreSQL |
| **C. Definición + tabla de valores** (`campos_calificacion` + `opciones_campo` + `datos_lead`) | Portable; la FK al campo impide valores huérfanos; `UNIQUE (lead_id, campo_id)` impide duplicados; filtrar por "uso = comercio" usa un índice común; anonimizar es borrar filas con `es_personal` | Mostrar el lead requiere juntar filas (pocas: un lead tiene menos de diez datos) |

**Elegida: C.** La definición ya tenía que ser una tabla (nombre, tipo, obligatorio, orden y valores
permitidos, según la Fase 2), y con C el historial (`eventos.campo_id`) y el borrado de datos
personales se hacen por campo sin lógica especial.

Qué queda como columna fija y por qué:

- `leads.clasificacion`, `leads.motivo_no_compra`, `leads.origen`: valores de plataforma que usan
  los reportes y las restricciones (`motivo_no_compra` obligatorio en `perdido`).
- `contactos.nombre`: es de la persona, no de una oportunidad; sirve para todos sus leads.
- `producto_interes` va en `datos_lead` como campo de plataforma porque su tipo cambia por cliente
  (texto libre o lista de productos).

`registrar_dato(campo, valor)` resuelve así: `clasificacion`, `motivo_no_compra` y `origen` →
columna de `leads`; `nombre` → `contactos.nombre`; cualquier otra clave → `datos_lead`, validada
contra `campos_calificacion` y `opciones_campo`. Una clave desconocida o un valor no permitido se
rechaza y el error vuelve al bot.

Para no repetir preguntas entre leads del mismo contacto (Fase 2, sección 2), el worker arma el
contexto con `datos_lead` del lead actual y de los anteriores del contacto, y con las notas
recientes (donde el bot anota lo que el contacto se negó a dar).

## 6. Historial y auditoría

El estado actual vive en la fila (`conversaciones.estado`, `leads.etapa`, …) y cada cambio deja una
fila en `eventos`, escrita en la misma transacción.

**Alternativas.** Una tabla de historial por entidad (`historial_estados`, `historial_etapas`,
`historial_asignaciones`) da columnas tipadas; una sola tabla `eventos` con `tipo`, valor anterior
y valor nuevo permite reconstruir una conversación con una consulta ordenada por tiempo y agregar un
tipo nuevo sin tabla nueva. **Elegida: una sola `eventos`.** Las métricas que necesitan velocidad
(fecha de cada etapa) tienen además columnas en `leads`, así no dependen de recorrer eventos.

Qué se registra y dónde:

| Hecho | Dónde |
|---|---|
| Cambio de estado de conversación | `eventos` tipo `estado_conversacion`, con `transicion` y actor |
| Asignación o reasignación | `eventos` tipo `asignacion` (valor anterior y nuevo = usuario) |
| Cambio de etapa | `leads.etapa`, `leads.etapa_alcanzada`, `leads.en_*_en` + `eventos` tipo `etapa` |
| Clasificación, motivo de no compra, origen | Columna en `leads` + `eventos` del tipo correspondiente |
| Reapertura del lead (desde `perdido` o `no_es_lead`) | `leads.cerrado_en` en NULL + `eventos` tipo `reapertura` con el motivo anterior |
| Cierre del lead por inactividad | `leads` + `eventos` tipo `etapa` y `motivo_no_compra` (actor sistema) |
| Derivación olvidada | `derivaciones.alerta_olvido_en` + `notificaciones` `derivacion_olvidada` |
| Dato de calificación | `datos_lead` + `eventos` tipo `dato` con `campo_id` |
| Etiqueta puesta o quitada | `contacto_etiquetas` + `eventos` tipo `etiqueta_agregada` / `etiqueta_quitada` |
| Turno de IA (incluidos los descartados) | `turnos` + `turno_mensajes` |
| Uso de herramienta | `usos_herramienta`; sus efectos llevan `uso_herramienta_id` en `eventos`, `notas` y `derivaciones` |
| Derivación, avisos y resolución | `derivaciones` + `notificaciones` |
| Mensajes y su entrega | `mensajes` |
| Anonimización | `eventos` tipo `contacto_anonimizado`, sin datos personales |

**Reconstruir una conversación:** unir, ordenados por tiempo, `mensajes`, `turnos`,
`usos_herramienta` y `eventos` de esa `conversacion_id`. Desde un turno se ve qué mensajes entraron
(`turno_mensajes`), con qué versión de prompt respondió (`config_bot_id`), qué herramientas llamó y
qué cambió cada una.

**Efectos de un turno descartado** (confirmado, H2). El worker valida cada herramienta contra el estado al momento de
la llamada (por ejemplo, rechaza `mover_etapa` hacia atrás) pero aplica los cambios al terminar el
turno, en una transacción que primero verifica que la conversación siga en `bot` y que no haya
mensajes nuevos. Si el turno se descarta, sus `usos_herramienta` quedan con `resultado =
descartada`, no se aplica ningún efecto y el costo queda en `turnos`. El intento siguiente vuelve a
decidir con el lote ampliado.

**Hitos 1 y 2, sin regeneración.** La transacción final verifica que la conversación siga en `bot`
y que ningún mensaje del lote ya esté en otro turno confirmado, pero **no** descarta por mensajes
nuevos: confirma y envía, y los mensajes que llegaron mientras generaba forman el lote siguiente. En
el Hito 1 no hay descarte por agente (la bandeja mínima no toma conversaciones en `bot`); aparece en
el Hito 2. Las reglas de descarte de arriba no cambian: se activan al llegar cada hito.

### Las 16 transiciones

| # | De → a | Dónde se registra |
|---|---|---|
| 1 | (ninguna) → `bot` | Fila nueva en `conversaciones` + `eventos` (`transicion = 1`, anterior NULL, actor sistema) |
| 2 | (ninguna) → `esperando_humano` | Igual con `transicion = 2` + `derivaciones` (`tope_plan`) |
| 3 | `bot` → `bot` | `turnos` con `resultado = enviado` o `sin_respuesta` (no cambia el estado, no hay evento) |
| 4 | `bot` → `esperando_humano` | `eventos` (4, actor bot, `uso_herramienta_id` del `derivar`) + `derivaciones` |
| 5 | `bot` → `humano` | `eventos` (5, actor agente) + `eventos` `asignacion`; el turno en curso termina `descartado_agente` |
| 6 | `bot` → `esperando_humano` | `eventos` (6, actor sistema) + `derivaciones` (`tope_plan`); turno en curso `descartado_tope` |
| 7 | `bot` → `cerrada` | `eventos` (7, sistema) + `conversaciones.motivo_cierre = inactividad` |
| 8 | `bot` → `cerrada` | `eventos` (8, agente) + `motivo_cierre = agente` |
| 9 | `esperando_humano` → `humano` | `eventos` (9) + `eventos` `asignacion` + `derivaciones.resolucion = tomada` |
| 10 | `esperando_humano` → `bot` | `eventos` (10) + `derivaciones.resolucion = devuelta_ia` |
| 11 | `esperando_humano` → `cerrada` | `eventos` (11) + `derivaciones.resolucion = cerrada` |
| 12 | `esperando_humano` → `esperando_humano` | `mensajes` (entrante) o recordatorio: `derivaciones.ultimo_aviso_en`, `recordatorio_en`, `aviso_admin_en` + `notificaciones` |
| 13 | `humano` → `bot` | `eventos` (13) + `eventos` `asignacion` a NULL |
| 14 | `humano` → `cerrada` | `eventos` (14, agente) |
| 15 | `humano` → `cerrada` | `eventos` (15, sistema) |
| 16 | `humano` → `humano` | `mensajes` |

### Las 6 herramientas

| Herramienta | Registro de la llamada | Efecto guardado en |
|---|---|---|
| `responder` | `usos_herramienta` | `mensajes` saliente (`emisor_tipo = bot`, `pendiente`); `usos_herramienta.mensaje_id`. Si se descarta, sin mensaje |
| `registrar_dato` | `usos_herramienta` | `datos_lead`, `leads.clasificacion` / `motivo_no_compra` / `origen` o `contactos.nombre` + `eventos` |
| `etiquetar` | `usos_herramienta` | `contacto_etiquetas` + `eventos` (solo si la etiqueta era nueva) |
| `mover_etapa` | `usos_herramienta` | `leads.etapa`, `etapa_alcanzada`, `en_*_en`, `cerrado_en` + `eventos`; rechazo en `resultado = rechazada` |
| `derivar` | `usos_herramienta` | `notas` (`resumen_derivacion`), `derivaciones`, `conversaciones.estado` + `eventos`, `notificaciones` |
| `anotar` | `usos_herramienta` | `notas` (`nota`) |

## 7. Uso y planes

El uso sale de `uso_mensual`, una fila por cliente y mes, que se actualiza con sumas atómicas. Nunca
se cuenta sobre `mensajes` ni `conversaciones` en el camino de un mensaje.

**Por hito.** Desde el Hito 1 se suman conversaciones (paso 1 de abajo), tokens y costo. En el Hito 2
se agrega un reporte mensual para el cobro manual. Los pasos 2 a 4 (nacer en `esperando_humano`,
avisos de 80 % y 100 %, transición 6) entran en el Hito 3: hasta entonces toda conversación nace en
`bot` y `aviso_80_en` y `alcanzado_100_en` quedan en NULL.

**Conversaciones.** Al crear una conversación (fuera de `web_prueba`), en la misma transacción:

1. Se suma 1 con un upsert sobre `(tenant_id, periodo)` [PG: `INSERT … ON CONFLICT DO UPDATE …
   RETURNING`]; si la fila del mes no existía se crea con el tope del plan. Devuelve el conteo nuevo,
   el tope y los dos avisos.
2. Si el conteo anterior era menor que el tope, la conversación nace en `bot` (transición 1). Si ya
   era igual o mayor, nace en `esperando_humano` (transición 2).
3. **80 %:** si conteo ≥ 0,8 × tope, `UPDATE … SET aviso_80_en = now() WHERE aviso_80_en IS NULL`.
   Solo la transacción que actualiza la fila crea las `notificaciones` `uso_80` a los
   administradores: el aviso sale una vez aunque lleguen dos conversaciones juntas.
4. **100 %:** cuando llega una conversación con el conteo anterior ya igual al tope (el bot atendió
   exactamente las del plan), `UPDATE … SET alcanzado_100_en = now() WHERE alcanzado_100_en IS NULL`.
   Quien lo actualiza encola la tarea que aplica la transición 6 a las conversaciones en `bot` y
   avisa `uso_100`.

**Gasto de IA.** Al terminar cada turno, con cualquier resultado, se suman tokens y `costo_usd` a la
fila del mes. Los turnos descartados cuentan.

**Mes.** Mes calendario en la zona horaria del cliente. El primer mensaje del mes crea la fila nueva
con avisos en NULL: el bot vuelve a atender conversaciones nuevas. Las que pasaron a
`esperando_humano` por tope siguen ahí hasta que un agente las resuelva.

**Ampliar el plan.** El operador cambia `clientes.plan_id`; en la misma transacción actualiza
`uso_mensual.tope_conversaciones` del mes y, si el conteo queda por debajo del nuevo tope, pone
`alcanzado_100_en` y (si corresponde) `aviso_80_en` en NULL.

**Conciliación.** Una tarea nocturna recalcula el mes desde `conversaciones` y `turnos` (índices de
la sección 8) y registra en logs cualquier diferencia. Es una verificación, no la fuente.

**Panel de uso.** Lee `uso_mensual` por PK (mes actual) y por rango de `periodo` (historial).

## 8. Consultas clave e índices

Todas las tablas de cliente tienen el índice de `UNIQUE (tenant_id, id)`. PostgreSQL no indexa las
FK solas; se indexan las que se usan para buscar (las de la tabla).

| # | Consulta | Índice que la sostiene |
|---|---|---|
| 1 | Bandeja: conversaciones derivadas (`esperando_humano`, `humano`) del cliente, más recientes primero | `conversaciones (tenant_id, estado, ultimo_mensaje_en DESC)` |
| 2 | Bandeja completa: mis asignadas abiertas | `conversaciones (tenant_id, asignado_a_usuario_id, ultimo_mensaje_en DESC) WHERE estado <> 'cerrada'` [PG parcial] |
| 3 | Webhook: cliente y canal por `phone_number_id` | Único `canales (tipo, id_externo)` |
| 4 | Webhook: contacto por número | Único `contactos (canal_id, id_externo)` |
| 5 | Conversación abierta de un contacto | Único parcial `conversaciones (tenant_id, contacto_id) WHERE estado <> 'cerrada'` |
| 6 | Lead abierto de un contacto | Único parcial `leads (tenant_id, contacto_id) WHERE cerrado_en IS NULL` |
| 7 | Leads anteriores del contacto y sus datos (no repetir preguntas) | `leads (tenant_id, contacto_id, creado_en DESC)`; `datos_lead` único `(lead_id, campo_id)` |
| 8 | Ventana de 24 h | Sin índice: se lee `conversaciones.ultimo_entrante_en` de la fila ya abierta |
| 9 | Historial de mensajes de una conversación y armado del lote | `mensajes (tenant_id, conversacion_id, momento, id)` |
| 10 | Idempotencia de entrantes y estados de entrega por `wamid` | Único `mensajes (canal_id, id_externo)` |
| 11 | Reintento de envío propio | Único `mensajes (clave_idempotencia)` |
| 12 | Conversión por canal y origen en un rango de fechas | `leads (tenant_id, creado_en) INCLUDE (canal_origen_id, origen, etapa_alcanzada)` [PG `INCLUDE`] |
| 13 | Pipeline: leads por etapa | `leads (tenant_id, etapa, creado_en DESC)` |
| 14 | Uso del mes | PK `uso_mensual (tenant_id, periodo)` |
| 15 | Cierre por inactividad | `conversaciones (tenant_id, ultimo_mensaje_en) WHERE estado IN ('bot', 'humano')` [PG parcial] |
| 16 | Derivaciones sin tomar para recordatorios | `derivaciones (tenant_id, ultimo_aviso_en) WHERE resuelta_en IS NULL` [PG parcial] |
| 17 | Notificaciones por enviar | `notificaciones (tenant_id, programada_para) WHERE estado = 'pendiente'` [PG parcial] |
| 18 | Avisos sin leer en el panel de un usuario | `notificaciones (tenant_id, usuario_id, creado_en DESC) WHERE canal = 'panel' AND leida_en IS NULL` [PG parcial] |
| 19 | Reconstruir una conversación | `eventos (tenant_id, conversacion_id, creado_en)`; `turnos (tenant_id, conversacion_id, iniciado_en)`; `usos_herramienta` único `(turno_id, orden)` |
| 20 | Historial de un lead | `eventos (tenant_id, lead_id, creado_en)`; `notas (tenant_id, lead_id, creado_en DESC)` |
| 21 | Costo por cliente en un rango y conciliación | `turnos (tenant_id, iniciado_en)`; `conversaciones (tenant_id, creado_en)` |
| 22 | Contactos por etiqueta | `contacto_etiquetas (tenant_id, etiqueta_id)` |
| 23 | Leads por valor de un campo ("uso = comercio") | `datos_lead (tenant_id, campo_id, valor)` |
| 24 | Leads abiertos sin actividad para el cierre a los 30 días | `leads (tenant_id, ultima_actividad_en) WHERE cerrado_en IS NULL` [PG parcial] |
| 25 | Contactos cuyo plazo de retención venció (última conversación cerrada antes del plazo y ninguna abierta) | `conversaciones (tenant_id, contacto_id, cerrada_en)`; la conversación abierta, por la consulta 5 |
| 26 | Derivaciones sin tomar hace más de `derivacion_olvidada_h` | `derivaciones (tenant_id, creado_en) WHERE resuelta_en IS NULL` [PG parcial] |
| 27 | Reaperturas por motivo ("perdidos por precio que volvieron") | `eventos (tenant_id, tipo, creado_en)` |

Volumen estimado al tope del alcance (50.000 conversaciones/mes, 8 turnos): unos 400.000 turnos, 1
millón de mensajes, 1 millón de usos de herramienta y 500.000 eventos por mes. Cabe en PostgreSQL
sin particionar en la v1; si hiciera falta, `mensajes` y `eventos` se particionan por mes sin
cambiar columnas.

## 9. Datos personales

**Columnas con datos personales de contactos:**

| Tabla | Columnas |
|---|---|
| `contactos` | `id_externo` (teléfono), `nombre_perfil`, `nombre` |
| `mensajes` | `texto`, `media_id_externo` |
| `notas` | `texto` |
| `datos_lead` | `valor` de los campos con `es_personal = true` (por ejemplo `localidad`) |
| `leads` | `origen_detalle` |
| `usos_herramienta` | `parametros` de `responder`, `anotar`, `derivar` y `registrar_dato` |
| `eventos` | `valor_anterior` y `valor_nuevo` de los tipos `nombre`, `origen` y `dato` con campo personal |
| `casos_evaluacion` | Ninguna: la transcripción se anonimiza al crear el caso |

Datos personales de usuarios del cliente y operadores: `usuarios.email`, `usuarios.nombre`,
`operadores.email`, `operadores.nombre`, `sesiones.ip`, `sesiones.agente_usuario`. No se exponen al
contacto. Las sesiones se borran al vencer.

**Anonimizar un contacto a pedido** (Ley 25.326, derecho de supresión). Entra en el Hito 3; antes,
un pedido se resuelve aplicando estos mismos pasos a mano en la base. Lo pide el administrador del
cliente o el operador. En una transacción:

1. `contactos`: `id_externo`, `nombre_perfil` y `nombre` en NULL; `anonimizado_en = now()`.
2. `mensajes` de sus conversaciones: `texto` y `media_id_externo` en NULL.
3. `notas` de sus leads: `texto` en NULL.
4. `datos_lead` de sus leads con campo `es_personal`: se borran las filas.
5. `leads`: `origen_detalle` en NULL.
6. `usos_herramienta` de sus conversaciones: `parametros` queda solo con las claves, sin valores de
   texto libre.
7. `eventos` personales (tabla de arriba): valores en NULL.
8. `eventos`: una fila `contacto_anonimizado`, sin datos personales.
9. Las conversaciones abiertas se cierran (`motivo_cierre = agente`, actor quien lo pidió).

**Se conserva para métricas:** filas de contacto, lead, conversación, mensaje (hora, emisor, tipo,
estado de entrega), turno (tokens y costo), uso de herramienta (cuál y resultado), derivación (motivo
y tiempos) y evento (tipo, etapa, clasificación, momento); las etiquetas; `producto_interes` y los
campos no personales; `uso_mensual` entero. Por eso no hay borrados en cascada: la conversión, el
costo y el registro por turno siguen intactos.

Si la misma persona vuelve a escribir, el webhook no la encuentra (`id_externo` NULL) y crea un
contacto nuevo.

**Retención (H6, H15).** Si `ajustes_cliente.retencion_dias` no es NULL, una tarea diaria busca
los contactos sin conversación abierta cuya última conversación se cerró hace más de ese plazo
(consulta 25) y les aplica el mismo procedimiento de anonimización de arriba. Así la retención
cubre teléfono, nombres, datos de calificación personales, mensajes y notas, no solo los textos. Si
la consulta legal fija plazos distintos por tipo de dato, se agregan columnas de plazo en
`ajustes_cliente` sin tocar filas. Mientras tanto el plazo queda en NULL.

**Qué tiene que cubrir la consulta legal (H15):**

| Dato | Dónde está |
|---|---|
| Número de teléfono (dato personal por sí mismo) | `contactos.id_externo` |
| Nombre de perfil de WhatsApp y nombre dado por el contacto | `contactos.nombre_perfil`, `contactos.nombre`, eventos tipo `nombre` |
| Datos de calificación, en especial la localidad | `datos_lead`, eventos tipo `dato` |
| Notas y resúmenes de derivación, que suelen repetir datos del contacto | `notas.texto`, `usos_herramienta.parametros` |
| Mensajes | `mensajes.texto`, `media_id_externo` |
| Casos de evaluación, aunque estén anonimizados: validar que la anonimización alcance | `casos_evaluacion.transcripcion` |
| Respaldos: lo borrado en producción sigue en las copias hasta que rotan | Fuera de la base; plazo de rotación de respaldos |
| Lo que se envía al proveedor de IA y cuánto lo retiene | Fuera de la base; cada turno manda prompt, datos del lead y últimos mensajes |

**Respaldos.** Los datos borrados siguen en los respaldos hasta que vencen. Si se restaura uno, se
vuelven a aplicar las anonimizaciones posteriores a su fecha, que se listan desde `eventos` tipo
`contacto_anonimizado`.

**Logs.** Los logs referencian IDs (`tenant_id`, `conversacion_id`, `mensaje_id`), nunca teléfono,
nombre ni texto. `turnos.error_detalle` y `usos_herramienta.detalle` siguen la misma regla.

## 10. Secretos

| Secreto | Dónde vive | Cómo |
|---|---|---|
| Token de acceso de Meta de cada cliente | `canales.token_cifrado` | Cifrado en la aplicación (cifrado autenticado, por ejemplo AES-256-GCM) con una clave que no está en la base. `token_clave_version` indica con qué clave se cifró, para rotarla sin cortar el servicio |
| Clave de cifrado de tokens | Variable de entorno o gestor de secretos (Fase 4) | Nunca en la base ni en el repositorio |
| App secret de Meta (firma de webhooks) y verify token | Variables de entorno | Uno por aplicación de Meta, no por cliente |
| Clave del proveedor de IA | Variable de entorno | |
| Credenciales de la base y del servidor de email | Variables de entorno (URL) | |
| Contraseñas de usuarios y operadores | `usuarios.hash_contrasena`, `operadores.hash_contrasena` | Hash argon2id con sal, no cifrado reversible |
| Tokens de sesión | `sesiones.token_hash` | Solo el hash SHA-256; el token vive en la cookie `httpOnly` del navegador |

Reglas: el token descifrado solo existe en memoria del proceso que envía a Meta; no se loguea ni sale
por la API del panel. Los respaldos contienen solo el texto cifrado. Un token filtrado se revoca en
Meta y se reemplaza en `canales`; borrarlo no alcanza.

## 11. Evolución a la v1.1

Nada de esto se crea en la v1. Cada punto entra con columnas nulas, valores nuevos en un `CHECK` o
tablas nuevas, sin tocar filas existentes.

- **Instagram y Messenger.** `canales.tipo` suma `instagram` y `messenger`; `id_externo` guarda el ID
  de la cuenta o página. `contactos.id_externo` guarda el IGSID o PSID: un contacto sigue siendo una
  persona en un canal. `mensajes.tipo_contenido` suma los tipos propios (por ejemplo menciones en
  historias). La ventana sigue saliendo de `ultimo_entrante_en`; si Messenger necesita la etiqueta
  de agente humano (7 días), se agrega una columna nula en `conversaciones`. `leads.canal_origen_id`
  ya distingue el canal para la conversión. Si más adelante se quiere unir a la misma persona en
  varios canales, se agrega `personas` y `contactos.persona_id` nula.
- **Embedded Signup.** `canales` suma columnas nulas (estado del alta, ID del negocio de Meta, fecha
  de vencimiento del token). El token sigue en `token_cifrado`. Los canales cargados a mano no
  cambian.
- **Conocimiento desde archivos.** Tablas nuevas: `documentos_conocimiento` (archivo en
  almacenamiento de objetos, no en disco local) y `fragmentos_conocimiento` (texto y vector, por
  ejemplo con pgvector [PG]), ligadas a `configuraciones_bot`. El texto pegado de la v1 sigue en
  `configuraciones_bot.conocimiento`. Si se quiere saber qué fragmentos usó cada turno, una tabla
  `turno_fragmentos`.
- **ERP, Drive y Excel (pedido de Santino, fuera de la v1).** Tabla nueva `integraciones` (tipo,
  estado, credencial cifrada como los tokens de Meta). El stock en tiempo real entra como herramienta
  nueva (por ejemplo `consultar_stock`) y las fotos y videos de Drive como `enviar_medio`: ambas se
  suman al `CHECK` de `usos_herramienta.herramienta`, y un saliente con imagen o video ya cabe en
  `mensajes` (`tipo_contenido`, `media_id_externo`). Una lista de precios en Excel entra por
  conocimiento desde archivos. Con una herramienta de stock, el límite del bot ("no promete stock que
  no salga de una herramienta") se cumple sin derivar.

## 12. Trazabilidad

### Alcance: "Dentro de la v1"

| Fila del alcance | Dónde se guarda |
|---|---|
| Canales: WhatsApp Cloud API con plantillas | `canales` (`tipo = whatsapp`), `plantillas`, `mensajes.plantilla_id` |
| Canales: chat web de prueba | `canales` (`tipo = web_prueba`); no suma a `uso_mensual` |
| Alta: cliente y usuarios a mano | `clientes`, `usuarios`, `ajustes_cliente`, `etapas_cliente`, `etiquetas` y `campos_calificacion` sembrados |
| Alta: credenciales de WhatsApp por el operador | `canales.id_externo`, `waba_id`, `token_cifrado` |
| Entrada: agrupación de mensajes (15 s configurable) | `ajustes_cliente.agrupacion_seg`; `turno_mensajes`; `turnos.intento` |
| Bot: un agente por cliente, prompt y conocimiento | `configuraciones_bot` (versionada), `clientes.config_bot_activa_id`, `turnos.config_bot_id` |
| Bot: herramientas | `usos_herramienta` y efectos (sección 6) |
| Límites del bot | `configuraciones_bot.prompt`; auditables en `mensajes` + `turno_mensajes` + `usos_herramienta`; `contacto_etiquetas` (`manipulacion`) |
| Derivación: pausa la IA | `conversaciones.estado = esperando_humano`; `derivaciones` |
| Derivación: aviso en panel y por email | `notificaciones` (`panel`, `email`), `usuarios.de_guardia`, `usuarios.email` |
| Derivación: fuera de horario | `horarios_atencion`, `ajustes_cliente.zona_horaria`, `turnos.negocio_abierto`, `derivaciones.fuera_de_horario`, `notificaciones.programada_para` |
| Bandeja: tiempo real | Consultas 1 y 2; `notificaciones` de panel |
| Bandeja: asignar | `conversaciones.asignado_a_usuario_id` + `eventos` `asignacion` |
| Bandeja: cerrar | `conversaciones.estado`, `cerrada_en`, `motivo_cierre` + `eventos` |
| Bandeja: retomar la IA | `eventos` (transiciones 10 y 13), `derivaciones.resolucion = devuelta_ia` |
| Bandeja: plantilla fuera de 24 h | `conversaciones.ultimo_entrante_en`, `plantillas`, `mensajes.plantilla_id` |
| CRM: contactos | `contactos` |
| CRM: etiquetas | `etiquetas`, `contacto_etiquetas` |
| CRM: un pipeline | `leads.etapa`, `etapas_cliente` |
| CRM: notas | `notas` |
| CRM: canal y anuncio de origen | `leads.canal_origen_id`, `origen`, `texto_origen_id`, `anuncio_*` |
| CRM: etapa alcanzada y fechas | `leads.etapa_alcanzada`, `leads.en_*_en`, `eventos` tipo `etapa` |
| Planes: tope de conversaciones/mes | `planes.tope_conversaciones_mes`, `uso_mensual.tope_conversaciones` |
| Planes: aviso al 80 % | `uso_mensual.aviso_80_en`, `notificaciones` `uso_80` |
| Planes: al 100 % pausa el bot | `uso_mensual.alcanzado_100_en`, transiciones 2 y 6, `derivaciones` `tope_plan` |
| Control: registro por turno (modelo, tokens, costo) | `turnos`, `precios_modelo` |
| Control: panel de uso | `uso_mensual` |
| Evaluación: 30 a 50 conversaciones con resultado esperado | `casos_evaluacion`, `ejecuciones_evaluacion` |

### Requisitos no funcionales

| Requisito | Dónde |
|---|---|
| Datos aislados por cliente | Sección 4 |
| Firma de webhooks de Meta | App secret en variable de entorno (sección 10); no se guarda nada |
| Secretos cifrados | `canales.token_cifrado` (sección 10) |
| Logs sin datos personales | Sección 9; `error_detalle` y `detalle` sin datos personales |
| Respaldo diario | Fuera del modelo; la reaplicación de anonimizaciones usa `eventos` |
| p95 < 10 s después de la agrupación | `turnos.iniciado_en` (cierre del lote) contra `mensajes.momento` del saliente |
| Ley 25.326 | Sección 9 |

### Fase 2

| Elemento | Dónde |
|---|---|
| §1 Éxito de la conversación (sin promesas sin fuente, sin preguntas repetidas) | Revisión de `mensajes` y `usos_herramienta` por turno; `casos_evaluacion.criterios` |
| §1 Éxito del bot (derivaciones en `listo_para_comprar`, resueltas sin agente) | `derivaciones.motivo = compra`; conversaciones cerradas sin eventos de agente |
| §2 `origen` | `leads.origen`, `texto_origen_id`, `origen_detalle`, `anuncio_*` |
| §2 `producto_interes` | `datos_lead` (campo de plataforma), `opciones_campo` |
| §2 `clasificacion` | `leads.clasificacion` |
| §2 `nombre` | `contactos.nombre` |
| §2 `motivo_no_compra` | `leads.motivo_no_compra` |
| §2 Campos del cliente (nombre, tipo, valores, obligatorio, orden) | `campos_calificacion`, `opciones_campo`, `datos_lead` |
| §2 Datos ya dados en conversaciones anteriores | `datos_lead` de leads anteriores del contacto (consulta 7) |
| §2 Dato que el contacto se negó a dar | `notas` (vía `anotar`) |
| §3 Seis etapas, nombre visible | `leads.etapa`, `etapas_cliente` |
| §3 Etapa alcanzada y fecha de cada etapa | `leads.etapa_alcanzada`, `leads.en_*_en`, `eventos` |
| §3 Lead nuevo si el anterior está en `ganado` o `perdido` | `leads.cerrado_en` + único parcial |
| §4 Clasificación revisada por lote, registrada solo si cambia | `leads.clasificacion` + `eventos` `clasificacion` |
| §5 Motivos de derivación | `derivaciones.motivo` |
| §5 Resumen que recibe el agente | `notas` (`resumen_derivacion`) + datos de `leads`, `datos_lead`, `contacto_etiquetas` |
| §5 Agentes de guardia, el primero que la toma | `usuarios.de_guardia`; `conversaciones.asignado_a_usuario_id` |
| §5 Aviso por email acumulado fuera de horario | `notificaciones.programada_para` |
| §5 Recordatorio 10 min, administrador 30 min, aviso repetido máx. cada 10 min | `ajustes_cliente.*_min`, `derivaciones.recordatorio_en`, `aviso_admin_en`, `ultimo_aviso_en` |
| §6 Seis herramientas | Sección 6, tabla de herramientas |
| §6 Respuesta descartada y registrada | `usos_herramienta.resultado = descartada`, `turnos.resultado` |
| §6 Falla de `derivar` | `usos_herramienta.resultado = error` + `derivaciones` `falla_bot` |
| §7 Cuatro estados | `conversaciones.estado` |
| §7 16 transiciones | Sección 6, tabla de transiciones |
| §7 Agrupación y descarte hasta dos veces (descarte desde el Hito 3) | `turno_mensajes`, `turnos.intento`, `turnos.resultado` |
| §7 Bandeja mínima | Mismas tablas; sin asignación (`asignado_a_usuario_id` NULL) |
| §8 Audio, imagen, sticker, reacción | `mensajes.tipo_contenido`, `media_id_externo`; etiqueta `medio_no_texto` |
| §8 Insulto, manipulación | `contacto_etiquetas` (`insulto`, `manipulacion`) |
| §8 Fuera de tema tres lotes seguidos | `turno_mensajes` y `mensajes` de los últimos turnos; `leads.clasificacion` |
| §8 Vuelve después de días | Conversación nueva con el mismo `lead_id` si sigue abierto |
| §8 Ya compró | Lead anterior con `etapa = ganado`; lead nuevo |
| §8 Ventana de 24 h | `conversaciones.ultimo_entrante_en` |
| §8 Tope del plan; mensaje fijo fuera de horario | `uso_mensual`, `ajustes_cliente.mensaje_fuera_horario`, `mensajes.emisor_tipo = sistema` |
| §8 Mensajes mientras atiende un humano | `mensajes` sin `turno_mensajes` |
| §9 Prompt, conocimiento, pedir nombre | `configuraciones_bot` |
| §9 Lista de productos | `opciones_campo` de `producto_interes` |
| §9 Etiquetas propias y reservadas | `etiquetas.reservada` |
| §9 Horario y zona horaria | `horarios_atencion`, `ajustes_cliente.zona_horaria` |
| §9 Mensaje fijo de fuera de horario | `ajustes_cliente.mensaje_fuera_horario` |
| §9 Tiempos | `ajustes_cliente` |

### Decisiones H1 a H11

| Decisión | Dónde |
|---|---|
| H1 Nombre del perfil de WhatsApp | `contactos.nombre_perfil`; pregunta solo con `configuraciones_bot.pedir_nombre_al_derivar` |
| H2 Turno descartado sin efectos | `usos_herramienta.resultado = descartada` |
| H3 Reapertura desde `perdido`; `ganado` como postventa | `leads.etapa`, `cerrado_en`, `motivo_no_compra` + `eventos` tipo `etapa` (actor sistema); `usos_herramienta.resultado = rechazada` |
| H4 Motivos de sistema | `derivaciones.motivo` (`tope_plan`, `falla_bot`) |
| H5 Cierre a los 30 días y `no_es_lead` cerrado | `ajustes_cliente.lead_inactividad_dias`, `leads.ultima_actividad_en`, `leads.cerrado_en`, consulta 24 |
| H6 Retención configurable | `ajustes_cliente.retencion_dias`, consulta 25 |
| H7, H8 Tope y mes del plan | `uso_mensual` (sección 7) |
| H9 Clasificación vacía | `leads.clasificacion` NULL |
| H10 Email único | Único `usuarios.email` |
| H11 Campos sin versión | `campos_calificacion.activo`, `opciones_campo.activo`, FK RESTRICT |
| H12 Reapertura de `no_es_lead` | `leads.cerrado_en`, `leads.clasificacion` + `eventos` `reapertura` y `clasificacion` |
| H13 Motivo en el evento de reapertura | `eventos.valor_anterior` del tipo `reapertura`, consulta 27 |
| H14 No cerrar leads atendidos; alerta por derivación olvidada | `leads.ultima_actividad_en`; `ajustes_cliente.derivacion_olvidada_h`, `derivaciones.alerta_olvido_en`, `notificaciones` `derivacion_olvidada`, consulta 26 |
| H15 Alcance de la consulta legal | Sección 9; retención por contacto completo |
| §9 Textos de origen | `textos_origen` |

### Recorrido de las conversaciones de ejemplo

"Webhook inicial" = `contactos` (si no existe), `leads` (si no hay uno abierto), `conversaciones`,
`eventos` (transición 1 o 2), `uso_mensual.conversaciones + 1`, `mensajes` entrantes. Cada turno
deja `turnos`, `turno_mensajes` y un `usos_herramienta` por llamada; cada cambio deja su `eventos`;
cada `responder` deja un `mensajes` saliente que el sistema envía y el webhook actualiza con sus
estados de entrega. Abajo, solo lo propio de cada caso.

| Caso | Filas que se crean o cambian |
|---|---|
| **E1** Caliente, derivación por compra | Webhook inicial con `leads.origen = anuncio_meta` y `anuncio_*`; 2 entrantes en un lote. T1: `datos_lead` `producto_interes`; `leads.etapa`/`etapa_alcanzada = consulta`, `en_consulta_en`; `clasificacion = tibio`. T2: `datos_lead` `uso`, `localidad`; `calificado`, `en_calificado_en`. T3: `listo_para_comprar`, `en_listo_en`; `caliente`; saliente; `notas` resumen; `derivaciones` (`compra`); `conversaciones.estado = esperando_humano` (4); `notificaciones` panel + email a cada agente de guardia. El nombre ya está en `contactos.nombre_perfil` desde el primer mensaje (H1); el bot no lo pregunta. Un mensaje que llega en espera queda sin turno y renueva el aviso si pasaron 10 min (12) |
| **E2** Tibio | Webhook inicial. T1: `producto_interes = modelo A o B`, `consulta`, `tibio`. T2: `datos_lead` `uso = hogar`; `notas` (`anotar`); saliente. A las 72 h: `conversaciones.estado = cerrada`, `motivo_cierre = inactividad` (7). El lead sigue abierto en `consulta`, `tibio` |
| **E3** Frío y perdido | Webhook inicial. T1: `clasificacion = frio`. T2: `producto_interes`, `consulta`, `tibio`. T3: `frio`; `motivo_no_compra = precio`; `etapa = perdido`, `en_perdido_en`, `cerrado_en`; `etapa_alcanzada` queda `consulta`. La conversación sigue en `bot` hasta el cierre por inactividad (7). Si el contacto escribe antes, el lead vuelve a `consulta` (H3) |
| **E4** No es lead | Webhook inicial. T1: `contacto_etiquetas` `proveedor`; `clasificacion = no_es_lead`; `leads.cerrado_en` en el momento, etapa `nuevo` (H5); saliente. Cierre por inactividad (7) |
| **E5** Pide persona fuera de horario | Webhook inicial. T1 con `negocio_abierto = false`: saliente; `notas` resumen; `derivaciones` (`pide_humano`, `fuera_de_horario = true`); estado `esperando_humano` (4); `notificaciones` panel ahora y email con `programada_para` = apertura. Al abrir: un email por agente con el total. Agente toma: `estado = humano`, `asignado_a_usuario_id`, `derivaciones.resolucion = tomada` (9). `clasificacion` NULL (H9) |
| **E6** Agrupación con audio y sticker | Webhook inicial con 4 entrantes (`texto`, `audio` con `media_id_externo`, `sticker`, `texto`). Un turno con 4 filas en `turno_mensajes`. `contacto_etiquetas` `medio_no_texto`; `producto_interes = modelo B`; `consulta`; `tibio`; saliente |
| **E7** Manipulación | Webhook inicial. T1: `contacto_etiquetas` `manipulacion`; `producto_interes`; `consulta`; `tibio`; saliente. El intento queda en `mensajes` y en el turno |
| **E8** Ya compró, reclamo | Contacto existente con lead en `ganado` (`cerrado_en` no nulo). Webhook: lead nuevo en `nuevo` ligado al mismo contacto; conversación nueva. T1: `contacto_etiquetas` `postventa`; `clasificacion = no_es_lead` y `leads.cerrado_en` (H5); `notas` (`anotar`); saliente; `notas` resumen; `derivaciones` (`postventa`); `esperando_humano` (4); `notificaciones`. Si después, con la conversación abierta, pide otra máquina: el mismo lead se reabre con evento `reapertura` y nueva clasificación (H12) |
| **E9** Vuelve tras días, falta un dato | Lead abierto en `calificado`. Webhook: conversación nueva con el **mismo** `lead_id` (no se crea lead); `uso_mensual + 1`. T1: saliente; `notas` resumen; `derivaciones` (`dato_faltante`); `esperando_humano` (4). Agente: `humano`, asignado, `resolucion = tomada` (9); saliente con `emisor_tipo = agente`; devuelve (13): `estado = bot`, `asignacion` a NULL. T2: `listo_para_comprar`; `caliente`; saliente; `notas` resumen; segunda `derivaciones` (`compra`); `esperando_humano` (4) |
| **E10** Tope del plan y ventana de 24 h | `uso_mensual.alcanzado_100_en` no nulo. Webhook inicial con conversación en `esperando_humano` (2); `derivaciones` (`tope_plan`, `origen = sistema`, `fuera_de_horario = true`); saliente con `emisor_tipo = sistema` y el texto de `mensaje_fuera_horario`; `notificaciones`. Sin `turnos`. Lunes: agente toma (9); `ultimo_entrante_en` tiene 26 h, así que la bandeja solo ofrece `plantillas`; saliente con `tipo_contenido = plantilla` y `plantilla_id`. `clasificacion` NULL |

Ningún dato de los diez casos queda sin columna. Los huecos que aparecieron son de comportamiento,
no de almacenamiento, y están en la sección 13.

## 13. Preguntas abiertas para Santino

H1 a H15 quedaron resueltas (ver el comienzo del documento). Queda una, que no cambia tablas:

1. **H16 · Umbral de la derivación olvidada.** El modelo alerta al administrador cuando una
   derivación lleva 24 h sin tomar y repite cada 24 h (`ajustes_cliente.derivacion_olvidada_h`,
   configurable). ¿Está bien ese valor por defecto?

Pendiente fuera de este documento: la consulta legal con la lista de la sección 9, que fija
`retencion_dias` y si hacen falta plazos distintos por tipo de dato.

## 14. Supuestos tomados

Los marcados "Decidido" los confirmó Santino el 2026-12-01.

| # | Supuesto | Motivo |
|---|---|---|
| S-14.1 | PostgreSQL; lo propio va marcado [PG] | Hipótesis del pedido; se confirma en Fase 4 |
| S-14.2 | IDs `uuid` v7 generados por la app | No revelan volumen, ordenan por tiempo y no dependen de la base |
| S-14.3 | Enumerados como `text` + `CHECK` | Ampliar valores no migra datos (sección 11) |
| S-14.4 | En la v1 nada se borra; los datos personales se anonimizan | Las métricas y el costo no se pierden |
| S-14.5 | Los efectos de un turno se aplican al terminarlo y se descartan con él | Decidido (H2) |
| S-14.6 | Un turno suma todas las llamadas a la IA del lote | El alcance pide registro por turno |
| S-14.7 | `clasificacion` NULL hasta que el bot clasifique | Decidido (H9) |
| S-14.8 | Tokens de caché separados en escritura y lectura | Tienen precio distinto; sin separarlos el costo sale mal |
| S-14.9 | Motivos `tope_plan` y `falla_bot` | Decidido (H4) |
| S-14.10 | `etapa_alcanzada` no incluye `perdido` y las fechas por etapa guardan la primera entrada | E3 muestra `perdido` con alcanzada `consulta`; el historial completo está en `eventos` |
| S-14.11 | El bot atiende exactamente `tope` conversaciones; la siguiente dispara el 100 % | Decidido (H7) |
| S-14.12 | Mes del plan = mes calendario en la zona del cliente | Decidido (H8) |
| S-14.13 | `web_prueba` no cuenta para el plan | Es una herramienta interna |
| S-14.14 | La v1 guarda solo el ID del medio en Meta, sin descargar archivos | La v1 no interpreta medios y los procesos no guardan archivos en disco |
| S-14.15 | Ajustes, horarios, campos y etiquetas no se versionan; prompt, conocimiento, modelo y pedir nombre sí | Decidido (H11) |
| S-14.16 | Email de usuario único global | Decidido (H10) |
| S-14.17 | La alerta al operador por falla de `derivar` va por la observabilidad (logs y alertas), no por tabla | El operador no es usuario del cliente; ya está la fila en `derivaciones` |
| S-14.18 | El texto de las notificaciones se arma al enviar | No copiar datos personales en otra tabla |
| S-14.19 | La anonimización la piden el administrador del cliente o el operador | Osphere trata datos por cuenta del cliente |
| S-14.20 | Las franjas de horario no cruzan la medianoche | Simplifica el cálculo; un horario nocturno se carga como dos franjas |
| S-14.21 | La evaluación vive en la base, anonimizada, no en el repositorio | Son conversaciones reales con datos personales |
| S-14.22 | Sin particionado en la v1 | El volumen estimado lo permite (sección 8) |
| S-14.23 | El webhook crea contacto, lead y conversación en la misma transacción que el mensaje | El mensaje y su contexto quedan juntos antes de encolar el lote |
| S-14.24 | Un lead `no_es_lead` se cierra sin cambiar de etapa y se reabre si el bot cambia la clasificación en la misma conversación | Decidido (H5, H12) |
| S-14.25 | Reabrir desde `perdido` vuelve a la etapa previa; el motivo se vacía en el lead y queda en el evento `reapertura`; el bot puede avanzar en el mismo lote | Decidido (H13) |
| S-14.26 | Sobre un lead `ganado`, el bot no puede `registrar_dato` ni `mover_etapa` | H3 lo trata como postventa; sin esto el bot cambiaría la clasificación de una venta cerrada |
| S-14.27 | El cierre a los 30 días excluye leads con conversación en `esperando_humano` o `humano`, y cuenta desde que la conversación vuelve al bot o se cierra | Decidido (H14) |
| S-14.28 | La actividad del lead es cualquier mensaje, entrante o saliente, de sus conversaciones, más la salida de `esperando_humano` o `humano` | Implementa H14 con una sola columna |
| S-14.29 | La retención aplica la anonimización completa al contacto, con un solo plazo, contado desde el cierre de su última conversación | H15 pide cubrir todos los datos personales; un plazo por tipo de dato se agrega si la consulta legal lo exige |
| S-14.30 | Alerta por derivación olvidada a las 24 h, repetida cada 24 h, solo en `esperando_humano` | `humano` ya se cierra a las 72 h por inactividad (transición 15); valor a confirmar (H16) |

## Cambios propuestos a otros documentos

Aplicados el 2026-12-01 por decisión de Santino:

- Aviso al agente por panel y email (`fase-1-alcance.md` fila Derivación; `fase-2-flujo-bot.md`
  secciones 5 y 9, P3 y S11).
- Clasificación sin frío automático (`fase-2-flujo-bot.md`: S9 y el final de E5).
- Tabla `sesiones` y hash argon2id (pedido de la Fase 4, C1; aprobado por Santino el 2026-12-01).

Propuestos, sin aplicar:

1. `fase-1-alcance.md`, fila Bot: sumar "registrar datos" (la sexta herramienta aprobada en Fase 2).
2. `fase-1-alcance.md`, fila Derivación: "avisa al agente asignado" → "avisa a los agentes de guardia".
3. `fase-1-alcance.md`, hito 4–6 y `fase-2-flujo-bot.md`, piloto con bandeja mínima: sumar una plantilla
   fija para responder fuera de 24 h; cerrar P10.
4. `fase-2-flujo-bot.md`, sección 11: cerrar P4 (stock: deriva con `dato_faltante`), P5 (`uso` y
   `localidad` obligatorios) y P9 (tiempos); marcar S13 como confirmado.
5. `fase-2-flujo-bot.md`, sección 5: agregar los motivos de sistema `tope_plan` y `falla_bot` (H4) y
   la alerta al administrador por derivación olvidada (H14).
6. `fase-2-flujo-bot.md`, sección 2 y E1: el nombre sale del perfil de WhatsApp; el bot pregunta solo
   si `pedir_nombre_al_derivar`, un lote antes de derivar (H1). Sacar "¿Cómo es tu nombre?" de E1.
7. `fase-2-flujo-bot.md`, sección 7: las herramientas de un lote descartado no se aplican (H2).
8. `fase-2-flujo-bot.md`, sección 3: reapertura desde `perdido` a la etapa previa, con el motivo en el
   evento, y reapertura de `no_es_lead` en la misma conversación (H3, H12, H13); `ganado` se trata
   como postventa; cierre como `perdido` con `sin_respuesta` a los 30 días sin actividad, contados
   desde que la conversación vuelve al bot o se cierra, y cierre inmediato de `no_es_lead` (H5,
   H14). Sumar el cierre del lead y la alerta de derivación olvidada a la tabla de tiempos de la
   sección 9. En E8, aclarar que si después pide otra máquina sigue en el mismo lead.
9. `fase-2-flujo-bot.md`, sección 9, y `fase-1-alcance.md`, requisitos no funcionales: plazo de retención
   configurable por cliente (H6) y, en el punto de la Ley 25.326, la lista de datos que tiene que
   cubrir la consulta legal (H15).
10. `fase-1-alcance.md`, "Fuera de la v1": anotar ERP, Drive y Excel como integraciones candidatas, con
    el camino de la sección 11.
