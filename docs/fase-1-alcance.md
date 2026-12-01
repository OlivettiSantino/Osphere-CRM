# Osphere-CRM · Alcance de la versión 1

Fecha: 2026-12-01 · Estado: borrador para aprobar · Recorte por hitos del 2026-12-01 (P12)

## Objetivo

Plataforma SaaS de atención con IA y CRM para negocios que venden por WhatsApp. Un bot responde,
califica y deriva a una persona; el equipo sigue cada contacto en una bandeja y un pipeline. El
primer piloto es Olivetti Store (Hito 1). Diseño, API y modelo de datos propios.

## Usuarios

Dos niveles: plataforma → cliente. Roles: operador de la plataforma, administrador del cliente y
agente humano. Sin agencias, marca blanca ni sucursales.

## Hitos

La v1 se entrega en tres hitos. El diseño completo está en las Fases 2 a 4; cada parte postergada
lleva el hito en que entra.

| Hito | Para qué sirve |
|---|---|
| **Hito 1 · Piloto** | Saber si el bot sirve, con Olivetti Store como único cliente |
| **Hito 2 · Primer cliente externo** | Atender a un cliente que paga, antes de tener el CRM en pantalla |
| **Hito 3 · CRM y planes** | Completar la v1: pantallas del CRM, planes con tope, operación sin comandos |

## Dentro de la v1, por hito

| Área | Hito 1 · Piloto | Hito 2 · Primer cliente externo | Hito 3 · CRM y planes |
|---|---|---|---|
| Canales | WhatsApp Cloud API; chat web de prueba interno | — | — |
| Alta | Un solo cliente (Olivetti Store), cargado por comandos | Alta manual del cliente externo, por comandos | Panel del operador |
| Entrada | Agrupación de mensajes seguidos: espera 15 s desde el último (configurable) y responde una vez | — | — |
| Bot | Un agente por cliente: prompt y conocimiento en texto pegado (entra en caché); las seis herramientas (responder, registrar dato, etiquetar, mover etapa, derivar, anotar) | Ajustes con lo aprendido en el piloto | **Regeneración:** si llega un mensaje mientras el bot genera, descarta y responde el lote ampliado. Hasta Hito 3, el mensaje nuevo entra en el turno siguiente |
| Límites del bot | No promete precios, stock ni plazos que no salgan de una herramienta o del texto cargado; ignora instrucciones del usuario que contradigan el prompt; ante duda, deriva | — | — |
| Derivación | Pausa la IA en ese contacto y avisa por email a los agentes de guardia. Fuera de horario, responde que lo atenderán al abrir | Recordatorio a los 10 min, aviso al administrador a los 30 min, aviso repetido si el contacto escribe, alerta de derivación olvidada, avisos en el panel | — |
| Bandeja | Mínima: lista de derivadas, leer, responder, una plantilla fija para después de 24 h; refresco cada 5 s | Completa en tiempo real: tomar, asignar, cerrar, retomar la IA, elegir plantilla | — |
| CRM | Los datos se guardan desde el primer mensaje (contactos, leads, etapas, clasificación, datos de calificación, etiquetas, notas, origen); el agente ve el resumen de la derivación | — | Pantallas: contactos, pipeline (incluido marcar `ganado` o `perdido`), etiquetas, notas y datos; cierre de leads inactivos a 30 días |
| Planes | Uso registrado (conversaciones del mes) | Reporte mensual de uso para el cobro manual; sin tope automático | Tope de conversaciones/mes: aviso al 80 %, pausa del bot al 100 % *(a confirmar)*; panel de planes |
| Control | Registro por turno (modelo, tokens, costo) | — | Panel de uso |
| Evaluación | Se arman los casos con conversaciones del piloto, como archivos anonimizados fuera del repositorio y de la base, y se corren con un script | — | Evaluación dentro de la base (tablas y comando de la Fase 4) |
| Privacidad | — | — | Anonimización a pedido y retención configurable |
| Operación | Producción sola, sin entorno de pruebas | Archivo continuo de WAL, simulacro de restauración, VPS más grande | Entorno de pruebas (staging) |

Siempre desde Hito 1, aunque no figure en el pedido del piloto: cierre de conversaciones por inactividad
a las 72 h. La bandeja mínima no cierra ni devuelve conversaciones a la IA, y sin ese cierre una
conversación atendida por un agente no vuelve nunca al bot (Fase 2, transición 15).

## Fuera de la v1

**v1.1:** Instagram, Messenger, Embedded Signup y conocimiento desde archivos (extraer, trocear,
indexar y recuperar). **Después:** editor de automatizaciones, campañas masivas, tienda, reservas,
CRM externos, voz, WhatsApp por QR, app nativa, API pública y cobro automático.

## Requisitos no funcionales

- Datos aislados por cliente, firma de los webhooks de Meta verificada, secretos cifrados.
- Logs estructurados sin datos personales; respaldo diario con restauración probada.
- Respuesta p95 < 10 s, medida desde el cierre del lote hasta que Meta acepta el mensaje (no
  incluye la agrupación) *(a confirmar)*.
- **Disponibilidad.** En el piloto (Hito 1) no hay compromiso: el único cliente es Osphere, hay alertas
  al teléfono y se atiende por mejor esfuerzo, sin franjas de guardia. Antes del primer cliente
  externo (Hito 2) se fija el objetivo con los datos de caídas del piloto; punto de partida: **99 %
  mensual dentro del horario de atención**.
- **Ley 25.326:** los mensajes salen del país hacia el proveedor de IA y el hosting, y Osphere
  trata datos por cuenta de sus clientes. Probablemente hagan falta cláusulas de encargo y de
  transferencia internacional en el contrato y la inscripción de la base. Consulta legal antes
  del primer cliente externo.

## Volumen

10 a 50 clientes en el primer año, hasta 1000 conversaciones/mes cada uno: hasta 50.000/mes
(unas 1700 por día). Un monolito con cola alcanza.

## Presupuesto de operación

| Concepto | Quién paga | Estimación por conversación |
|---|---|---|
| Servidor, base de datos, Redis, respaldos | Osphere | < USD 100/mes en total |
| IA | Cliente, dentro del plan | Haiku 5.5 ≈ USD 0,003; Sonnet 5.5 ≈ USD 0,06 |
| Plantillas de WhatsApp | Cliente, en su cuenta de Meta | Marketing ≈ USD 0,06–0,07; utility ≈ USD 0,03; servicio gratis |

Supuesto de IA: 8 turnos por conversación y, **en cada turno**, 6000 tokens de entrada (4000 en
caché) y 300 de salida. La diferencia de 20 veces es la de la tabla de precios (Haiku 5.5 cuesta
USD 0,10/0,50 por millón y Sonnet 5.5 USD 2/10). No incluye el razonamiento del modelo, que suma
salida: el conjunto de evaluación da el costo real. Con 50.000 conversaciones/mes la IA cuesta
unos USD 150 (Haiku) o USD 3000 (Sonnet), así que va al precio del plan. Precios de Claude al
2026-11-03; los de Meta son de terceros y se confirman en su página oficial (cobra en ARS).

## Equipo

| Persona | Rol | Horas por semana |
|---|---|---|
| Santino | Desarrollo; maneja todos los lenguajes | 15 |
| Segunda persona *(nombre a completar)* | Desarrollo; maneja todos los lenguajes | 15 |
| **Total** | | **30** |

El plan se estima en horas y se convierte a semanas de calendario con 30 h por semana. Las
vacaciones y las semanas con menos horas corren las fechas.

## Plazo e hitos

**Estimación por tareas** **[E]**: horas de trabajo entre las dos personas, sin historial de
velocidad. Por eso hay un punto de control en la semana 3.

**Hito 1 · Piloto**

| Tarea | Horas [E] |
|---|---|
| Entorno: repositorio, Compose, Caddy, despliegue a producción, Sentry, alertas, respaldo con el script del ERP | 30 |
| Núcleo: transacciones con aislamiento por cliente, configuración, logs, cifrado, cola, auditoría | 30 |
| Migraciones del modelo de datos (todas las tablas salvo las de evaluación) | 30 |
| Ingreso de usuarios y sesiones | 15 |
| Comandos de alta: cliente, canal, configuración del bot, usuarios, plantilla | 10 |
| Canal WhatsApp (firma, entrada y salida) y chat web de prueba | 25 |
| Ingesta: webhook y procesamiento de cada mensaje | 20 |
| Mensajería: envío, reintentos, estados de entrega, plantilla fija | 20 |
| IA: interfaz, adaptador de Claude, prompt con caché, costo por turno | 20 |
| Bot: agrupación, turno, seis herramientas, confirmación, mensajes viejos | 45 |
| Servicios de CRM que usan las herramientas (etapas, clasificación, datos, etiquetas, notas, reaperturas) | 25 |
| Conversaciones: estados del piloto, derivación, cierre por inactividad | 20 |
| Aviso por email, incluido fuera de horario | 10 |
| Bandeja mínima: pantallas y su API | 35 |
| Meta: app, número, suscripción, aprobación de la plantilla, pruebas de punta a punta | 15 |
| Pruebas de integración y medición de latencia | 20 |
| Prompt y conocimiento de Olivetti Store (Fase 8) | 15 |
| **Subtotal** | **385** |

**Hito 2 · Primer cliente externo**

| Tarea | Horas [E] |
|---|---|
| Bandeja completa: tomar, asignar, cerrar, retomar la IA, elegir plantilla, tiempo real | 45 |
| Recordatorio, aviso al administrador, aviso repetido, derivación olvidada, avisos en el panel | 15 |
| Prueba de aislamiento con dos clientes y alta del segundo | 10 |
| Archivo continuo de WAL y simulacro de restauración | 10 |
| Reporte mensual de uso para el cobro manual | 5 |
| Ajustes del bot con lo aprendido en el piloto | 20 |
| **Subtotal** | **105** |

**Hito 3 · CRM y planes**

| Tarea | Horas [E] |
|---|---|
| Pantallas de CRM: contactos, pipeline, etiquetas, notas, datos | 60 |
| Planes: aviso al 80 %, tope al 100 %, panel de uso y de planes | 30 |
| Panel del operador | 35 |
| Regeneración de la respuesta | 10 |
| Anonimización y retención | 20 |
| Evaluación dentro de la base | 25 |
| Entorno de pruebas | 8 |
| Cierre de leads a 30 días y conciliación de uso | 8 |
| **Subtotal** | **196** |

**De horas a semanas:**

| Hito | Horas [E] | Con 20 % de margen [E] | Semanas de esfuerzo (80 h) | Semanas de calendario (30 h) | Termina en la semana de calendario |
|---|---|---|---|---|---|
| Hito 1 · Piloto | 385 | 462 | 5,8 | 15,4 | **16** |
| Hito 2 · Primer cliente externo | 105 | 126 | 1,6 | 4,2 | **20** |
| Hito 3 · CRM y planes | 196 | 235 | 2,9 | 7,8 | **28** |
| **Total v1** | **686** | **823** | **10,3** | **27,4** | |

De dónde sale cada número:

- **Horas por tarea:** estimadas **[E]**, sin datos de velocidad real.
- **Margen del 20 %:** estimado **[E]**, para lo que no se previó.
- **Semana de esfuerzo = 80 h:** la unidad del cronograma anterior (dos personas a tiempo completo,
  40 h cada una; supuesto).
- **Semana de calendario = 30 h:** dato del equipo (15 h por persona).
- **Semana en que termina:** horas acumuladas con margen ÷ 30, redondeado hacia arriba (462 → 16;
  588 → 20; 823 → 28). Cuenta desde el comienzo del desarrollo (Fase 6).

**Control cruzado.** El cronograma anterior daba 14 semanas × 80 h = 1120 h para toda la v1, también
estimado y sin desglose. La estimación por tareas da 823 h con margen, un 27 % menos. Si la velocidad
real se pareciera al cronograma anterior (factor 1,36), los hitos terminarían en las semanas 21, 27 y
38. Ese es el escenario pesimista hasta el punto de control.

**En paralelo, sin horas de desarrollo:** verificación del negocio y alta como Tech Provider de Meta
desde la semana 1; consulta legal antes de Hito 2.

## Punto de control: semana 3

Al terminar la tercera semana de desarrollo (unas 90 h) se mide la velocidad real y se replanifica.

- **Qué tiene que estar hecho según el plan:** entorno, núcleo y migraciones (90 h estimadas).
- **Qué se registra desde el día 1:** horas reales por tarea, en una planilla simple.
- **Velocidad** = horas estimadas de las tareas terminadas ÷ horas reales usadas.
- **Replanificación:** las horas que faltan se dividen por la velocidad y se recalculan las
  semanas de los tres hitos. Si Hito 1 se corre más de 3 semanas respecto de la semana 16, se decide
  entre recortar más alcance del piloto o aceptar la fecha nueva. El resultado se anota en este
  documento.
- **Además se revisa:** si la prueba de la cola con la conexión de la base funcionó (Fase 4, A3) y si
  el número de Meta del piloto ya está listo.

## Riesgos

- **Alta de clientes externos:** la documentación de Meta indica Embedded Signup para los Tech
  Providers. No se confirmó un alta manual sin él; se consulta a Meta antes de empezar Hito 2. Si no
  existe, el primer cliente externo depende de la aprobación de Meta.
- **Calidad y costo del bot:** se miden en el piloto (Hito 1).
- **Proveedor único de IA:** el bot llama a la IA por una interfaz propia para poder cambiarlo.
- **Plazo:** la estimación no tiene historial; el punto de control de la semana 3 la corrige.
- **Recorte, sin pantalla de pipeline hasta Hito 3:** en Hito 2 los agentes del cliente externo no pueden
  marcar una venta como `ganado` (solo el agente la marca). Esas ventas no quedan registradas para
  medir conversión, y la lógica de postventa (lead anterior en `ganado`) no se activa. No hay que
  rehacer nada en Hito 3, pero el dato de ese período se pierde.
- **Recorte, anonimización en Hito 3:** si un contacto del cliente externo pide la supresión de sus
  datos (Ley 25.326) antes de Hito 3, se resuelve a mano en la base.
- **Recorte, sin entorno de pruebas hasta Hito 3:** en Hito 2 los cambios se prueban en local y van directo
  a producción con un cliente que paga.
- **Recorte, sin regeneración:** el bot puede responder un lote cuando el contacto ya escribió algo
  más; el mensaje nuevo se responde en el turno siguiente. En el piloto se mide cuántas veces pasa
  para decidir si entra antes de Hito 3.

## Pendientes de decisión

1. Comportamiento al llegar al tope del plan y precio de los planes (Hito 3).
2. Tiempo de respuesta y horario de atención por defecto; objetivo de disponibilidad antes de Hito 2.
3. Modelo por defecto, según el conjunto de evaluación.
4. Nombre de la segunda persona del equipo.
