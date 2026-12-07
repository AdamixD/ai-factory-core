import path from "node:path";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, loadEnv, type Plugin, type ProxyOptions } from "vite";

// The motion code gets its own chunk; scripts/check-bundle.mjs measures it against the motion
// budget after every build and reads the modules of each chunk from dist/.vite/modules.json
// (ai-factory-core ADR-0036).
const MOTION = /[\\/]node_modules[\\/](motion|motion-dom|motion-utils|framer-motion)[\\/]/;

// A module as the bundle check reads it: `<package>/<path>` for dependencies, the path
// relative to web/ for product code (no local paths in the build output).
function moduleName(id: string): string {
  const parts = id.split(/[\\/]node_modules[\\/]/);
  if (parts.length > 1) return parts.at(-1) ?? id;
  return id.startsWith("\0") ? id.slice(1) : path.relative(import.meta.dirname, id).split(path.sep).join("/");
}

function moduleList(): Plugin {
  return {
    name: "module-list",
    generateBundle(_options, bundle) {
      const chunks: Record<string, string[]> = {};
      for (const output of Object.values(bundle)) {
        if (output.type !== "chunk") continue;
        chunks[output.fileName] = Object.entries(output.modules)
          .filter(([, module]) => module.renderedLength > 0)
          .map(([id]) => moduleName(id))
          .sort();
      }
      this.emitFile({ type: "asset", fileName: ".vite/modules.json", source: `${JSON.stringify(chunks, null, 2)}\n` });
    },
  };
}

/**
 * The dev proxy to the product's API (ai-factory-core ADR-0047): each comma-separated prefix of
 * `API_PATHS` (default `/v1`) goes to `API_ORIGIN`; without `API_ORIGIN` nothing is proxied and
 * the app runs on its mocks.
 */
export function apiProxy(env: Record<string, string | undefined>): Record<string, ProxyOptions> | undefined {
  const origin = env.API_ORIGIN?.trim();
  if (!origin) return undefined;
  const paths = (env.API_PATHS?.trim() || "/v1").split(",").map((entry) => entry.trim()).filter(Boolean);
  return Object.fromEntries(paths.map((prefix) => [prefix, { target: origin, changeOrigin: true }]));
}

// The product root's .env (a copy of its .env.example) gives the dev proxy its target; only the
// prefix API_ is loaded, and Vite exposes only VITE_ variables to the bundle.
function apiDevProxy(): Plugin {
  return {
    name: "api-dev-proxy",
    config(_config, { mode }) {
      const proxy = apiProxy(loadEnv(mode, path.resolve(import.meta.dirname, ".."), "API_"));
      return proxy ? { server: { proxy } } : undefined;
    },
  };
}

export default defineConfig({
  plugins: [react(), tailwindcss(), moduleList(), apiDevProxy()],
  resolve: {
    alias: { "@": path.resolve(import.meta.dirname, "src") },
  },
  server: { port: 5173, strictPort: true },
  build: {
    rollupOptions: {
      output: {
        manualChunks: (id) => (MOTION.test(id) ? "motion" : undefined),
      },
    },
  },
});
