import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { createBrowserRouter } from "react-router";
import { RouterProvider } from "react-router/dom";
import { PaginaSalud } from "./salud/PaginaSalud";

const clienteConsultas = new QueryClient();
const rutas = createBrowserRouter([{ path: "/", element: <PaginaSalud /> }]);

const raiz = document.getElementById("raiz");
if (raiz === null) {
  throw new Error("Falta el elemento #raiz en index.html");
}

createRoot(raiz).render(
  <StrictMode>
    <QueryClientProvider client={clienteConsultas}>
      <RouterProvider router={rutas} />
    </QueryClientProvider>
  </StrictMode>,
);
