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

// The UI catalogue (src/components/ui and src/components/blocks, owned by ai-factory-core,
// ADR-0031, ADR-0036) is the only place that may use primitives, motion, the table, form and
// router libraries and other UI libraries; product code composes blocks and components. A
// missing block or component is requested from core, never added here.
const CATALOGUE = "Use the UI catalogue (@/components/blocks and @/components/ui, see src/components/ui/README.md); request a missing block or component from ai-factory-core.";
const primitives = {
  group: ["@base-ui/react", "@base-ui/react/*", "radix-ui", "@radix-ui/*"],
  message: `Primitives are used only inside the catalogue. ${CATALOGUE}`,
};
const motionLibrary = {
  group: ["motion", "motion/*", "framer-motion", "framer-motion/*"],
  message: `Motion is used only inside the catalogue; use the motion token classes. ${CATALOGUE}`,
};
const tableLibrary = {
  group: ["@tanstack/react-table", "@tanstack/react-table/*", "@tanstack/table-core", "@tanstack/table-core/*"],
  message: `Tables come from the data-table block (@/components/blocks/data-table: DataTable and its column helpers). ${CATALOGUE}`,
};
const formLibrary = {
  group: ["react-hook-form", "react-hook-form/*", "@hookform/*"],
  message: `Forms come from the form-page block (@/components/blocks/form-page: FormPage, SettingsPage and the form fields). ${CATALOGUE}`,
};
// The router is defined once, in src/app/routes.tsx; features navigate and read the URL through
// the adapters of the navigation block, so the router can be replaced in core (ADR-0035).
const ROUTES = "src/app/routes.tsx";
const routerLibrary = {
  group: ["@tanstack/react-router", "@tanstack/react-router/*", "@tanstack/router-core", "@tanstack/router-core/*", "@tanstack/history"],
  message: `The router is imported only in ${ROUTES}; use Link, ButtonLink, useUrlState and useRouteParams from @/components/blocks/navigation.`,
};
// Even inside the catalogue only the lazy `m` components animate (LazyMotion strict, the
// motion budget of scripts/check-bundle.mjs): the full `motion` component is never imported.
const motionComponent = {
  paths: [
    { name: "motion/react", importNames: ["motion"], message: 'Import `* as m from "motion/react-m"`: the full motion component is not used (LazyMotion strict, ADR-0036).' },
    { name: "motion", importNames: ["motion"], message: 'Import `* as m from "motion/react-m"`: the full motion component is not used (LazyMotion strict, ADR-0036).' },
  ],
  patterns: [
    { group: ["motion/react-client", "framer-motion", "framer-motion/*"], message: 'Use `motion/react-m` and `motion/react` (LazyMotion strict, ADR-0036).' },
  ],
};
const otherLibraries = [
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
const restrictedImports = [primitives, motionLibrary, tableLibrary, formLibrary, routerLibrary, ...otherLibraries];
// src/app/routes.tsx: product code that defines the routes.
const routesImports = [primitives, motionLibrary, tableLibrary, formLibrary, ...otherLibraries];
// Blocks compose catalogue components (through @/components/ui) and own the libraries.
const blockImports = [primitives, ...otherLibraries];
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
// An icon-only button names its action (aesthetic rule E7, UX-NAV-04): `aria-label` or
// `aria-labelledby` on every Button with an icon size.
const iconButtons = [
  {
    selector:
      "JSXOpeningElement[name.name='Button']:has(JSXAttribute[name.name='size'] Literal[value=/^icon/]):not(:has(JSXAttribute[name.name=/^aria-label(ledby)?$/]))",
    message: "An icon-only Button needs aria-label (or aria-labelledby) naming its action (aesthetic rule E7).",
  },
];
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
// Shadows mark floating layers (menus, dialogs, toasts, the bulk action bar), which the
// catalogue draws; product surfaces are tonal layers (aesthetic rule E6, DESIGN.md).
const shadowClasses = {
  pattern: "^(.*:)?(inset-)?(drop-)?shadow(-.*)?$",
  message: "Shadows belong to the floating layers of the catalogue (aesthetic rule E6); use a tonal surface (bg-card, bg-muted).",
};
// A status colour never carries meaning alone (aesthetic rule E10, UX-TABLE-04): product code
// shows statuses with StatusBadge or statusColumn, which add the label.
const statusColourClasses = {
  pattern: "^(.*:)?(bg|fill)-(success|warning|info|destructive)(/.*)?$",
  message: "A status colour needs its label: use StatusBadge or statusColumn from @/components/blocks/data-table (aesthetic rule E10).",
};
const restrictedClasses = [
  { pattern: "\\[.*\\]", message: "Arbitrary values bypass the design tokens; use a theme class." },
  // The primary blue is a fill with white text only; on the dark background it is below 4.5:1
  // as text (aesthetic rule E10, ai-factory-core ADR-0113).
  {
    pattern: "^(.*:)?(text|decoration)-primary(/.*)?$",
    message: "The primary colour is a fill only, never text or a link (aesthetic rule E10): use text-foreground, or a Button or Badge.",
  },
  {
    pattern: "^(.*:)?(bg|text|border|ring|outline|fill|stroke|from|via|to|divide|placeholder|caret|accent|decoration|shadow)(-[a-z]+)?-(black|white)(/.*)?$",
    message: "Black and white are reserved for catalogue overlays; use a semantic token class.",
  },
];
// "AI slop" (ai-factory-core spec 061 FR-009, ADR-0037; patterns adapted from Impeccable,
// skills/af-code-review/references/ui-patterns.md): looks that make generated screens generic.
// Product code only; the catalogue and the blocks own their few deliberate uses.
const antiSlopClasses = [
  {
    pattern: "^(.*:)?(bg-(linear|radial|conic|gradient)(-.*)?|bg-clip-text|(from|via|to)-.+)$",
    message: "No gradients or gradient text (AI slop): use a solid token surface (bg-card, bg-muted) and text-foreground.",
  },
  {
    pattern: "^(.*:)?animate-.+$",
    message: "No CSS animation classes in product code (AI slop: bouncing, pulsing, blinking); use Spinner or Skeleton from @/components/ui, or the motion of the blocks.",
  },
  {
    pattern: "^(.*:)?border-[lrtbse]-([2-9]|\\d{2,})$",
    message: "No thick one-sided border as an accent (AI slop: side stripe); use a border, a tonal surface or StatusBadge.",
  },
  {
    pattern: "^(.*:)?(tracking|leading)-.+$",
    message: "Letter spacing and line height come with the type scale (text-sm, text-base, …; DESIGN.md); do not override them.",
  },
  { pattern: "^(.*:)?text-justify$", message: "No justified text: it makes uneven gaps between words; keep text-start." },
  { pattern: "^(.*:)?clip-.+$", message: "No clip-path shapes (AI slop: organic shapes); use the catalogue's radius tokens." },
];
// Animating every property is slow and animates layout by accident, everywhere (catalogue included).
const transitionAll = {
  pattern: "^(.*:)?transition-all$",
  message: "No transition-all: use transition (colours, opacity, shadow, transform) or transition-[<properties>] in the catalogue.",
};
// A card inside a card in one file (AI slop: nested containers).
const nestedCards = {
  selector: "JSXElement[openingElement.name.name='Card'] JSXElement[openingElement.name.name='Card']",
  message: "No Card inside a Card (AI slop: nested containers); group the content inside one Card with spacing or a Separator.",
};

// End-to-end tests (ai-factory-core spec 061 FR-008, ADR-0037): every state ends with
// checkState from e2e/state.ts (protected); tests cannot be skipped, focused, expected to fail,
// scanned or photographed their own way. The only escape is test.fixme with a link to an
// ai-factory-core issue (a catalogue defect, af-ui).
const STATE = "Import test, expect and checkState from ./state (e2e/state.ts): it fixes the clock, scans with axe and compares the screenshot.";
const e2eImports = {
  paths: [
    { name: "@playwright/test", allowTypeImports: true, message: STATE },
    { name: "@axe-core/playwright", allowTypeImports: true, message: `The axe scan runs only in checkState. ${STATE}` },
  ],
};
const e2eSyntax = [
  // Any .skip, .only or .fail: test.skip, describe.only, testInfo.skip(), test.info().fail(), …
  ...["skip", "only", "fail"].map((name) => ({
    selector: `MemberExpression[property.name='${name}']`,
    message: `No .${name}: a test that does not run is not a gate. A catalogue defect: test.fixme with a link to an ai-factory-core issue.`,
  })),
  {
    selector: "VariableDeclarator[init.name=/^(test|it|describe)$/] > ObjectPattern",
    message: "Do not destructure test: call test(), test.describe() and test.fixme() on it.",
  },
  {
    selector: "CallExpression[callee.property.name='toHaveScreenshot']",
    message: `Screenshots are compared only in checkState. ${STATE}`,
  },
  {
    selector: "CallExpression[callee.property.name='screenshot']",
    message: `Screenshots are taken only in checkState. ${STATE}`,
  },
  {
    selector: "NewExpression[callee.name='AxeBuilder'], CallExpression[callee.property.name=/^(disableRules|exclude|withRules|include)$/]",
    message: `The axe scan runs only in checkState, with every WCAG 2.1 A and AA rule. ${STATE}`,
  },
];
// test.fixme needs a link to an ai-factory-core issue in its title or in a comment right above it.
const CORE_ISSUE = /github\.com\/[\w.-]+\/ai-factory-core\/issues\/\d+/;
const fixmeRule = {
  meta: { type: "problem", schema: [], messages: { link: "test.fixme needs a link to an ai-factory-core issue (…/ai-factory-core/issues/<n>) in its title or the comment above it." } },
  create(context) {
    return {
      "CallExpression[callee.property.name='fixme']"(node) {
        const source = context.sourceCode;
        const title = node.arguments[0];
        const text = title ? source.getText(title) : "";
        const statement = node.parent?.type === "ExpressionStatement" || node.parent?.type === "AwaitExpression" ? node.parent : node;
        const comments = source.getCommentsBefore(statement).map((comment) => comment.value).join("\n");
        if (!CORE_ISSUE.test(text) && !CORE_ISSUE.test(comments)) context.report({ node, messageId: "link" });
      },
    };
  },
};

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
    rules: {
      // Guardrails GR-ERR-001 and GR-ERR-002 of ai-factory-core's errors policy, stated here so an
      // update of the recommended sets cannot drop them; eslint.rules.test.ts proves them by ID.
      "no-empty": ["error", { allowEmptyCatch: false }],
      "preserve-caught-error": ["error", { requireCatchParameter: true }],
    },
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
        { restrict: [...restrictedClasses, shadowClasses, statusColourClasses, ...antiSlopClasses, transitionAll] },
      ],
      "no-restricted-imports": ["error", { patterns: restrictedImports }],
      "no-restricted-syntax": ["error", ...tokenSyntax, ...rawElements, ...styleElements, ...iconButtons, nestedCards],
    },
  },
  {
    files: [ROUTES],
    rules: { "no-restricted-imports": ["error", { patterns: routesImports }] },
  },
  {
    // The catalogue components (owned by ai-factory-core, from the shadcn CLI) keep their own
    // arbitrary values (sizes, selectors), CSS custom properties in style attributes and hooks,
    // and use the primitives; colours still come only from the tokens.
    files: ["src/components/ui/**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"],
    rules: {
      "react-refresh/only-export-components": "off",
      "react-hooks/set-state-in-effect": "off",
      "better-tailwindcss/no-restricted-classes": ["error", { restrict: [transitionAll] }],
      "no-restricted-imports": ["error", motionComponent],
      "no-restricted-syntax": ["error", ...tokenSyntax.filter((rule) => !rule.selector.startsWith("JSXAttribute"))],
    },
  },
  {
    // The blocks (owned by ai-factory-core, written in core) follow the product rules, compose
    // catalogue components and own the table, form, router and motion libraries; they may draw
    // floating layers with shadows.
    files: ["src/components/blocks/**/*.{ts,tsx,mts,cts,js,jsx,mjs,cjs}"],
    rules: {
      "react-refresh/only-export-components": "off",
      "better-tailwindcss/no-restricted-classes": ["error", { restrict: [...restrictedClasses, transitionAll] }],
      "no-restricted-imports": ["error", { paths: motionComponent.paths, patterns: [...blockImports, ...motionComponent.patterns] }],
      "no-restricted-syntax": ["error", ...tokenSyntax, ...rawElements, ...styleElements, ...iconButtons],
    },
  },
  {
    // End-to-end tests: only e2e/state.ts runs Playwright's test, axe and screenshots.
    files: ["e2e/**/*.{ts,tsx,mts,cts,js,mjs}"],
    ignores: ["e2e/state.ts"],
    plugins: { "ai-factory": { rules: { "fixme-needs-core-issue": fixmeRule } } },
    rules: {
      "@typescript-eslint/no-restricted-imports": ["error", e2eImports],
      "no-restricted-syntax": ["error", ...e2eSyntax],
      "ai-factory/fixme-needs-core-issue": "error",
    },
  },
);
