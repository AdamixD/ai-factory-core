import { AppProviders } from "@/components/blocks/app-shell";
import type { Locale } from "@/components/blocks/i18n";
import { AppRouter } from "./routes";

// Composition only: the providers of the catalogue (colour mode, locale, motion, tooltips,
// toasts) and the router, once. Features never import from `app/`.
//
// The product's language: the blocks' texts and number and date formats follow it. The
// reference application is in English; `localStorage.locale = "pl"` shows it in Polish.
function productLocale(): Locale {
  try {
    return window.localStorage.getItem("locale") === "pl" ? "pl" : "en";
  } catch {
    return "en";
  }
}

export function App({ initialPath }: { initialPath?: string }) {
  return (
    <AppProviders locale={productLocale()}>
      <AppRouter initialPath={initialPath} />
    </AppProviders>
  );
}
