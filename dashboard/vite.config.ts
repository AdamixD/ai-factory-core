import path from "node:path";
import tailwindcss from "@tailwindcss/vite";
import react from "@vitejs/plugin-react";
import { defineConfig, type Plugin } from "vite";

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

// The Content-Security-Policy of the built page (US-41, ADR-0084). GitHub Pages sets no headers,
// so the policy is a <meta> element, first in <head>; the dev server goes without it (its client
// injects scripts and a websocket). The page reads dashboard.json beside it and, on a snapshot of a
// public repository, the GitHub REST API; nothing else.
const CONTENT_SECURITY_POLICY = [
  "default-src 'self'",
  "connect-src 'self' https://api.github.com",
  "style-src 'self' 'unsafe-inline'",
  "object-src 'none'",
  "base-uri 'self'",
  "form-action 'none'",
].join("; ");

function contentSecurityPolicy(): Plugin {
  return {
    name: "content-security-policy",
    apply: "build",
    transformIndexHtml: () => [
      { tag: "meta", attrs: { "http-equiv": "Content-Security-Policy", content: CONTENT_SECURITY_POLICY }, injectTo: "head-prepend" },
    ],
  };
}

export default defineConfig({
  // Relative asset paths: the same bundle runs under a GitHub Pages sub-path and from
  // `factory dashboard` (ADR-0062).
  base: "./",
  plugins: [contentSecurityPolicy(), react(), tailwindcss(), moduleList()],
  resolve: {
    alias: { "@": path.resolve(import.meta.dirname, "src") },
  },
  server: { port: 5174, strictPort: true },
  build: {
    rollupOptions: {
      output: {
        manualChunks: (id) => (MOTION.test(id) ? "motion" : undefined),
      },
    },
  },
});
