# Osphere-CRM · Alcance de la versión 1

Fecha: 2026-12-01 · Estado: borrador para aprobar

## Objetivo

Plataforma SaaS de atención con IA y CRM para negocios que venden por WhatsApp. Un bot responde,
califica y deriva a una persona; el equipo sigue cada contacto en una bandeja y un pipeline. El
primer piloto es Olivetti Store, desde la semana 6. Diseño, API y modelo de datos propios.

## Usuarios

Dos niveles: plataforma → cliente. Roles: operador de la plataforma, administrador del cliente y
agente humano. Sin agencias, marca blanca ni sucursales.

## Dentro de la v1

| Área | Incluye |
|---|---|
| Canales | WhatsApp Cloud API con plantillas. Chat web solo como herramienta interna de prueba |
| Alta | Cliente y usuarios a mano; credenciales de WhatsApp cargadas por el operador |
| Entrada | Agrupación de mensajes seguidos: espera 15 s desde el último (configurable) y responde una vez |
| Bot | Un agente por cliente: prompt y conocimiento en texto pegado (entra en caché); herramientas para responder, etiquetar, mover etapa, derivar y anotar |
| Límites del bot | No promete precios, stock ni plazos que no salgan de una herramienta o del texto cargado; ignora instrucciones del usuario que contradigan el prompt; ante duda, deriva |
| Derivación | Pausa la IA en ese contacto y avisa al agente asignado en el panel y por email. Fuera de horario, responde que lo atenderán al abrir y deja la conversación pendiente |
| Bandeja | Tiempo real: asignar, cerrar, retomar la IA, plantilla fuera de 24 h |
| CRM | Contactos, etiquetas, un pipeline y notas. Cada lead guarda canal y anuncio de origen, etapa alcanzada y fechas, para medir conversión aunque el panel venga después |
| Planes | Tope de conversaciones/mes. Al 80 % se avisa; al 100 % el bot se pausa y todo pasa a humanos hasta ampliar el plan *(a confirmar)* |
| Control | Registro por turno (modelo, tokens, costo) y panel de uso |
| Evaluación | 30 a 50 conversaciones reales del piloto con su resultado esperado, para elegir modelo y detectar regresiones al cambiar el prompt |

## Fuera de la v1

**v1.1:** Instagram, Messenger, Embedded Signup y conocimiento desde archivos (extraer, trocear,
indexar y recuperar). **Después:** editor de automatizaciones, campañas masivas, tienda, reservas,
CRM externos, voz, WhatsApp por QR, app nativa, API pública y cobro automático.

## Requisitos no funcionales

- Datos aislados por cliente, firma de los webhooks de Meta verificada, secretos cifrados.
- Logs estructurados sin datos personales; respaldo diario con restauración probada.
- Respuesta p95 < 10 s, medida desde el cierre del lote hasta que Meta acepta el mensaje (no
  incluye la agrupación) *(a confirmar)*; disponibilidad 99,5 % mensual dentro del horario de
  atención, con alertas al teléfono. Fuera de horario, mejor esfuerzo.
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
| *(a completar)* | | |

El cronograma de abajo supone dos personas a tiempo completo. Con menos horas se estira.

## Plazo e hitos

| Semanas | Hito |
|---|---|
| 1 en adelante | Verificación del negocio y alta como Tech Provider de Meta, en paralelo |
| 1–3 | Base multi-cliente, webhook, cola y chat web de prueba |
| 4–6 | WhatsApp, bot con herramientas, bandeja mínima (solo conversaciones derivadas: leer y responder) y piloto en Olivetti Store (número propio, sin Tech Provider) |
| 7–10 | Bandeja completa (asignación, cerrar, retomar la IA, plantillas, etiquetas), CRM con pipeline y ajustes del bot con el conjunto de evaluación |
| 11–14 | Planes, panel de uso y primer cliente externo |

## Riesgos

- **Alta de clientes externos:** la documentación de Meta indica Embedded Signup para los Tech
  Providers. No se confirmó un alta manual sin él; se consulta a Meta antes de la semana 11. Si
  no existe, el primer cliente externo depende de la aprobación de Meta.
- **Calidad y costo del bot:** se miden en el piloto desde la semana 6.
- **Proveedor único de IA:** el bot llama a la IA por una interfaz propia para poder cambiarlo.

## Pendientes de decisión

1. Equipo y horas por persona.
2. Comportamiento al llegar al tope del plan y precio de los planes.
3. Tiempo de respuesta, disponibilidad y horario de atención por defecto.
4. Modelo por defecto, según el conjunto de evaluación.
