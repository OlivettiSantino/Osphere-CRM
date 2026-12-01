# Análisis de la plataforma LeaderAI (app.leaderai.pro)

Fecha: 2026-12-01. Análisis de solo lectura.
Anexo: [catálogo de la API](anexo-api-leaderai.md) (847 operaciones).

## Índice

1. [Resumen](#1-resumen)
2. [Para revisar en la cuenta](#2-para-revisar-en-la-cuenta)
3. [Método, certeza y límites](#3-método-certeza-y-límites)
4. [Arquitectura e infraestructura](#4-arquitectura-e-infraestructura)
5. [Multi-cliente, permisos y seguridad](#5-multi-cliente-permisos-y-seguridad)
6. [API y tiempo real](#6-api-y-tiempo-real)
7. [Canales y conexión con Meta](#7-canales-y-conexión-con-meta)
8. [Cómo funciona el bot](#8-cómo-funciona-el-bot)
9. [Proveedores y modelos de IA](#9-proveedores-y-modelos-de-ia)
10. [Modelo de objetos y módulos de negocio](#10-modelo-de-objetos-y-módulos-de-negocio)
11. [Campañas, publicidad y atribución](#11-campañas-publicidad-y-atribución)
12. [Integraciones y desarrolladores](#12-integraciones-y-desarrolladores)
13. [Planes, facturación y límites](#13-planes-facturación-y-límites)
14. [Lo que no se pudo determinar](#14-lo-que-no-se-pudo-determinar)
15. [Preguntas para la agencia](#15-preguntas-para-la-agencia)
16. [Propiedad intelectual](#16-propiedad-intelectual)

## 1. Resumen

| Pregunta | Respuesta | Certeza |
|---|---|---|
| ¿Monolito o microservicios? | Monolito modular multi-cliente: un motor Node con módulos `idx-*`, base de datos, colas en Redis y procesos satélite bajo PM2 y nginx | Alta, inferida |
| ¿Cómo es la API? | REST en `/api/v1`, WebSocket en `/ws`, eventos SSE | Observada |
| ¿Cómo se conecta con Meta? | WhatsApp Cloud API oficial en coexistencia, alta por Embedded Signup. También Instagram y Messenger | Observada y código |
| ¿Cómo funciona el bot? | Un grafo: los canales entregan mensajes a un nodo "Motor IA" que actúa llamando herramientas | Código |
| ¿Usa Claude? | La plataforma lo admite por API key o token de Claude Code, junto con otros proveedores | Capacidad en código |
| ¿Qué modelo usa **este** bot? | **Sin determinar** | — |
| ¿Qué base de datos usa? | **Sin determinar** | — |

## 2. Para revisar en la cuenta

| # | Tema | Detalle | Qué hacer |
|---|---|---|---|
| 1 | Coexistencia | La sincronización figura como `timed_out` | Confirmar que se hayan importado historial y contactos |
| 2 | Vencimiento de token | Un canal Meta, aparentemente WhatsApp, vence el **2027-01-24** | Agendar la reautorización |
| 3 | Suscripción | Figura en período de prueba (`trialing`). Según la interfaz, al vencer la prueba el agente se pausa | Confirmar la fecha de fin |
| 4 | Credenciales de IA | La plataforma permite tokens OAuth de Claude Code y sesiones de ChatGPT | Preguntar cuál procesa los datos. Usar suscripciones personales para terceros probablemente incumple las condiciones del proveedor |
| 5 | Webhooks | El canal webhook y el disparador webhook nacen **sin autenticación** en el frontend | Si se usan, verificar que tengan secreto o firma |
| 6 | Apps conectadas | Existe "Conectar Claude", que da a una app acceso de lectura o escritura a negocios, conversaciones, contactos y cifras | Preguntar a la agencia quién tiene apps conectadas |
| 7 | Modo "Observa sin responder" | `silent_ai` no responde, pero **sí ejecuta acciones internas y avisos** | No usarlo como prueba inocua |
| 8 | "Enseñar al agente" | Las instrucciones cambian el agente en producción (tiene deshacer) | Usarlo solo a propósito |
| 9 | Servidor compartido | La interfaz de superadmin indica que varios productos y el entorno de pruebas corren en la misma máquina | Preguntar por disponibilidad y copias de seguridad |

## 3. Método, certeza y límites

| Marca | Significado |
|---|---|
| **[V]** | Observado en vivo con la sesión |
| **[C]** | Escrito en el JavaScript, incluidos los textos de la interfaz |
| **[I]** | Deducido a partir de lo anterior |

Cada marca cubre el párrafo, la tabla o la lista que encabeza.

- **Estático:** 1098 archivos JavaScript públicos (11 MB). REA 7.0.0 los inventarió en modo
  estructural, sin errores de parseo. El detalle salió de búsquedas y de un extractor propio
  basado en un analizador sintáctico.
- **Vivo:** navegación con Playwright sobre una sesión `client_admin`, con las escrituras
  bloqueadas. Se frenó un pedido propio de la app (`POST /brand/product-usage/views`,
  telemetría). El inicio de sesión se hizo en un navegador normal, sin bloqueo. Se guardó la
  estructura de las respuestas y valores técnicos, no datos de clientes.
- **Revisión:** los capítulos 7, 8 y 10 a 13 se redactaron a partir de tres lecturas del código
  hechas por agentes. Se contrastaron sus afirmaciones principales; el resto no se verificó una
  por una.
- **Límites:** [C] describe lo que la interfaz declara, no lo que hace el servidor. Que algo
  exista en el código no significa que esté activo en la cuenta ni permitido para su rol.
- **No se hizo:** enviar mensajes, ejecutar automatizaciones, consultar pantallas de marca o
  superadmin, ni probar fallas de seguridad.

## 4. Arquitectura e infraestructura

**[I, confianza alta]** Monolito modular con trabajos en segundo plano.

```
Navegador (React + Vite, TanStack Query) · App nativa (Capacitor)
   │  HTTPS /api/v1 · WebSocket /ws · SSE
Cloudflare → nginx (dominios propios y certificados)
   │
Motor Node ── módulos idx-* ──┬─ Base de datos (motor desconocido)
   │                          └─ Redis: colas y workers
   ├─ PM2: panel, tiendas, reservas, chat público, ayuda y legales
   └─ Puente de Meta · sesiones de WhatsApp por QR
```

### Evidencia

- **[V]** Un solo origen, módulos en `/api/v1/m/<módulo>`, un único WebSocket y Cloudflare
  delante. Registro de módulos con `version`, `type`, `parentModule` y `dependencies`.
- **[C]** El panel de operación muestra uptime y memoria del motor, latencia de base de datos y
  Redis, versión de Node, procesos de PM2, gestión de nginx y despliegue (commit, rama, fecha,
  nivel de pruebas y aviso si el código en disco difiere del que corre).
- **[C]** Hay indicadores para activar el trabajo en segundo plano, el puente de Meta, la API
  interna y el correo. Un entorno puede quedar inactivo, sin colas ni sincronizaciones.
- **[C]** Un texto del panel dice que "LeaderAI, Lia, Umi + Enigma and staging run on this
  machine".
- **[I]** Un servidor compartido entre varios productos y el entorno de pruebas; despliegue
  desde un checkout de git con PM2, no con imágenes inmutables; logs en archivos diarios.
- **[V]** Límite informado de 1200 pedidos por ventana. Las cabeceras de seguridad son
  compatibles con Helmet, lo que no identifica el framework.

### Operación de plataforma **[C]**

| Vista | Contenido |
|---|---|
| Pulso | Alertas de canales, tokens, credenciales, colas, procesos, dominios, ataques de ingreso, gasto y altas trabadas |
| Colas | Esperando, activas, diferidas, fallidas, workers y pausa |
| Fallos | Agrupados por firma; reintentando, recuperado, perdido o cancelado |
| Logs | Aplicación o errores, por día, nivel, `requestId` y texto |
| Servidor | CPU, memoria, disco y consumo por entorno |
| Dominios | DNS, borde, origen, HTTP y certificado (aviso a menos de 14 días) |
| Seguridad | Fallos de ingreso, IP vetadas y eventos de extracción: ruta señuelo, límites, lectura masiva y sondeo |

### Colas **[C]**

| Área | Colas |
|---|---|
| Mensajería | `outbound-channel-deliveries`, `campaign-dispatch`, `conversation-openings`, `smart-followups`, `external-inbox-deliveries`, `whatsapp-coexistence`, `notifications`, `emails` |
| IA y automatizaciones | `workflow-enrollments`, `workflow-run-retries`, `agent-heartbeats`, `agent-schedules`, `supervisor-runs`, `ai-dashboard-runs` |
| Integraciones | `ghl-token-refresh`, `google-token-refresh`, `highlevel-import`, `highlevel-sync`, `kommo-chat`, `kommo-sync`, `pilot-sync`, `shopify-reconciliation` |
| Mantenimiento | `platform-watch`, `retry-events-cleanup`, `tts-cleanup`, `contact-avatar-refresh`, `developer-review` |

### Módulos **[V]**

AI Conversational (core), CRM, Channel Management, Meta Channels, WhatsApp Web JS, Telegram,
Webhook, External Inbox, GHL Inbox, Notifications, Ecommerce, Booking, Lovable Booking,
integraciones (GoHighLevel, Kommo, Pilot, Shopify, Tiendanube) y Google (Workspace, Calendar,
Docs, Drive, Gmail, Sheets).

**[C]** Los módulos se ofrecen por marca y se activan por cliente. Antes de apagar uno se
muestra el impacto, y no se puede apagar uno usado por una automatización activa.

## 5. Multi-cliente, permisos y seguridad

### Jerarquía **[C]**

| Nivel | Datos y operaciones |
|---|---|
| Plataforma (`dash.leaderai.pro`) | Marcas, clientes, usuarios, módulos, dominios, operación, seguridad, auditoría |
| Marca | Tipo `agency`, `standalone` o `subbrand`; secciones activables; app de Meta, OAuth, logos y dominios propios |
| Submarca | `parentBrandId`, administrador y subconjunto de módulos y dominios |
| Cliente | Suspender (cierra sesiones y conserva datos), reactivar, borrar; límites de canales |
| Sucursal | Estado, equipo, ubicación, horario, tienda, reservas y canales |

Las plantillas de cuenta copian automatizaciones, pipelines, etiquetas y avisos, nunca
credenciales ni canales. Las automatizaciones llegan pausadas.

- **[V]** El cliente viaja en `/client/:id`, en el parámetro `clientId` y en `x-client-id`.

### Roles y permisos **[C]**

- Roles: `superadmin`, `brand_admin`, `client_admin`, `client_staff` (y `end_user`).
- Acceso personalizado: alcance (`brand` o `client`), rol propio, lista de permisos y canales.
- Preajustes: soporte, ventas y solo lectura. Los permisos se filtran por módulo activo.

| Grupo | Permisos |
|---|---|
| Agencia `brand.*` | overview, statistics, clients, automations, users, ai_usage, settings, operator, finance, support |
| CRM `client.*` | inbox, channels, leads, pipeline, campaigns |
| Tienda | products, orders, shipping, payments, newsletter, reviews |
| Agenda | booking, academia, branches |
| Operación | integrations, automations, automation_logs, developer |

### Accesos delegados **[C]**

- El superadmin puede entrar como marca con un código de intercambio.
- La agencia puede ver como el negocio (cabecera `x-idx-audience: client`).
- Existe una sesión de agente de solo lectura (`/auth/agent-login`).
- Un socio externo (Simplifies) entra por código o por modo embebido.

### Autenticación y auditoría **[C]**

- Cookies con `POST /auth/refresh` ante un 401. Token `Bearer` en modo embebido.
- Ingreso con contraseña, código por correo, Google, Apple y passkeys.
- Segundo factor: passkeys, TOTP y códigos de recuperación, con fecha límite opcional.
- Gestión de sesiones y verificación reforzada para acciones sensibles.
- Auditoría por categorías, con actor (persona, IA o sistema), IP, dispositivo, flujo en vivo y
  exportación.

## 6. API y tiempo real

### Convenciones

| Aspecto | Detalle |
|---|---|
| Base | `/api/v1` **[V]** |
| Respuesta | `{ success, data }`; listas con `meta` o cursores **[V/C]** |
| Error | `{ success: false, error: { code, message, details, issues } }` y `retryAfter` **[C]** |
| Cabeceras | `x-client-id`, `x-idx-audience`, `Authorization` en modo embebido **[C]** |
| Cookies | Todos los pedidos van con `credentials: include` **[C]** |

### Tamaño de la superficie **[C]**

847 operaciones en 41 grupos. Los mayores: `/brand` (192), `/m/idx-crm` (121), `/admin` (76),
`/agents` (38) y `/auth` (36). El detalle está en el [anexo](anexo-api-leaderai.md).

| Grupo | Para qué sirve **[I]** |
|---|---|
| `/auth` | Sesión, segundo factor y dispositivos |
| `/tenant` | Marca, dominio y planes |
| `/brand`, `/client` | Clientes, paneles, ajustes, onboarding y chat de prueba |
| `/m/idx-*` | Módulos de negocio, canales e integraciones |
| `/workflows`, `/workflow-runs` | Automatizaciones y sus ejecuciones |
| `/agents` | Agentes en modo autónomo: archivos, memoria, sesiones y presupuesto |
| `/assistant`, `/operator` | Asistente del panel y apps conectadas |
| `/partners` | Integración con el socio Simplifies |
| `/admin` | Superadmin |

### Tiempo real

- **[V]** WebSocket `/ws`. Cliente: `subscribe` y `ping`. Servidor: `auth_ok`, `subscribed`,
  `pong`, `inbox.message_inbound`, `inbox.message_status`, `inbox.read_state`,
  `inbox.thread_updated`, `inbox.thread_preview_updated`, `inbox.counts_changed` e
  `inbox.contact_ai_state_changed`.
- **[C]** El cliente también puede autenticar con `auth` y token. Otros eventos:
  `channel.changed`, `channel_setup.changed`, `channel.connection_event`, `campaign.progress`.
- **[C/V]** SSE para chat de prueba, progreso de sincronizaciones, instrucciones al agente,
  asistente y auditoría.

## 7. Canales y conexión con Meta

### Tipos de canal **[C]**

`whatsapp-cloud`, `whatsapp-webjs`, `whatsapp-webjs-control`, `whatsapp-baileys`, `instagram`,
`messenger`, `telegram`, `telnyx-telephony`, `webchat`, `store-chat`, `webhook`, `salesbot`,
`kommo-inbox`, `ghl-inbox`.

**[V]** En la cuenta se vieron WhatsApp Cloud, Instagram, Messenger y chat web.

- **[C]** Modos de IA: `active_ai`, `active_no_ai`, `silent_ai`, `paused`.
- **[C]** Salud: `pairing`, `syncing`, `reconnecting`, `logged_out`, `disconnected`, `error`,
  `reauthorization_required`, `token_expiring`, `quality_low`, `history_import`, `unbound`,
  entre otros.
- **[C]** Opciones: pausar el agente si el equipo responde desde su app, y asignar la
  conversación a quien responde.

### Alta de WhatsApp (Embedded Signup) **[C]**

1. El frontend pide `appId`, `configurationId` y versión de Graph API.
2. Carga el SDK de Facebook y llama a `FB.login` con `config_id` y `response_type: "code"`.
3. Meta devuelve el `code` y, por `postMessage` (`WA_EMBEDDED_SIGNUP`), `waba_id`,
   `phone_number_id` y `business_id`. El cierre puede ser `FINISH`, `FINISH_ONLY_WABA` o
   `FINISH_WHATSAPP_BUSINESS_APP_ONBOARDING`.
4. El frontend envía esos datos a `…/whatsapp-embedded-signup/complete`.
5. **[I]** El servidor canjea el `code` por el token y suscribe los webhooks.

- Modos `coexistence` o `standard`; si falla la ventana emergente, hay redirección OAuth.
- Alta manual alternativa: token de usuario del sistema, WABA ID y Phone Number ID.
- Cada marca configura su app de Meta: App ID, secretos, verify token, URL de callback e IDs de
  configuración separados para WhatsApp, mensajería y anuncios.

### Datos y reglas del canal

- **[V]** `wabaId`, `businessId`, `phoneNumberId`, nombre verificado, calidad, estado,
  vencimiento del token y ventana de atención de 24 h.
- **[V]** `coexistenceSync`: estado, fecha límite, modo de IA posterior, consentimiento del
  historial y pedidos de historial y contactos.
- **[V]** Campos suscritos (unión de canales Meta): `messages`, `message_reactions`,
  `messaging_postbacks`, `message_reads`, `message_template_status_update`,
  `smb_message_echoes`, `smb_app_state_sync`, `history`.
- **[V]** Los tokens y el secreto de webhook llegan **enmascarados** al navegador.
- **[C]** Fuera de las 24 h se responde con plantilla.

### Plantillas **[C]**

- Estados: `approved`, `pending`, `rejected`, `paused`, `disabled`, `unknown`.
- Categorías Utility y Marketing; encabezado de texto, multimedia, ubicación o producto;
  cuerpo de hasta 1024 caracteres; botones de respuesta, URL o teléfono.
- No editables desde el panel: autenticación, variables con nombre, carrusel, Flows y catálogo.

### Instagram y Messenger **[C]**

- Instagram por `instagram_login` o `facebook_login`; responde a todo, directos o historias.
- Messenger por OAuth o Page ID con token.
- "Meta Social": disparador por comentarios y herramientas para listar, ocultar, borrar y
  responder en privado, con modo propuesta y aprobación.

### Otros canales **[C]**

| Canal | Detalle |
|---|---|
| WhatsApp por QR (no oficial) | Web JS "Lite", Web JS "Control" (el agente lee y envía chats) y Baileys. QR o código, reintentos, sin grupos. Nodo de proxy (NodeMaven o Decodo) |
| Telegram | Token de bot, webhook y lista de chats permitidos (vacía = abierto) |
| Chat web | Página alojada `/chat-{slug}` y chat de tienda configurable |
| Telefonía (Telnyx) | SMS, llamadas, llamadas de WhatsApp por SIP y voz en tiempo real de OpenAI |

## 8. Cómo funciona el bot

### Idea central **[I, confianza alta]**

```
Canal ─ mensaje ─▶ agrupación ─▶ nodo Motor IA ◀── fuentes (CRM, tienda, agenda, archivos)
                                   │  modelo ⇄ herramientas
                                   ▼
                              reply_text ─▶ cola de salida ─▶ canal
```

Los canales entregan mensajes al Motor IA; las fuentes conectadas le habilitan herramientas; el
modelo actúa llamando herramientas, incluida la de responder. Cada turno queda como una
ejecución.

### Formato de la automatización **[C]**

- `definition = { nodes[{id, type, position, data{label, identifier?, config{variant,…}}}],
  edges[{source, target, sourceHandle?, targetHandle?}], viewport?, settings? }`.
- `settings`: `multiCrm`, `communicationMode`, `kind`. Sin Motor IA y con `kind="automation"`
  es una automatización de negocio.
- Puertos tipados: canal → IA (`message`), fuente → IA (`data`), IA → voz, visión, documentos,
  avisos y herramientas (`ai-response`).
- Para activar se exige Motor IA, canal o señal, canales activos y grafo sin ciclos.
- Tiene versiones y acciones de activar, pausar, probar, ejecutar y copiar.

| Modo | Efecto declarado |
|---|---|
| `active_ai` | Responde |
| `active_no_ai` | El flujo opera, la IA no procesa mensajes entrantes |
| `silent_ai` | Procesa y ejecuta acciones internas, sin entregar respuestas |
| `paused` | Ignora las entradas |

### Disparadores **[C]**

- Mensaje en un canal.
- Manual y programado (cron con zona, prompt y sesión; intervalo de 5 a 1440 min).
- Webhook entrante.
- Comentario de Meta, orgánico o de anuncio.
- 27 eventos de CRM: `contact.{created, tag_added, tag_removed, assigned, ad_referral,
  ai_paused, ai_resumed, inactivity}`, `message.{inbound, outbound_human}`,
  `conversation.{opened, handoff, closed, assigned, note_added, no_reply}`,
  `deal.{stage_changed, won, lost}`, `booking.{created, cancelled, completed, upcoming}`,
  `appointment.booked`, `order.created`, `notification.{sent, failed}`.
- En las ejecuciones aparecen además `heartbeat`, `wake`, `followup` y `test`.

### Nodos **[C]**

| Familia | Nodos y configuración |
|---|---|
| Canales | Uno por tipo de canal. En Cloud: WABA, número, identificador de contexto y agrupación |
| IA | `ai-engine`, `ai-classify` (categorías con una salida cada una), `custom-tool` (nombre, descripción, parámetros) |
| Medios | `vision` y `document` (por defecto `gpt-5.5`, hasta 3 adjuntos), `transcription` (`gpt-4o-transcribe`, español), `voice` (ElevenLabs u OpenAI), `ai-realtime-voice` |
| Capacidades | `notifications`, `skill-smart-followup`, `skill-meta-ads`, `skill-meta-social`, control de WhatsApp, telefonía |
| Fuentes | Tienda, reservas, administración, almacenamiento interno (25 MB), web (hasta 20 URLs), GoHighLevel, Google, Simplifies, Academia, Enigma |
| Lógica | `conditional`, `filter`, `switch`, `delay`, `wait`, `merge`, `transformer`, `set-fields`, `goto`, `note` |
| Salidas | Correo, webhook, `http-request`, GoHighLevel, Google, bandeja externa, Meta Ads, publicación social |
| Automatización | `audience-query` (hasta 250), `automation-action` (mensajes, etiquetas, oportunidades, tareas, eventos de Meta, pausar IA), `notify-send` |

Cada paso admite hasta 5 reintentos y `onError`: detener, continuar o salida de error. `wait`
espera hasta 10 min en flujos conversacionales y hasta 365 días en automatizaciones.

### Nodo Motor IA **[C]**

| Campo | Valor por defecto de un nodo nuevo |
|---|---|
| `provider` / `model` | `openai` / `gpt-5.5` |
| `temperature` | 0.3 |
| `reasoning` | `medium` |
| `systemPrompt` | vacío |
| `aiPaused` | falso |

Además admite un asistente guardado (`assistantId`), configuración y credencial de la marca o
propias, ajustes por proveedor, `disableInternalPrompt` y latido. **Estos valores por defecto no
prueban qué usa el bot de la cuenta.**

| Familia | Temperatura | Razonamiento por defecto |
|---|---|---|
| GPT-5.x | 0.7 (0 a 2); sin ajuste en 5.6 y Codex | Según modelo, de `none` a `ultra`; al razonar se desactiva la temperatura |
| Claude Opus 5.5 | No se configura | Siempre activo, `medium` |
| Claude Fable 5, Opus 5, Sonnet 5 | No se configura | `high` |
| Claude Haiku 4.5 | No se configura | `none` |
| DeepSeek V4 | 0.7 | Pro `high`, Flash `none` |
| Gemini 3.x | 0.7 | `none` |

### Composición del prompt

- **[C]** Un prompt interno del sistema más el prompt propio. `disableInternalPrompt` envía solo
  el propio; no se halló un control visible para cambiarlo.
- **[C]** El canal puede agregar un identificador (por ejemplo, la sucursal).
- **[C]** En modo agente se puede ver el último prompt armado por secciones, con tamaño,
  inclusión y truncado. Los archivos de identidad se declaran incluidos en cada turno.
- **[C]** "Optimización de contexto": envía solo las herramientas respaldadas por recursos
  configurados y reutiliza contexto compatible.
- **[V]** El onboarding de la cuenta registra la automatización, el nodo de IA, el origen del
  prompt y su hash. **[I]** El prompt inicial lo habría generado el onboarding.

### Herramientas que puede llamar la IA **[C]**

| Origen | Herramientas |
|---|---|
| Base | `reply_text`, `send_image`, `send_attachment`, `reply_voice`, `update_contact_info`, `set_contact_paused`, búsqueda web |
| CRM (`crm_*`) | Buscar contactos y pedidos, pipelines, etiquetas, actualizar contacto, pausar IA, asignar, oportunidades, notas, actividades, tareas, calendario de GoHighLevel |
| Tienda | `search_products`, `check_stock`, `get_product_details`, `send_product_image`, `list_categories`, `get_order_status`, `create_order` |
| Reservas (`booking_*`) | Sucursales, horarios, servicios, profesionales, turnos libres, crear, consultar, reprogramar, cancelar y comprobante de seña |
| Archivos (`internal_storage_*`) | Listar, buscar, leer, escribir, subir, describir imágenes, comprimir y enviar |
| Google | Sheets, Forms, Drive, Docs y Calendar; escritura solo si se habilita; envío de Gmail |
| Meta | Análisis y escritura de anuncios, comentarios y recursos |
| Avisos y seguimiento | `notify_*`, `smart_followup_{schedule, cancel, get}`, plantillas de WhatsApp |
| Administración | Agenda, caja y reportes; Simplifies, Academia y Enigma |
| Conocimiento | `business_knowledge_query` |
| Modo agente | `agent_fs.*`, `agent_memory.*`, `agent_schedule.*`, `agent_artifact.*`, `agent_state.*`, `message_send` |

Cada nodo admite lista blanca y negra de herramientas. En CRM vienen activas: mover etapa,
etiquetas, asignar, nota y actualizar contacto; el resto viene apagado.

### Conocimiento del negocio

- **[C]** No hay un nodo de base de conocimiento ni referencias a una base vectorial. La
  información entra por el prompt, archivos internos, Google, web, catálogo y agenda.
- **[C]** Existen `business_knowledge_query` y un consumo `embedding` rotulado "Búsqueda en
  archivos". **[I]** Hay búsqueda semántica en el servidor.
- **[C]** Para onboarding y enseñanza se aceptan texto, PDF, Word, Excel, ZIP, imágenes, audio
  y video de hasta 20 MB.

### Memoria y contexto

- **[C]** "Olvidar" envía `reset_ai_context`: los mensajes siguen en el buzón, pero la IA
  descarta la conversación y lo aprendido de la persona.
- **[C]** El modo agente usa sesiones con resumen, memoria de sesión y persistente, memoria
  diaria con búsqueda y contador de compactaciones.
- **[I]** El servidor resume el historial. No se conoce la ventana ni cuántos mensajes envía.
- **[C]** Se marcan como anomalía llamadas de 200.000 tokens o más, o de costo diez veces la
  mediana.

### Ritmo y límites **[C]**

- Agrupación de entrantes: 20 s por defecto, configurable de 1 a 120 s en canales Meta.
- Respuestas en varias partes y pausa entre partes en webhook y GoHighLevel.
- Límites por marca: mensajes en 1, 12 y 24 h y gasto de IA en 24 h.
- Protección de conversaciones nuevas: una apertura de la IA cada cierto intervalo.

### Derivación a humano

| Nivel | Mecanismo **[C]** |
|---|---|
| La IA | Pausarse, avisar al administrador o asignar la conversación |
| Contacto | `PATCH …/contacts/{id}/ai-state` |
| Equipo | Pausa opcional cuando alguien responde desde su app |
| Línea, flujo o nodo | Modo de atención |
| Cuenta | Pausa manual o por facturación **[V]** |

Los avisos salen por plantilla, texto directo o "control administrativo", donde el asesor
instruye al agente. El reparto puede indicarlo la IA o ser rotativo. No se halló un vencimiento
automático de la pausa.

### Proactividad **[C]**

- **Seguimiento inteligente:** un pendiente por conversación; al vencer, la IA responde. Con
  ventanas horarias (por defecto 8 a 22), etiquetas de corte y máximo consecutivo.
- **Supervisor:** proceso de la marca que revisa conversaciones y deja notas y seguimientos.
- **Modo agente:** latidos de 5 a 240 min, tareas programadas, archivos `SOUL`, `AGENTS`,
  `TOOLS`, `IDENTITY`, `USER`, `MEMORY`, `DREAMS` y `HEARTBEAT`, consolidación diaria de
  memoria, permisos (`cautious`, `permissive`, `yolo`) y presupuesto diario en USD.
- **Otros:** listas inteligentes e informe semanal.

### Probar, enseñar y deshacer **[C]**

- Prueba del editor: `POST /workflows/{id}/test`, con pasos, respuestas y tokens.
- Chat de prueba sobre el canal web, con segmentos y eventos de escritura. No se sabe si sus
  herramientas tienen efectos reales.
- Mensajes `dry_run` o silenciosos aparecen como no enviados.
- Enseñar: instrucción o archivo → nueva revisión con pregunta de prueba, deshacer y restaurar.
- Mejoras sugeridas con evidencia, para aplicar, probar o descartar.
- Asistente en la bandeja: redacta, cambia el tono, resume y propone etapa y etiquetas; una
  persona confirma.

### Onboarding que genera el bot

- **[C]** Una IA entrevista (preguntas por chat, formulario o voz) y genera el agente. La marca
  configura instrucciones de entrevista y de generación, modelo, respaldos y banco de preguntas.
- **[V]** Guarda ficha del negocio, preguntas condicionales, transcripción, resumen generado y
  los identificadores de la automatización y del nodo de IA.

### Ejecuciones y fallos

- **[C]** Eventos: `trigger`, `model_call` (proveedor, modelo, razonamiento, tokens, caché,
  costo, latencia), `tool_call` (argumentos y resultado), `delivery`, `note`, `step`,
  `followup`.
- **[I]** Bucle modelo → herramienta → modelo; si responde sin `reply_text`, el servidor puede
  pedir una corrección.
- **[C]** Causas de falla: credenciales limitadas o ausentes, sin saldo, proveedor saturado,
  timeout, turno excedido o cola de IA saturada.

El registro de ejecuciones es la fuente más directa para saber el modelo real, pero el rol de la
cuenta analizada no lo muestra.

### Asistente del panel **[C]**

Es distinto del bot que atiende clientes. Opera la interfaz (navega, lee y completa pantallas),
clasifica acciones por riesgo, pide aprobación, tiene memoria propia y voz en vivo.

## 9. Proveedores y modelos de IA

| Proveedor **[C]** | Credencial | Ejemplos |
|---|---|---|
| `anthropic` | API key | Claude Fable 5, Opus 5.5, Opus 5, Sonnet 5, Haiku 4.5 y anteriores |
| `claude` | Token OAuth de Claude Code | Modelos Claude |
| `openai` | API key | GPT-5.x |
| `codex` | `auth.json` o cuenta de ChatGPT | GPT-5.6 |
| `gemini` | API key o cuenta de Google | Gemini 3.x |
| `deepseek` | API key | DeepSeek V4 |

- Banco de credenciales por marca, que la interfaz declara cifrado, con proveedor principal,
  respaldos, límites de 5 horas y semanales y rotación entre cuentas.
- El respaldo declara conservar el contexto y las acciones ya hechas.
- Voz: ElevenLabs u OpenAI. Audios e imágenes: OpenAI o Gemini.
- Otros valores por defecto vistos: `anthropic` / `claude-opus-5` en la lista de modelos y
  `openai` / `gpt-5.5` en asistentes y nodos nuevos.

## 10. Modelo de objetos y módulos de negocio

### Objetos centrales **[V/C]**

| Objeto | Campos principales |
|---|---|
| Cliente | Marca, configuración, módulos, suscripción, sucursales |
| Canal | `type`, `config`, `status`, `aiMode`, `assistantId`, `branchId` |
| Contacto | Datos personales, etiquetas, ciclo de vida, atribución, `aiPaused`, `blocked`, campos propios |
| Conversación | Contacto, canal, `inboxState` (`open`, `pending`, `snoozed`, `resolved`), asignado, `handoff`, `serviceWindow` |
| Mensaje | `role`, `content`, `actor`, `status` (`sending` a `read` o `failed`), adjuntos, audio, transcripción, `runId` |
| Oportunidad | Pipeline, etapa, valor, dueño, estado, tareas, notas |
| Automatización | `definition`, versiones, estado, modo |
| Ejecución | Eventos, tokens, costo |
| Asistente | `provider`, `model`, `systemPrompt`, `temperature`, `maxTokens`, `reasoning`, `tools` |

### CRM **[C]**

- Ciclo de vida: `lead`, `qualified`, `customer`, `inactive`; origen manual o venta ganada.
- Atribución: primer origen e historial de toques con canal, anuncio, campaña, URL y confianza.
- Cronología: mensajes, actividades, oportunidades, etiquetas, reservas, pedidos y seguimientos.
- Campos propios de texto, número, monto, fecha, selección, múltiple, sí/no y URL.
- Duplicados por teléfono, correo o nombre, con fusión. Exclusión de campañas reversible.
- Importación CSV o XLSX (hasta 5 MB y 2000 filas). Exportación CSV e informe ZIP.
- Pipelines múltiples de hasta 40 etapas, con probabilidad y días máximos; se bloquean si manda
  un CRM externo.
- Actividades: nota, llamada, reunión, correo, SMS, WhatsApp, tarea y evento.
- Listas inteligentes: cadencias manuales, periódicas o por fecha, con ritmo y ventana.

### Comercio electrónico **[C]**

- Productos con hasta 20 opciones y 200 variantes, stock, categorías en árbol y reseñas.
- Estados: `pending`, `payment_uploaded`, `payment_verified`, `payment_rejected`, `processing`,
  `shipped`, `delivered`, `cancelled`. Cancelar o rechazar libera stock.
- Pagos propios: transferencia con comprobante revisado a mano y contra entrega. No se vio una
  pasarela de tarjeta nativa.
- Envíos por zonas y cobertura geográfica. Proveedores externos: Tiendanube, Shopify, Bsale y
  Simplifies.
- Rentabilidad: costos, reglas y margen por venta.

### Reservas **[C]**

- Sucursales, categorías, servicios, profesionales, horarios, bloqueos y reservas con código.
- Estados: `pending` → `confirmed` → `checked_in` → `in_attention` → `completed`; `cancelled` y
  `no_show` son finales.
- Origen: IA, página pública, manual o GoHighLevel. Fila presencial, registro de cobros y
  sincronización con Google Calendar.
- Fuente alternativa: Simplifies o Lovable.

### Otros **[C]**

- **Academia:** panel sobre una API externa (inscripciones, cupos, grupos y recordatorios).
  **[I]** Es un desarrollo a medida para un cliente.
- **Notificaciones:** en la app, web push y nativas; avisos de derivación por correo o WhatsApp.
- **Correo de marca:** cuentas SMTP/IMAP, plantillas y reglas por eventos.
- **Soporte:** tickets ligados a grupos de WhatsApp y denuncias de contenido.
- **Dominios:** alta con registro DNS, sitio nginx y certificado; marca blanca completa.

## 11. Campañas, publicidad y atribución

### Campañas **[C]**

| Tema | Detalle |
|---|---|
| Contenido | Plantilla aprobada en el canal oficial; texto o redacción por IA donde se permite |
| Audiencia | Etiquetas, etapa, ciclo, última charla, canal, anuncio, compras o selección manual |
| Tope | 5000 destinatarios |
| Ritmo | `slow`, `careful`, `normal`, `fast`; los valores reales los da el servidor |
| Horario propuesto | 9 a 20, de lunes a sábado |
| Exclusiones | Sin teléfono, baja, derivado a humano, duplicado, fuera de 24 h |
| Métricas | Enviado, entregado, leído, respondido, oportunidades, ventas y pedidos |

### Publicidad y atribución **[C]**

- Referido de anuncios con `sourceType`, `sourceId`, `headline` y `ctwaClid`.
- Atribución con confianza confirmada, probable o débil.
- Reporte y agente de Meta Ads: análisis y cambios con propuestas, aprobación y topes.
- Conversions API: eventos `Lead`, `Contact`, `Schedule`, `Purchase` y otros; la interfaz
  afirma enviar teléfono y correo con hash.

## 12. Integraciones y desarrolladores

### Integraciones **[C]**

| Integración | Autenticación | Alcance declarado |
|---|---|---|
| HighLevel | OAuth o API key | Bidireccional: contactos, oportunidades, mensajes, etiquetas y calendario |
| Kommo | Token u OAuth | CRM y mensajería |
| Pilot | Usuario y contraseña de API | Contactos, oportunidades, ventas, stock y tareas |
| Shopify | App del cliente y OAuth | Solo lectura |
| Tiendanube | App de la marca y OAuth | Productos, pedidos y clientes |
| Bsale | Token | Punto de venta para la tienda; sentido no determinado |
| Google Workspace | OAuth o cuenta de servicio | Calendar, Drive, Docs, Sheets, Forms y envío de Gmail |
| Simplifies | API key o credenciales | Inventario, administración y reservas |
| Enigma | URL y token | Agente para atención médica |
| Analítica y marketplaces | OAuth | Google Analytics, Ads, Search Console, Microsoft y TikTok Ads, Mercado Libre y Mercado Pago; algunas sin habilitar |

### Webhooks

| Punto **[C]** | Ruta | Autenticación |
|---|---|---|
| Disparador de automatización | `/api/v1/public/agents/webhook/{workflowId}` | `none` (por defecto), `bearer`, `hmac` |
| Canal webhook, entrada | `/api/v1/m/idx-channel-webhook/ingress/{channelId}` | `none` (por defecto), cabecera `x-idx-webhook-secret`, `hmac` |
| Canal webhook, salida | URL del usuario | Cabeceras propias; 1 reintento y 10 s de timeout |
| Kommo Salesbot | `/api/v1/m/idx-channel-webhook/salesbot/{channelId}` | No determinada |
| HighLevel | `/api/v1/integrations/crm/webhook` | No determinada |
| Bandeja externa (salida) | URL del integrador | Token y secreto mostrados una vez |

La bandeja externa emite `message.inbound`, `message.outbound`, `contact.ai_state_changed` y
`thread.updated`, con entregas `pending`, `ok`, `failed` o `dead`. No se vio otra suscripción
general de webhooks.

### Superficie para desarrolladores **[C]**

- Los planes declaran `api: none | read | full`, pero **no se halló** gestión de claves, ruta
  pública ni documentación. Hay que pedirla.
- El "módulo de desarrolladores" es un kit de **plugins y temas** (ZIP con manifiesto, revisión
  y publicación), no una API.
- "Conectar Claude" ofrece comandos de instalación para Claude Code y usa **MCP**. Las apps
  quedan en solo lectura o lectura y cambios, se pueden revocar, exigen segundo factor y los
  cambios importantes se confirman en el panel. Según la interfaz, no se muestra a
  `client_admin`.

### Modo embebido y app nativa **[C]**

Orientado al socio Simplifies: entrada por código, mensajes `postMessage` con orígenes
permitidos y pase nativo. App "LiaApp" con Capacitor para iOS, Android y macOS.

## 13. Planes, facturación y límites

- **[V]** La cuenta tiene el plan "Negocio" en prueba: canales ilimitados, 10 usuarios, 1000
  conversaciones por mes, voz, campañas, supervisor, integraciones completas y API de lectura.
- **[C]** Funciones por plan: canales, usuarios, conversaciones, voz, tiendas, campañas, reporte
  semanal, supervisor, gestión por chat, integraciones, multi-sucursal y API.
- **[C]** Estados: `trialing`, `active`, `past_due`, `canceled`; mensual o anual.
- **[C]** Otro flujo (producto "Umi") admite Stripe, cripto, Binance o pago manual. La IA se
  pausa por prueba o período vencido, pago fallido o cancelación.
- **[C]** La agencia tiene finanzas propias: cobros, recordatorios por WhatsApp, costos y margen.

## 14. Lo que no se pudo determinar

| Tema | Motivo |
|---|---|
| Modelo, prompt, modo y nodos del bot de la cuenta | El rol no lo muestra |
| Prompt interno y secciones del prompt | Viven en el servidor |
| Ventana de historial y compactación | Viven en el servidor |
| Base de datos, ORM, framework y hosting | Sin pistas en el frontend |
| Copias de seguridad | No hay pantallas ni textos; no prueba que no existan |
| Reglas reales de autorización, aislamiento y retención | Solo se ven en el servidor |
| API pública del plan | No está en el frontend |
| Firma HMAC y reintentos de salida | No se declaran |
| Efectos de las herramientas en el chat de prueba | No se ejecutó |

Tampoco se revisaron a fondo las estadísticas, los tableros comerciales ni el análisis
semántico de REA.

## 15. Preguntas para la agencia

1. ¿Qué proveedor, modelo y tipo de credencial usa nuestro bot?
2. ¿Podemos ver el prompt y el registro de ejecuciones?
3. ¿Qué base de datos se usa, dónde se aloja, cómo se respalda y quiénes son los
   subencargados?
4. ¿Qué app de Meta figura como proveedor de nuestra cuenta de WhatsApp?
5. ¿Hay webhooks nuestros sin autenticación o apps conectadas con acceso a nuestros datos?
6. ¿Qué significa `api: read` y dónde está su documentación?
7. ¿Cuándo termina la prueba y qué pasa con los datos si no se renueva?

## 16. Propiedad intelectual

El sitio declara en `/llms.txt` que el software es de IDX y pide permiso antes de extraer datos
de forma automatizada, clonarlo o reproducirlo con IA. La sesión analizada es de un cliente de
la agencia. Este informe sirve para entender el servicio; usarlo para replicar el software
requiere ese permiso.
