import { useQuery } from "@tanstack/react-query";
import { obtenerSalud } from "./api";

/** Página inicial del hola mundo: muestra si la API y la base responden. */
export function PaginaSalud() {
  const salud = useQuery({ queryKey: ["salud"], queryFn: () => obtenerSalud() });

  return (
    <main>
      <h1>Osphere-CRM</h1>
      <p role="status">{textoDeEstado(salud.status, salud.data)}</p>
    </main>
  );
}

function textoDeEstado(consulta: "pending" | "error" | "success", estado?: string): string {
  if (consulta === "pending") return "Consultando la API…";
  if (consulta === "error") return "La API no responde";
  return estado === "ok" ? "API y base: ok" : "La API responde, pero la base no";
}
