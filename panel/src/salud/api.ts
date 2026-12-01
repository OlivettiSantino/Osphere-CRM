/** Estado que informa la API en /api/salud. */
export type EstadoSalud = "ok" | "error";

/**
 * Consulta la salud de la API. Un 503 es una respuesta válida (la base no responde), así que
 * solo falla si la respuesta no trae un estado.
 */
export async function obtenerSalud(pedir: typeof fetch = fetch): Promise<EstadoSalud> {
  const respuesta = await pedir("/api/salud");
  const cuerpo: unknown = await respuesta.json();
  if (!esRespuestaSalud(cuerpo)) {
    throw new Error(`Respuesta inesperada de /api/salud (HTTP ${respuesta.status})`);
  }
  return cuerpo.estado;
}

function esRespuestaSalud(cuerpo: unknown): cuerpo is { estado: EstadoSalud } {
  if (typeof cuerpo !== "object" || cuerpo === null || !("estado" in cuerpo)) {
    return false;
  }
  return cuerpo.estado === "ok" || cuerpo.estado === "error";
}
