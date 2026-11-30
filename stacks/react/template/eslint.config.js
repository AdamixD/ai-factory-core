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

// The UI catalogue (src/components/ui, owned by ai-factory-core, ADR-0031) is the only place
// that may use primitives, motion and other UI libraries; product code composes catalogue
// components. A missing component is requested from core, never added here.
const CATALOGUE = "Use the UI catalogue (@/components/ui, see src/components/ui/README.md); request a missing component from ai-factory-core.";
const restrictedImports = [
  { group: ["@base-ui/react", "@base-ui/react/*", "radix-ui", "@radix-ui/*"], message: `Primitives are used only inside the catalogue. ${CATALOGUE}` },
  { group: ["motion", "motion/*", "framer-motion", "framer-motion/*"], message: `Motion is used only inside the catalogue; use the motion token classes. ${CATALOGUE}` },
  {
    group: [
      "react-icons", "react-icons/*", "@heroicons/*", "@hugeicons/*", "@tabler/icons-react", "@phosphor-icons/*",
      "@fortawesome/*", "@iconify/*", "@mui/icons-material", "@mui/icons-material/*",
    ],
    message: "Icons come only from lucide-react (one icon set for the organisation).",
  },
  {
    group: [
      "@mui/*", "@mantine/*", "@chakra-ui/*", "@heroui/*", "antd", "antd/*", "@fluentui/*", "react-bootstrap",
      "react-bootstrap/*", "@headlessui/*", "react-aria-components", "react-aria", "@ark-ui/*", "@coss/*",
      "sonner", "vaul", "cmdk", "styled-components", "@emotion/*",
    ],
    message: `Other UI libraries are not used. ${CATALOGUE}`,
  },
  {
    group: ["*.css", "*.scss", "*.sass", "*.less", "*.styl", "*.pcss", "!@/styles/globals.css"],
    message: "Stylesheets come only from the catalogue: src/main.tsx imports @/styles/globals.css once.",
  },
];
// Raw interactive elements that have a catalogue component, and elements that carry styles.
const rawElements = [
  ["button", "Button from @/components/ui/button"],
  ["input", "Input or Checkbox from @/components/ui"],
  ["select", "Select from @/components/ui/select"],
  ["textarea", "Textarea from @/components/ui/textarea"],
  ["dialog", "Dialog from @/components/ui/dialog"],
].map(([element, component]) => ({
  selector: `JSXOpeningElement[name.name='${element}']`,
  message: `Use ${component} instead of a raw <${element}> (ai-factory-core UI catalogue).`,
}));
const styleElements = [
  { selector: "JSXOpeningElement[name.name='style']", element: "<style>" },
  {
    // rel="…", rel={"…"} or rel={`…`} that names a stylesheet
    selector:
      "JSXOpeningElement[name.name='link']:has(JSXAttribute[name.name='rel'] :matches(Literal[value=/stylesheet/i], TemplateElement[value.raw=/stylesheet/i]))",
    element: '<link rel="stylesheet">',
  },
].map(({ selector, element }) => ({
  selector,
  message: `No ${element}: styles come only from the catalogue stylesheet (src/styles/).`,
}));
const tokenSyntax = [
  { selector: `Literal[value=${colourLiteral}]`, message: "Colour literals bypass the design tokens; use a theme class." },
  { selector: `TemplateElement[value.raw=${colourLiteral}]`, message: "Colour literals bypass the design tokens; use a theme class." },
  { selector: "JSXAttribute[name.name='style']", message: "Inline styles bypass the design tokens; use theme classes." },
];

export default tseslint.config(
  { ignores: ["dist", "coverage", "playwright-report", "test-results", "public/mockServiceWorker.js"] },
  {
    files: ["**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"],
    extends: [js.configs.recommended, ...tseslint.configs.recommended],
    languageOptions: { ecmaVersion: 2023, globals: { ...globals.browser, ...globals.node } },
  },
  {
    files: ["src/**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"],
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
        {
          restrict: [
            { pattern: "\\[.*\\]", message: "Arbitrary values bypass the design tokens; use a theme class." },
            {
              pattern: "^(.*:)?(bg|text|border|ring|outline|fill|stroke|from|via|to|divide|placeholder|caret|accent|decoration|shadow)(-[a-z]+)?-(black|white)(/.*)?$",
              message: "Black and white are reserved for catalogue overlays; use a semantic token class.",
            },
          ],
        },
      ],
      "no-restricted-imports": ["error", { patterns: restrictedImports }],
      "no-restricted-syntax": ["error", ...tokenSyntax, ...rawElements, ...styleElements],
    },
  },
  {
    // The catalogue (owned by ai-factory-core, from the shadcn CLI) keeps its own arbitrary
    // values (sizes, selectors) and uses the primitives; colours still come only from the tokens.
    files: ["src/components/ui/**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"],
    rules: {
      "react-refresh/only-export-components": "off",
      "better-tailwindcss/no-restricted-classes": "off",
      "no-restricted-imports": "off",
      "no-restricted-syntax": ["error", ...tokenSyntax],
    },
  },
);
