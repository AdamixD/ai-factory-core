// ESLint configuration of the stack `react` (ai-factory-core ADR-0024).
// Import boundaries and design-token rules are errors; eslint.rules.test.ts
// proves that each of them fires.
import { readdirSync } from "node:fs";
import js from "@eslint/js";
import betterTailwind from "eslint-plugin-better-tailwindcss";
import { createTypeScriptImportResolver } from "eslint-import-resolver-typescript";
import importX, { createNodeResolver } from "eslint-plugin-import-x";
import reactHooks from "eslint-plugin-react-hooks";
import reactRefresh from "eslint-plugin-react-refresh";
import globals from "globals";
import tseslint from "typescript-eslint";

const features = readdirSync(new URL("./src/features", import.meta.url), { withFileTypes: true })
  .filter((entry) => entry.isDirectory())
  .map((entry) => entry.name);

// Each zone: files in `target` may not import from `from`.
const zones = [
  // features are independent of each other: share code through domain, api, components or lib
  ...features.map((feature) => ({
    target: `./src/features/${feature}`,
    from: "./src/features",
    except: [`./${feature}`],
    message: "Features do not import other features; move shared code to domain/, api/, components/ or lib/.",
  })),
  { target: "./src/domain", from: ["./src/features", "./src/api", "./src/app"], message: "domain/ is the base layer." },
  ...["components", "lib", "api", "mocks", "styles"].map((layer) => ({
    target: `./src/${layer}`,
    from: ["./src/features", "./src/app"],
    message: `${layer}/ is shared code; it does not import features/ or app/.`,
  })),
  { target: "./src/features", from: "./src/app", message: "features/ do not import app/." },
];

const colourLiteral = "/#[0-9a-fA-F]{3,8}\\b|\\b(rgba?|hsla?|oklch|oklab|lab|lch|hwb)\\(/";

export default tseslint.config(
  { ignores: ["dist", "coverage", "playwright-report", "test-results", "public/mockServiceWorker.js"] },
  {
    files: ["**/*.{ts,tsx,js,mjs}"],
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    languageOptions: { ecmaVersion: 2023, globals: { ...globals.browser, ...globals.node } },
  },
  {
    files: ["src/**/*.{ts,tsx}"],
    plugins: {
      "import-x": importX,
      "react-hooks": reactHooks,
      "react-refresh": reactRefresh,
      "better-tailwindcss": betterTailwind,
    },
    settings: {
      "import-x/resolver-next": [
        createTypeScriptImportResolver({ project: "./tsconfig.app.json" }),
        createNodeResolver(),
      ],
      "better-tailwindcss": { entryPoint: "src/styles/globals.css" },
    },
    rules: {
      ...reactHooks.configs.recommended.rules,
      "react-refresh/only-export-components": ["error", { allowConstantExport: true }],
      "import-x/no-restricted-paths": ["error", { zones }],
      "import-x/no-cycle": "error",
      "better-tailwindcss/no-unknown-classes": "error",
      "better-tailwindcss/no-restricted-classes": [
        "error",
        { restrict: [{ pattern: "\\[.*\\]", message: "Arbitrary values bypass the design tokens; use a theme class." }] },
      ],
      "no-restricted-syntax": [
        "error",
        { selector: `Literal[value=${colourLiteral}]`, message: "Colour literals bypass the design tokens; use a theme class." },
        { selector: `TemplateElement[value.raw=${colourLiteral}]`, message: "Colour literals bypass the design tokens; use a theme class." },
        { selector: "JSXAttribute[name.name='style']", message: "Inline styles bypass the design tokens; use theme classes." },
      ],
    },
  },
  {
    // The shadcn/ui kit is added with the shadcn CLI and keeps its own arbitrary
    // values (sizes, selectors); colours still come only from the tokens.
    files: ["src/components/ui/**/*.tsx"],
    rules: {
      "react-refresh/only-export-components": "off",
      "better-tailwindcss/no-restricted-classes": "off",
    },
  },
);
