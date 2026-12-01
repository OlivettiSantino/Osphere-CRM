import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { cleanup, render, screen } from "@testing-library/react";
import { afterEach, describe, expect, it, vi } from "vitest";
import { obtenerSalud } from "./api";
import { PaginaSalud } from "./PaginaSalud";

function respuestaJson(cuerpo: unknown, status = 200): Response {
  return new Response(JSON.stringify(cuerpo), { status });
}

describe("obtenerSalud", () => {
  it("devuelve el estado de un 503 sin fallar", async () => {
    const pedir = vi.fn().mockResolvedValue(respuestaJson({ estado: "error" }, 503));

    await expect(obtenerSalud(pedir)).resolves.toBe("error");
    expect(pedir).toHaveBeenCalledWith("/api/salud");
  });

  it("falla si la respuesta no trae un estado", async () => {
    const pedir = vi.fn().mockResolvedValue(respuestaJson({ otra: "cosa" }, 502));

    await expect(obtenerSalud(pedir)).rejects.toThrow("HTTP 502");
  });
});

describe("PaginaSalud", () => {
  afterEach(() => {
    cleanup();
    vi.unstubAllGlobals();
  });

  it("muestra ok cuando la API y la base responden", async () => {
    vi.stubGlobal("fetch", vi.fn().mockResolvedValue(respuestaJson({ estado: "ok" })));
    const clienteConsultas = new QueryClient({ defaultOptions: { queries: { retry: false } } });

    render(
      <QueryClientProvider client={clienteConsultas}>
        <PaginaSalud />
      </QueryClientProvider>,
    );

    expect(await screen.findByText("API y base: ok")).toBeDefined();
  });
});
